#include "SvpEngine.h"

#include "svp_acl.h"
#include "svp_acl_mdl.h"

#include <algorithm>
#include <cmath>
#include <cstring>
#include <fstream>
#include <iostream>
#include <numeric>
#include <sstream>
#include <stdexcept>
#include <utility>

namespace easyaiot::hisi {
namespace {

std::string aclError(svp_acl_error error) {
    return "svp_acl error " + std::to_string(static_cast<int>(error));
}

void checkAcl(svp_acl_error error, const char* what) {
    if (error != SVP_ACL_SUCCESS) {
        throw std::runtime_error(std::string(what) + " failed: " + aclError(error));
    }
}

std::vector<std::string> readClasses(const std::string& path) {
    std::ifstream input(path);
    if (!input) throw std::runtime_error("cannot open classes file: " + path);
    std::vector<std::string> classes;
    for (std::string line; std::getline(input, line);) {
        while (!line.empty() && (line.back() == '\r' || line.back() == '\n' ||
                                 line.back() == ' ' || line.back() == '\t')) {
            line.pop_back();
        }
        if (!line.empty()) classes.push_back(line);
    }
    return classes;
}

std::vector<std::uint8_t> readModelFile(const std::string& path) {
    std::ifstream input(path, std::ios::binary);
    if (!input) throw std::runtime_error("cannot open OM model: " + path);
    input.seekg(0, std::ios::end);
    const auto size = input.tellg();
    if (size <= 0) throw std::runtime_error("empty OM model: " + path);
    input.seekg(0, std::ios::beg);
    std::vector<std::uint8_t> data(static_cast<std::size_t>(size));
    if (!input.read(reinterpret_cast<char*>(data.data()), size)) {
        throw std::runtime_error("failed to read OM model: " + path);
    }
    return data;
}

struct IoBuffer {
    void* ptr = nullptr;
    std::size_t size = 0;
    std::size_t stride = 0;
    svp_acl_data_buffer* buffer = nullptr;
    bool aclAllocated = false;

    IoBuffer() = default;
    IoBuffer(const IoBuffer&) = delete;
    IoBuffer& operator=(const IoBuffer&) = delete;
    IoBuffer(IoBuffer&& other) noexcept
        : ptr(other.ptr), size(other.size), stride(other.stride),
          buffer(other.buffer), aclAllocated(other.aclAllocated) {
        other.ptr = nullptr;
        other.buffer = nullptr;
    }
    ~IoBuffer() {
        if (buffer) svp_acl_destroy_data_buffer(buffer);
        if (ptr && aclAllocated) svp_acl_rt_free(ptr);
    }
};

float iou(const Detection& a, const Detection& b) {
    const float x1 = std::max(a.x1, b.x1);
    const float y1 = std::max(a.y1, b.y1);
    const float x2 = std::min(a.x2, b.x2);
    const float y2 = std::min(a.y2, b.y2);
    const float w = std::max(0.0F, x2 - x1);
    const float h = std::max(0.0F, y2 - y1);
    const float inter = w * h;
    const float areaA = std::max(0.0F, a.x2 - a.x1) * std::max(0.0F, a.y2 - a.y1);
    const float areaB = std::max(0.0F, b.x2 - b.x1) * std::max(0.0F, b.y2 - b.y1);
    const float denom = areaA + areaB - inter;
    return denom > 1e-6F ? inter / denom : 0.0F;
}

std::vector<Detection> nms(std::vector<Detection> input, float threshold) {
    std::stable_sort(input.begin(), input.end(), [](const Detection& a, const Detection& b) {
        return a.score > b.score;
    });
    std::vector<Detection> output;
    for (auto& candidate : input) {
        bool keep = true;
        for (const auto& kept : output) {
            if (kept.classId == candidate.classId && iou(candidate, kept) > threshold) {
                keep = false;
                break;
            }
        }
        if (keep) output.push_back(std::move(candidate));
    }
    return output;
}
}  // namespace

class SvpRuntime::Model {
public:
    Model(const ModelConfig& config, const RuntimeConfig& runtime)
        : config_(config), runtime_(runtime) {}

