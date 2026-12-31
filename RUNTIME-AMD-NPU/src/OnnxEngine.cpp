#include "OnnxEngine.h"

#include "HipPreprocess.h"

#include <onnxruntime_cxx_api.h>
#include <onnxruntime_session_options_config_keys.h>

#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <limits>
#include <fcntl.h>
#include <stdexcept>
#include <sys/file.h>
#include <unordered_map>
#include <utility>
#include <unistd.h>

namespace easyaiot::amd {
namespace {

constexpr int kElementFloat = 1;
constexpr int kElementFloat16 = 10;

Ort::Env& globalEnv() {
    static Ort::Env* env = new Ort::Env(ORT_LOGGING_LEVEL_WARNING, "runtime-amd-npu");
    return *env;
}

std::vector<std::string> readLines(const std::string& path) {
    std::ifstream input(path);
    if (!input) throw std::runtime_error("cannot open classes file: " + path);
    std::vector<std::string> lines;
    for (std::string line; std::getline(input, line);) {
        if (!line.empty() && line.back() == '\r') line.pop_back();
        if (!line.empty()) lines.push_back(line);
    }
    return lines;
}

float halfToFloat(std::uint16_t half) {
    const std::uint32_t sign = static_cast<std::uint32_t>(half & 0x8000U) << 16U;
    std::uint32_t exponent = (half >> 10U) & 0x1fU;
    std::uint32_t mantissa = half & 0x03ffU;
    std::uint32_t bits = 0;
    if (exponent == 0) {
        if (mantissa == 0) {
            bits = sign;
        } else {
            exponent = 1;
            while ((mantissa & 0x0400U) == 0) { mantissa <<= 1U; --exponent; }
            mantissa &= 0x03ffU;
            bits = sign | ((exponent + 112U) << 23U) | (mantissa << 13U);
        }
    } else if (exponent == 31) {
        bits = sign | 0x7f800000U | (mantissa << 13U);
    } else {
        bits = sign | ((exponent + 112U) << 23U) | (mantissa << 13U);
    }
    float value = 0;
    std::memcpy(&value, &bits, sizeof(value));
    return value;
}

float valueAt(const void* data, int type, std::size_t index) {
    if (type == kElementFloat) return static_cast<const float*>(data)[index];
    if (type == kElementFloat16) return halfToFloat(static_cast<const std::uint16_t*>(data)[index]);
    throw std::runtime_error("YOLO output must be FP32 or FP16");
}

float intersectionOverUnion(const Detection& left, const Detection& right) {
    const float x1 = std::max(left.x1, right.x1);
    const float y1 = std::max(left.y1, right.y1);
    const float x2 = std::min(left.x2, right.x2);
    const float y2 = std::min(left.y2, right.y2);
    const float intersection = std::max(0.0F, x2 - x1) * std::max(0.0F, y2 - y1);
    const float leftArea = std::max(0.0F, left.x2 - left.x1) * std::max(0.0F, left.y2 - left.y1);
    const float rightArea = std::max(0.0F, right.x2 - right.x1) * std::max(0.0F, right.y2 - right.y1);
    return intersection / std::max(1e-6F, leftArea + rightArea - intersection);
}

std::size_t typeBytes(int type) {
    if (type == kElementFloat) return 4;
    if (type == kElementFloat16) return 2;
    throw std::runtime_error("unsupported ONNX tensor element type: " + std::to_string(type));
}

std::size_t elementCount(const std::vector<int64_t>& shape) {
    std::size_t count = 1;
    if (shape.empty()) throw std::runtime_error("ONNX tensor has no dimensions");
    for (const auto dim : shape) {
        if (dim <= 0) throw std::runtime_error("dynamic ONNX shapes are forbidden; export a static YOLO model");
        count *= static_cast<std::size_t>(dim);
    }
    return count;
}
}  // namespace

struct OnnxSession::Impl {
    Ort::Session session;
    Ort::IoBinding binding;
    Ort::Value inputValue{nullptr};
    std::vector<Ort::Value> outputValues;