    ~Model() { unload(); }

    void load() {
        classes_ = readClasses(config_.classesPath);
        const auto modelData = readModelFile(config_.path);
        modelBytes_ = modelData.size();
        // SVP requires the OM buffer to be device memory allocated via svp_acl_rt_malloc.
        checkAcl(svp_acl_rt_malloc(&modelMem_, modelData.size(), SVP_ACL_MEM_MALLOC_NORMAL_ONLY),
                 "svp_acl_rt_malloc model");
        std::memcpy(modelMem_, modelData.data(), modelData.size());
        const svp_acl_error loadRet =
            svp_acl_mdl_load_from_mem(static_cast<const std::uint8_t*>(modelMem_),
                                      modelData.size(), &modelId_);
        if (loadRet != SVP_ACL_SUCCESS) {
            svp_acl_rt_free(modelMem_);
            modelMem_ = nullptr;
            checkAcl(loadRet, "svp_acl_mdl_load_from_mem");
        }
        loaded_ = true;

        desc_ = svp_acl_mdl_create_desc();
        if (!desc_) throw std::runtime_error("svp_acl_mdl_create_desc failed");
        checkAcl(svp_acl_mdl_get_desc(desc_, modelId_), "svp_acl_mdl_get_desc");

        numInputs_ = svp_acl_mdl_get_num_inputs(desc_);
        numOutputs_ = svp_acl_mdl_get_num_outputs(desc_);
        if (numInputs_ < 1 || numOutputs_ < 1) {
            throw std::runtime_error("invalid OM model inputs/outputs: " + config_.path);
        }

        inputDataset_ = svp_acl_mdl_create_dataset();
        outputDataset_ = svp_acl_mdl_create_dataset();
        if (!inputDataset_ || !outputDataset_) {
            throw std::runtime_error("svp_acl_mdl_create_dataset failed");
        }

        svp_acl_mdl_io_dims dims{};
        if (svp_acl_mdl_get_input_dims(desc_, 0, &dims) == SVP_ACL_SUCCESS) {
            std::ostringstream name;
            name << "input0[";
            for (std::size_t i = 0; i < dims.dim_count; ++i) {
                if (i) name << ",";
                name << dims.dims[i];
            }
            name << "]";
            inputDesc_ = name.str();
        }

        // Input 0: YUV420SP 640x640 image (AIPP converts to RGB inside OM).
        inputs_.emplace_back();
        auto& image = inputs_.back();
        image.size = svp_acl_mdl_get_input_size_by_index(desc_, 0);
        image.stride = svp_acl_mdl_get_input_default_stride(desc_, 0);
        if (image.size == 0) throw std::runtime_error("OM input0 size is 0");
        if (image.stride == 0) image.stride = image.size;
        const std::size_t allocSize = std::max(image.size, kModelInputBytes);
        checkAcl(svp_acl_rt_malloc(&image.ptr, allocSize, SVP_ACL_MEM_MALLOC_NORMAL_ONLY),
                 "svp_acl_rt_malloc input0");
        image.aclAllocated = true;
        std::memset(image.ptr, 0, allocSize);
        image.buffer = svp_acl_create_data_buffer(image.ptr, image.size, image.stride);
        if (!image.buffer) throw std::runtime_error("svp_acl_create_data_buffer input0 failed");
        checkAcl(svp_acl_mdl_add_dataset_buffer(inputDataset_, image.buffer),
                 "svp_acl_mdl_add_dataset_buffer input0");
        const std::size_t input0Size = image.size;
        const std::size_t input0Stride = image.stride;

        if (numInputs_ >= 2) {
            // Input 1: RPN detection parameters (nms_thr, score_thr, min_h, min_w).
            inputs_.emplace_back();
            auto& params = inputs_.back();
            params.size = svp_acl_mdl_get_input_size_by_index(desc_, 1);
            params.stride = svp_acl_mdl_get_input_default_stride(desc_, 1);
            if (params.size == 0) params.size = 4 * sizeof(float);
            if (params.stride == 0) params.stride = params.size;
            params.size = std::max(params.size, std::size_t{4 * sizeof(float)});
            checkAcl(svp_acl_rt_malloc(&params.ptr, params.size, SVP_ACL_MEM_MALLOC_NORMAL_ONLY),
                     "svp_acl_rt_malloc input1");
            params.aclAllocated = true;
            float values[4] = {runtime_.nmsThreshold, runtime_.confidence, 1.0F, 1.0F};
            std::memcpy(params.ptr, values, sizeof(values));
            params.buffer = svp_acl_create_data_buffer(params.ptr, params.size, params.stride);
            if (!params.buffer) throw std::runtime_error("svp_acl_create_data_buffer input1 failed");
            checkAcl(svp_acl_mdl_add_dataset_buffer(inputDataset_, params.buffer),
                     "svp_acl_mdl_add_dataset_buffer input1");
        }
        // Inputs 2..N-1: internal task/work buffers required by SVP ACL.
        for (std::size_t i = 2; i < numInputs_; ++i) {
            inputs_.emplace_back();
            auto& buf = inputs_.back();
            buf.size = svp_acl_mdl_get_input_size_by_index(desc_, i);
            buf.stride = svp_acl_mdl_get_input_default_stride(desc_, i);
            if (buf.size == 0) buf.size = 64;
            if (buf.stride == 0) buf.stride = buf.size;
            checkAcl(svp_acl_rt_malloc(&buf.ptr, buf.size, SVP_ACL_MEM_MALLOC_NORMAL_ONLY),
                     "svp_acl_rt_malloc inputN");
            buf.aclAllocated = true;
            std::memset(buf.ptr, 0, buf.size);
            buf.buffer = svp_acl_create_data_buffer(buf.ptr, buf.size, buf.stride);
            if (!buf.buffer) throw std::runtime_error("svp_acl_create_data_buffer inputN failed");
            checkAcl(svp_acl_mdl_add_dataset_buffer(inputDataset_, buf.buffer),
                     "svp_acl_mdl_add_dataset_buffer inputN");
        }

        for (std::size_t i = 0; i < numOutputs_; ++i) {
            outputs_.emplace_back();
            auto& out = outputs_.back();
            out.size = svp_acl_mdl_get_output_size_by_index(desc_, i);
            out.stride = svp_acl_mdl_get_output_default_stride(desc_, i);
            if (out.size == 0) {
                throw std::runtime_error("OM output " + std::to_string(i) + " size is 0");
            }
            if (out.stride == 0) {
                throw std::runtime_error("OM output " + std::to_string(i) + " stride is 0");
            }
            checkAcl(svp_acl_rt_malloc(&out.ptr, out.size, SVP_ACL_MEM_MALLOC_NORMAL_ONLY),
                     "svp_acl_rt_malloc output");
            out.aclAllocated = true;
            std::memset(out.ptr, 0, out.size);
            out.buffer = svp_acl_create_data_buffer(out.ptr, out.size, out.stride);
            if (!out.buffer) throw std::runtime_error("svp_acl_create_data_buffer output failed");
            checkAcl(svp_acl_mdl_add_dataset_buffer(outputDataset_, out.buffer),
                     "svp_acl_mdl_add_dataset_buffer output");

            svp_acl_mdl_io_dims outDims{};
            if (svp_acl_mdl_get_output_dims(desc_, i, &outDims) == SVP_ACL_SUCCESS) {
                outputDims_.push_back(outDims);
            } else {
                outputDims_.push_back(svp_acl_mdl_io_dims{});
            }
        }

        std::cerr << "[HISI SVP] loaded " << config_.path << " inputs=" << numInputs_
                  << " outputs=" << numOutputs_ << " input0_size=" << input0Size
                  << " input0_stride=" << input0Stride << " " << inputDesc_ << '\n';
        if (input0Size < kModelInputBytes) {
            std::cerr << "[HISI SVP] warning: model input0 size " << input0Size
                      << " < NV12 frame bytes " << kModelInputBytes
                      << "; model must be converted with YUV420SP AIPP 640x640\n";
        }
    }

    void unload() {
        for (auto& out : outputs_) {
            if (out.buffer) {
                svp_acl_destroy_data_buffer(out.buffer);
                out.buffer = nullptr;
            }
            if (out.ptr && out.aclAllocated) {
                svp_acl_rt_free(out.ptr);
                out.ptr = nullptr;
            }
        }
        outputs_.clear();
        for (auto& in : inputs_) {
            if (in.buffer) {
                svp_acl_destroy_data_buffer(in.buffer);
                in.buffer = nullptr;
            }
            if (in.ptr && in.aclAllocated) {
                svp_acl_rt_free(in.ptr);
                in.ptr = nullptr;
            }
        }
        inputs_.clear();
        if (inputDataset_) {
            svp_acl_mdl_destroy_dataset(inputDataset_);
            inputDataset_ = nullptr;
        }
        if (outputDataset_) {
            svp_acl_mdl_destroy_dataset(outputDataset_);
            outputDataset_ = nullptr;
        }
        if (desc_) {
            svp_acl_mdl_destroy_desc(desc_);
            desc_ = nullptr;
        }
        if (loaded_) {
            svp_acl_mdl_unload(modelId_);
            loaded_ = false;
        }
        if (modelMem_) {
            svp_acl_rt_free(modelMem_);
            modelMem_ = nullptr;
        }
    }