    Impl(const char* modelPath, const Ort::SessionOptions& options)
        : session(globalEnv(), modelPath, options), binding(session) {}
};

OnnxModel::OnnxModel(ModelConfig config, float confidence, float nmsThreshold)
    : config_(std::move(config)), confidence_(confidence), nmsThreshold_(nmsThreshold),
      classes_(readLines(config_.classesPath)) {
    modelBytes_ = static_cast<std::size_t>(std::filesystem::file_size(config_.path));
}

std::unique_ptr<OnnxSession> OnnxModel::createSession(int deviceId) {
    return std::make_unique<OnnxSession>(*this, deviceId);
}

OnnxSession::OnnxSession(OnnxModel& model, int deviceId) : model_(model), deviceId_(deviceId) {
    initialize(model_.config_.path, deviceId_);
    warmup();
}

OnnxSession::~OnnxSession() {
    impl_.reset();
    if (inputDevice_) {
        hipFreeDevice(inputDevice_);
        inputDevice_ = nullptr;
    }
    if (deviceNv12_) {
        hipFreeDevice(deviceNv12_);
        deviceNv12_ = nullptr;
    }
}

void OnnxSession::initialize(const std::string& modelPath, int deviceId) {
    (void)globalEnv();
    Ort::SessionOptions options;
    options.SetGraphOptimizationLevel(GraphOptimizationLevel::ORT_ENABLE_ALL);
    options.SetIntraOpNumThreads(1);
    options.SetInterOpNumThreads(1);
    options.SetExecutionMode(ExecutionMode::ORT_SEQUENTIAL);
    std::filesystem::path originalCwd;
    if (!model_.config_.cacheDir.empty()) {
        std::error_code ec;
        std::filesystem::create_directories(model_.config_.cacheDir, ec);
        if (ec) {
            throw std::runtime_error("cannot create VitisAI cache_dir: " +
                                     model_.config_.cacheDir + ": " + ec.message());
        }
        std::error_code cwdEc;
        originalCwd = std::filesystem::current_path(cwdEc);
        if (!cwdEc) {
            std::filesystem::current_path(model_.config_.cacheDir, cwdEc);
        }
    }
    std::unordered_map<std::string, std::string> vaiOptions;
    vaiOptions["config_file"] = model_.config_.vitisaiConfigFile;
    vaiOptions["cache_dir"] = model_.config_.cacheDir;
    vaiOptions["cache_key"] = model_.config_.cacheKey;
    options.AppendExecutionProvider_VitisAI(vaiOptions);
    options.AddConfigEntry(kOrtSessionOptionsDisableCPUEPFallback, "1");
    (void)deviceId;
    const std::string lockPath = model_.config_.cacheDir + "/." + model_.config_.cacheKey + ".compile.lock";
    const int lockFd = ::open(lockPath.c_str(), O_CREAT | O_RDWR, 0644);
    if (lockFd >= 0) {
        ::flock(lockFd, LOCK_EX);
    }
    try {
        impl_ = std::make_unique<Impl>(modelPath.c_str(), options);
    } catch (...) {
        if (!originalCwd.empty()) {
            std::error_code cwdEc;
            std::filesystem::current_path(originalCwd, cwdEc);
        }
        if (lockFd >= 0) {
            ::flock(lockFd, LOCK_UN);
            ::close(lockFd);
        }
        throw;
    }
    if (!originalCwd.empty()) {
        std::error_code cwdEc;
        std::filesystem::current_path(originalCwd, cwdEc);
    }
    if (lockFd >= 0) {
        ::flock(lockFd, LOCK_UN);
        ::close(lockFd);
    }

    Ort::AllocatorWithDefaultOptions allocator;
    if (impl_->session.GetInputCount() != 1) {
        throw std::runtime_error("ONNX model must expose one input tensor");
    }
    auto inputName = impl_->session.GetInputNameAllocated(0, allocator);
    inputName_ = inputName.get();
    auto inputTypeInfo = impl_->session.GetInputTypeInfo(0);
    auto inputInfo = inputTypeInfo.GetTensorTypeAndShapeInfo();
    inputElementType_ = static_cast<int>(inputInfo.GetElementType());
    const auto inputShape = inputInfo.GetShape();
    if (inputElementType_ != kElementFloat && inputElementType_ != kElementFloat16) {
        throw std::runtime_error("ONNX input tensor must be FP32 or FP16");
    }
    if (inputShape.size() != 4 || inputShape[0] != 1 || inputShape[1] != 3 ||
        inputShape[2] <= 0 || inputShape[3] <= 0) {
        throw std::runtime_error("ONNX input must be static NCHW [1,3,H,W]");
    }
    inputHeight_ = static_cast<int>(inputShape[2]);
    inputWidth_ = static_cast<int>(inputShape[3]);
    inputElements_ = elementCount(inputShape);
    inputBytes_ = inputElements_ * typeBytes(inputElementType_);

    const std::size_t outputCount = impl_->session.GetOutputCount();
    if (outputCount == 0) throw std::runtime_error("ONNX model has no output tensors");
    outputs_.reserve(outputCount);
    impl_->outputValues.reserve(outputCount);
    for (std::size_t index = 0; index < outputCount; ++index) {
        OutputBuffer output;
        auto name = impl_->session.GetOutputNameAllocated(index, allocator);
        output.name = name.get();
        auto typeInfo = impl_->session.GetOutputTypeInfo(index);
        auto info = typeInfo.GetTensorTypeAndShapeInfo();
        output.elementType = static_cast<int>(info.GetElementType());
        if (output.elementType != kElementFloat && output.elementType != kElementFloat16) {
            throw std::runtime_error("ONNX YOLO outputs must be FP32 or FP16");
        }
        output.shape = info.GetShape();
        output.elements = elementCount(output.shape);
        output.host.resize(output.elements * typeBytes(output.elementType));
        outputs_.push_back(std::move(output));
    }

    inputDevice_ = hipAllocDevice(inputBytes_);
    allocatedBytes_ += inputBytes_;
    inputHost_.resize(inputBytes_);
    std::vector<int64_t> inputDimShape{1, 3, inputHeight_, inputWidth_};
    const auto cpuInfo = Ort::MemoryInfo::CreateCpu(OrtAllocatorType::OrtArenaAllocator,
                                                    OrtMemType::OrtMemTypeDefault);
    impl_->inputValue = Ort::Value::CreateTensor(
        cpuInfo, inputHost_.data(), inputHost_.size(), inputDimShape.data(), inputDimShape.size(),
        static_cast<ONNXTensorElementDataType>(inputElementType_));
    impl_->binding.BindInput(inputName_.c_str(), impl_->inputValue);
    allocatedBytes_ += inputHost_.size();

    for (auto& output : outputs_) {
        impl_->outputValues.emplace_back(Ort::Value::CreateTensor(
            cpuInfo, output.host.data(), output.host.size(), output.shape.data(),
            output.shape.size(), static_cast<ONNXTensorElementDataType>(output.elementType)));
        impl_->binding.BindOutput(output.name.c_str(), impl_->outputValues.back());
        allocatedBytes_ += output.host.size();
    }

    const std::size_t nv12Bytes = static_cast<std::size_t>(inputWidth_) * inputHeight_ * 3 / 2;
    if (nv12Bytes > deviceNv12Bytes_) {
        if (deviceNv12_) hipFreeDevice(deviceNv12_);
        deviceNv12_ = hipAllocDevice(nv12Bytes);
        deviceNv12Bytes_ = nv12Bytes;
        allocatedBytes_ += nv12Bytes;
    }
}

void OnnxSession::warmup() {
    std::vector<unsigned char> zero(static_cast<std::size_t>(inputWidth_) * inputHeight_ * 3 / 2, 0);
    DecodedFrame frame;
    frame.sequence = 0;
    frame.owner = std::shared_ptr<void>(static_cast<void*>(zero.data()), [](void*) {});
    frame.y = zero.data();
    frame.uv = zero.data() + static_cast<std::size_t>(inputWidth_) * inputHeight_;
    frame.yPitch = inputWidth_;
    frame.uvPitch = inputWidth_;
    frame.width = inputWidth_;
    frame.height = inputHeight_;
    infer(frame);
}

std::vector<Detection> OnnxSession::infer(const DecodedFrame& frame) {
    if (!frame.valid() || frame.width <= 0 || frame.height <= 0 ||
        (frame.width & 1) || (frame.height & 1) ||
        frame.yPitch < frame.width || frame.uvPitch < frame.width) {
        throw std::runtime_error("ONNX inference requires an even-sized NV12 host frame");
    }
    const std::size_t frameBytes = static_cast<std::size_t>(frame.width) * frame.height * 3 / 2;
    if (frameBytes > deviceNv12Bytes_) {
        if (deviceNv12_) hipFreeDevice(deviceNv12_);
        deviceNv12_ = hipAllocDevice(frameBytes);
        deviceNv12Bytes_ = frameBytes;
        allocatedBytes_ += frameBytes;
    }
    hipUploadNv12(deviceNv12_, frame.y, frame.yPitch, frame.uv, frame.uvPitch,
                  frame.width, frame.height);
    const Letterbox transform = launchNv12Letterbox(
        deviceNv12_, frame.width, frame.height, inputDevice_,
        inputElementType_ == kElementFloat16 ? 1 : 0, inputWidth_, inputHeight_);
    hipSynchronize();
    hipCopyToHost(inputHost_.data(), inputDevice_, inputBytes_);
    try {
        impl_->session.Run(Ort::RunOptions{nullptr}, impl_->binding);
        impl_->binding.SynchronizeOutputs();
    } catch (const Ort::Exception& error) {
        throw std::runtime_error(std::string("ONNX Runtime VitisAI NPU run failed: ") +
                                 error.what() + " (code " +
                                 std::to_string(static_cast<int>(error.GetOrtErrorCode())) + ")");
    }
    return decode(frame, transform);
}

std::vector<Detection> OnnxSession::decode(const DecodedFrame& frame,
                                           const Letterbox& transform) const {
    const auto& output = outputs_.front();
    const auto& shape = output.shape;
    if (shape.size() != 3 || shape[0] != 1) {
        throw std::runtime_error("unsupported ONNX YOLO output shape");
    }
    const int attributesWithLabels = static_cast<int>(model_.classes_.size()) + 4;
    const bool denseFirst = shape[1] == attributesWithLabels && shape[2] > shape[1];
    const bool denseLast = shape[2] == attributesWithLabels && shape[1] > shape[2];
    const bool fused = !denseFirst && !denseLast && shape[2] == 6;
    const bool attributesLast = denseLast || (!denseFirst && (fused || shape[2] >= 6));
    const int boxes = static_cast<int>(attributesLast ? shape[1] : shape[2]);
    const int attributes = static_cast<int>(attributesLast ? shape[2] : shape[1]);
    if ((!fused && attributes < 5) || boxes <= 0) {
        throw std::runtime_error("invalid ONNX YOLO output dimensions");
    }

    auto at = [&](int box, int attribute) {
        const std::size_t index = attributesLast
            ? static_cast<std::size_t>(box) * attributes + attribute
            : static_cast<std::size_t>(attribute) * boxes + box;
        return valueAt(output.host.data(), output.elementType, index);
    };
    std::vector<Detection> candidates;
    candidates.reserve(std::min(boxes, 4096));
    for (int box = 0; box < boxes; ++box) {
        Detection detection;
        if (fused) {
            detection.x1 = at(box, 0);
            detection.y1 = at(box, 1);
            detection.x2 = at(box, 2);
            detection.y2 = at(box, 3);
            detection.score = at(box, 4);
            detection.classId = static_cast<int>(at(box, 5));
        } else {
            int classId = 0;
            float score = -std::numeric_limits<float>::infinity();
            for (int attribute = 4; attribute < attributes; ++attribute) {
                const float current = at(box, attribute);
                if (current > score) { score = current; classId = attribute - 4; }
            }
            if (score < model_.confidence_) continue;
            const float centerX = at(box, 0);
            const float centerY = at(box, 1);
            const float width = at(box, 2);
            const float height = at(box, 3);
            detection.x1 = centerX - width * 0.5F;
            detection.y1 = centerY - height * 0.5F;
            detection.x2 = centerX + width * 0.5F;
            detection.y2 = centerY + height * 0.5F;
            detection.score = score;
            detection.classId = classId;
        }
        if (detection.score < model_.confidence_) continue;
        detection.x1 = std::clamp((detection.x1 - transform.padX) / transform.scale,
                                  0.0F, static_cast<float>(frame.width));
        detection.y1 = std::clamp((detection.y1 - transform.padY) / transform.scale,
                                  0.0F, static_cast<float>(frame.height));
        detection.x2 = std::clamp((detection.x2 - transform.padX) / transform.scale,
                                  0.0F, static_cast<float>(frame.width));
        detection.y2 = std::clamp((detection.y2 - transform.padY) / transform.scale,
                                  0.0F, static_cast<float>(frame.height));
        if (detection.x2 <= detection.x1 || detection.y2 <= detection.y1) continue;
        detection.modelId = model_.config_.id;
        detection.className = detection.classId >= 0 &&
            static_cast<std::size_t>(detection.classId) < model_.classes_.size()
            ? model_.classes_[static_cast<std::size_t>(detection.classId)]
            : "class_" + std::to_string(detection.classId);
        candidates.push_back(std::move(detection));
    }

    std::sort(candidates.begin(), candidates.end(), [](const Detection& left, const Detection& right) {
        return left.score > right.score;
    });
    std::vector<Detection> kept;
    kept.reserve(std::min<std::size_t>(candidates.size(), 300));
    for (auto& candidate : candidates) {
        bool suppressed = false;
        for (const auto& accepted : kept) {
            if (candidate.classId == accepted.classId &&
                intersectionOverUnion(candidate, accepted) > model_.nmsThreshold_) {
                suppressed = true;
                break;
            }
        }
        if (!suppressed) kept.push_back(std::move(candidate));
        if (kept.size() == 300) break;
    }
    return kept;
}

}  // namespace easyaiot::amd