    std::vector<Detection> infer(const std::uint8_t* nv12, std::size_t bytes) {
        if (bytes < kModelInputBytes) {
            throw std::runtime_error("SVP input frame is smaller than 640x640 NV12");
        }
        auto& image = inputs_.front();
        const std::size_t copySize = std::min(image.size, bytes);
        std::memcpy(image.ptr, nv12, copySize);

        checkAcl(svp_acl_mdl_execute(modelId_, inputDataset_, outputDataset_), "svp_acl_mdl_execute");
        return parseOutputs();
    }

    std::size_t modelBytes() const { return modelBytes_; }

private:
    float outputValue(const IoBuffer& buffer, std::size_t index) const {
        return reinterpret_cast<const float*>(buffer.ptr)[index];
    }

    void appendBox(std::vector<Detection>& detections, const IoBuffer& buffer,
                   std::size_t boxIndex, std::size_t strideFloats) const {
        const std::size_t base = boxIndex;
        const float lx = outputValue(buffer, base + 0 * strideFloats);
        const float ly = outputValue(buffer, base + 1 * strideFloats);
        const float rx = outputValue(buffer, base + 2 * strideFloats);
        const float ry = outputValue(buffer, base + 3 * strideFloats);
        const float score = outputValue(buffer, base + 4 * strideFloats);
        const float cls = outputValue(buffer, base + 5 * strideFloats);
        if (!(score > 0.0F) || !std::isfinite(score)) return;
        const int classId = static_cast<int>(std::lround(cls));
        if (classId < 0 || (!classes_.empty() && classId >= static_cast<int>(classes_.size()))) return;
        if (score < runtime_.confidence) return;
        if (!(rx > lx) || !(ry > ly)) return;
        Detection detection;
        detection.x1 = std::clamp(lx, 0.0F, static_cast<float>(kModelWidth));
        detection.y1 = std::clamp(ly, 0.0F, static_cast<float>(kModelHeight));
        detection.x2 = std::clamp(rx, 0.0F, static_cast<float>(kModelWidth));
        detection.y2 = std::clamp(ry, 0.0F, static_cast<float>(kModelHeight));
        detection.score = score;
        detection.classId = classId;
        detection.modelId = config_.id;
        detection.className = classes_.empty() ? std::to_string(classId) : classes_[classId];
        detections.push_back(std::move(detection));
    }

    std::vector<Detection> parseOutputs() const {
        std::vector<Detection> detections;
        if (numOutputs_ >= 2) {
            const auto& counts = outputs_[0];
            const auto& boxes = outputs_[1];
            const auto& countDims = outputDims_[0];
            const auto& boxDims = outputDims_[1];
            std::size_t countLen = 64;
            if (countDims.dim_count > 0 && countDims.dims[countDims.dim_count - 1] > 0) {
                countLen = static_cast<std::size_t>(countDims.dims[countDims.dim_count - 1]);
            }
            countLen = std::min<std::size_t>(countLen, counts.size / sizeof(float));
            int totalValid = 0;
            for (std::size_t i = 0; i < countLen; ++i) {
                const float value = outputValue(counts, i);
                if (value > 0.0F && std::isfinite(value)) totalValid += static_cast<int>(value);
            }
            const std::size_t strideFloats =
                std::max<std::size_t>(boxes.stride / sizeof(float), 6);
            std::size_t columns = strideFloats;
            if (boxDims.dim_count > 0 && boxDims.dims[boxDims.dim_count - 1] > 0) {
                columns = static_cast<std::size_t>(boxDims.dims[boxDims.dim_count - 1]);
            }
            columns = std::min(columns, strideFloats);
            const std::size_t limit = std::min<std::size_t>(static_cast<std::size_t>(std::max(0, totalValid)), columns);
            for (std::size_t i = 0; i < limit; ++i) {
                appendBox(detections, boxes, i, strideFloats);
            }
        } else {
            const auto& boxes = outputs_[0];
            const auto& dims = outputDims_[0];
            const std::size_t strideFloats =
                std::max<std::size_t>(boxes.stride / sizeof(float), 6);
            std::size_t lastDim = 0;
            std::size_t prevDim = 0;
            if (dims.dim_count >= 2) {
                lastDim = dims.dims[dims.dim_count - 1] > 0
                    ? static_cast<std::size_t>(dims.dims[dims.dim_count - 1]) : 0;
                prevDim = dims.dims[dims.dim_count - 2] > 0
                    ? static_cast<std::size_t>(dims.dims[dims.dim_count - 2]) : 0;
            }
            if (lastDim == 6 && prevDim > 6) {
                // Layout [N, 6] rows.
                const std::size_t rows = std::min<std::size_t>(
                    prevDim, boxes.size / sizeof(float) / std::max<std::size_t>(strideFloats, 6));
                for (std::size_t row = 0; row < rows; ++row) {
                    const float* values = reinterpret_cast<const float*>(boxes.ptr) +
                                          row * strideFloats;
                    const float score = values[4];
                    if (!(score > 0.0F) || !std::isfinite(score) || score < runtime_.confidence) continue;
                    const int classId = static_cast<int>(std::lround(values[5]));
                    if (classId < 0 || (!classes_.empty() && classId >= static_cast<int>(classes_.size()))) continue;
                    if (!(values[2] > values[0]) || !(values[3] > values[1])) continue;
                    Detection detection;
                    detection.x1 = std::clamp(values[0], 0.0F, static_cast<float>(kModelWidth));
                    detection.y1 = std::clamp(values[1], 0.0F, static_cast<float>(kModelHeight));
                    detection.x2 = std::clamp(values[2], 0.0F, static_cast<float>(kModelWidth));
                    detection.y2 = std::clamp(values[3], 0.0F, static_cast<float>(kModelHeight));
                    detection.score = score;
                    detection.classId = classId;
                    detection.modelId = config_.id;
                    detection.className = classes_.empty() ? std::to_string(classId) : classes_[classId];
                    detections.push_back(std::move(detection));
                }
            } else {
                // Layout [1, 1, 6, N] or [6, N]: rows are 6 attributes, columns are boxes.
                std::size_t columns = lastDim > 0 ? lastDim : strideFloats;
                columns = std::min(columns, strideFloats);
                for (std::size_t col = 0; col < columns; ++col) {
                    appendBox(detections, boxes, col, strideFloats);
                }
            }
        }
        return nms(std::move(detections), runtime_.nmsThreshold);
    }

    ModelConfig config_;
    const RuntimeConfig& runtime_;
    std::vector<std::string> classes_;
    std::vector<IoBuffer> inputs_;
    std::vector<IoBuffer> outputs_;
    std::vector<svp_acl_mdl_io_dims> outputDims_;
    svp_acl_mdl_desc* desc_ = nullptr;
    svp_acl_mdl_dataset* inputDataset_ = nullptr;
    svp_acl_mdl_dataset* outputDataset_ = nullptr;
    void* modelMem_ = nullptr;
    std::uint32_t modelId_ = 0;
    std::size_t numInputs_ = 0;
    std::size_t numOutputs_ = 0;
    std::size_t modelBytes_ = 0;
    std::string inputDesc_;
    bool loaded_ = false;
};

SvpRuntime::SvpRuntime(const RuntimeConfig& config) : config_(config) {}

SvpRuntime::~SvpRuntime() { shutdown(); }

void SvpRuntime::initialize() {
    checkAcl(svp_acl_init(nullptr), "svp_acl_init");
    aclReady_ = true;
    checkAcl(svp_acl_rt_set_device(config_.deviceId), "svp_acl_rt_set_device");
    deviceReady_ = true;
    (void)svp_acl_rt_set_op_wait_timeout(0);
    svp_acl_rt_context context = nullptr;
    checkAcl(svp_acl_rt_create_context(&context, config_.deviceId), "svp_acl_rt_create_context");
    context_ = context;
    svp_acl_rt_stream stream = nullptr;
    checkAcl(svp_acl_rt_create_stream(&stream), "svp_acl_rt_create_stream");
    stream_ = stream;
    deviceName_ = config_.runtimeTarget + "-svp";

    for (const auto& modelConfig : config_.models) {
        auto model = std::make_unique<Model>(modelConfig, config_);
        model->load();
        modelBytes_ += model->modelBytes();
        models_.push_back(std::move(model));
    }
    std::cerr << "[HISI SVP] runtime initialized device=" << config_.deviceId
              << " models=" << models_.size() << " model_bytes=" << modelBytes_ << '\n';
}

void SvpRuntime::shutdown() {
    models_.clear();
    if (stream_) {
        svp_acl_rt_stream stream = static_cast<svp_acl_rt_stream>(stream_);
        svp_acl_rt_synchronize_stream(stream);
        svp_acl_rt_destroy_stream(stream);
        stream_ = nullptr;
    }
    if (context_) {
        svp_acl_rt_context context = static_cast<svp_acl_rt_context>(context_);
        svp_acl_rt_destroy_context(context);
        context_ = nullptr;
    }
    if (deviceReady_) {
        svp_acl_rt_reset_device(config_.deviceId);
        deviceReady_ = false;
    }
    if (aclReady_) {
        svp_acl_finalize();
        aclReady_ = false;
    }
}

std::vector<Detection> SvpRuntime::infer(const std::uint8_t* nv12, std::size_t bytes) {
    std::vector<Detection> all;
    for (auto& model : models_) {
        auto detections = model->infer(nv12, bytes);
        all.insert(all.end(), std::make_move_iterator(detections.begin()),
                   std::make_move_iterator(detections.end()));
    }
    return all;
}

}  // namespace easyaiot::hisi
