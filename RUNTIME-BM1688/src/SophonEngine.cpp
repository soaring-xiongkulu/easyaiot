#include "SophonEngine.h"
#include "RuntimeTarget.h"

#include <opencv2/core/bmcv.hpp>
#include <opencv2/imgproc.hpp>

#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <memory>
#include <cstring>
#include <fstream>
#include <iostream>
#include <limits>
#include <numeric>
#include <stdexcept>
#include <type_traits>
#include <utility>

#if defined(EASYAIOT_BM1684)
#include <dlfcn.h>
#endif

namespace easyaiot::bm1688 {
namespace {

void requireBm(bm_status_t status, const std::string& action) {
    if (status != BM_SUCCESS) {
        throw std::runtime_error(action + " failed, bm_status=" + std::to_string(status));
    }
}

std::size_t shapeCount(const bm_shape_t& shape) {
    return static_cast<std::size_t>(bmrt_shape_count(&shape));
}

template <typename Destroy = decltype(&bm_image_destroy)>
void destroyBmImage(bm_image* image, Destroy destroy = &bm_image_destroy) noexcept {
    // Sophon SDK releases use either a pointer or a value for this API.
    if constexpr (std::is_invocable_v<Destroy, bm_image*>) destroy(image);
    else destroy(*image);
}

#if defined(EASYAIOT_BM1684)
template <typename NetworkInfo>
auto bm1684ZeroPoints(const NetworkInfo& network, int)
    -> decltype(std::make_pair(network.input_zero_point, network.output_zero_point)) {
    // BMNNSDK 2.7 returns a shorter bm_net_info_t. Only read the newer
    // fields when the loaded BMRuntime exports the modern multi-core API.
    if (!dlsym(RTLD_DEFAULT, "bmrt_launch_tensor_multi_cores")) return {};
    return {network.input_zero_point, network.output_zero_point};
}

template <typename NetworkInfo>
std::pair<const int*, const int*> bm1684ZeroPoints(const NetworkInfo&, long) {
    return {};
}
#endif

float overlap(const Detection& a, const Detection& b) {
    const float left = std::max(a.x1, b.x1);
    const float top = std::max(a.y1, b.y1);
    const float right = std::min(a.x2, b.x2);
    const float bottom = std::min(a.y2, b.y2);
    const float intersection = std::max(0.0F, right - left) * std::max(0.0F, bottom - top);
    const float areaA = std::max(0.0F, a.x2 - a.x1) * std::max(0.0F, a.y2 - a.y1);
    const float areaB = std::max(0.0F, b.x2 - b.x1) * std::max(0.0F, b.y2 - b.y1);
    return intersection / std::max(1e-6F, areaA + areaB - intersection);
}

}  // namespace

SophonEngine::SophonEngine(int deviceId, int coreId, ModelConfig model,
                           float confidence, float nms)
    : deviceId_(deviceId), coreId_(coreId), model_(std::move(model)),
      confidence_(confidence), nmsThreshold_(nms), classes_(loadClasses(model_.classesPath)) {}

SophonEngine::~SophonEngine() { release(); }

void SophonEngine::release() noexcept {
    if (convertedAllocated_ && !converted_.empty()) {
        bm_image_free_contiguous_mem(static_cast<int>(converted_.size()), converted_.data());
    }
    if (resizedAllocated_ && !resized_.empty()) {
        bm_image_free_contiguous_mem(static_cast<int>(resized_.size()), resized_.data());
    }
    for (auto& image : converted_) if (image.image_private) destroyBmImage(&image);
    for (auto& image : resized_) if (image.image_private) destroyBmImage(&image);
    converted_.clear();
    resized_.clear();
    if (handle_) {
        for (auto memory : outputMemory_) if (bm_mem_get_device_size(memory)) bm_free_device(handle_, memory);
    }
    outputMemory_.clear();
    outputTensors_.clear();
    if (runtime_) bmrt_destroy(runtime_);
    runtime_ = nullptr;
    if (handle_) bm_dev_free(handle_);
    handle_ = nullptr;
}

std::vector<std::string> SophonEngine::loadClasses(const std::string& path) {
    std::vector<std::string> classes;
    std::ifstream input(path);
    std::string line;
    while (std::getline(input, line)) {
        if (!line.empty() && line.back() == '\r') line.pop_back();
        if (!line.empty()) classes.push_back(line);
    }
    return classes;
}

void SophonEngine::initialize() {
    if (handle_) return;
    requireBm(bm_dev_request(&handle_, deviceId_), "bm_dev_request");
#if defined(EASYAIOT_BM1684)
    unsigned int chipId = 0;
    requireBm(bm_get_chipid(handle_, &chipId), "bm_get_chipid");
    if (chipId != 0x1684) throw std::runtime_error("selected Sophon device is not BM1684");
#endif
    runtime_ = bmrt_create(handle_);
    if (!runtime_) throw std::runtime_error("bmrt_create failed");
    if (!bmrt_load_bmodel(runtime_, model_.path.c_str())) {
        throw std::runtime_error("bmrt_load_bmodel failed: " + model_.path);
    }
    const int networks = bmrt_get_network_number(runtime_);
    if (networks != 1) {
        throw std::runtime_error("BModel must contain exactly one YOLO network");
    }
    const char** names = nullptr;
    bmrt_get_network_names(runtime_, &names);
    std::unique_ptr<const char*, decltype(&std::free)> networkNames(names, &std::free);
    if (!names || !names[0]) throw std::runtime_error("bmrt_get_network_names failed");
    networkName_ = names[0];
    network_ = bmrt_get_network_info(runtime_, networkName_.c_str());
    if (!network_ || network_->input_num != 1 || network_->stage_num < 1) {
        throw std::runtime_error("BModel requires one input and at least one static stage");
    }
#if defined(EASYAIOT_BM1684)
    if (network_->is_dynamic) throw std::runtime_error("BM1684 requires a static BModel");
    const auto [inputZeroPoints, outputZeroPoints] = bm1684ZeroPoints(*network_, 0);
    inputZeroPoint_ = inputZeroPoints ? inputZeroPoints[0] : 0;
    outputZeroPoints_ = outputZeroPoints;
#else
    if (network_->is_dynamic || network_->core_num != 1) {
        throw std::runtime_error("BM1688 requires a static single-core BModel for independent core 0 and core 1 workers");
    }
    inputZeroPoint_ = network_->input_zero_point ? network_->input_zero_point[0] : 0;
    outputZeroPoints_ = network_->output_zero_point;
#endif

    // Prefer the largest static batch stage; workers fill a partial batch by
    // repeating the newest device frame, keeping all device allocations stable.
    int bestBatch = 0;
    for (int stage = 0; stage < network_->stage_num; ++stage) {
        const bm_shape_t& shape = network_->stages[stage].input_shapes[0];
        if (shape.num_dims != 4) continue;
        const int candidate = shape.dims[0];
        if (candidate > bestBatch) {
            stageIndex_ = stage;
            bestBatch = candidate;
        }
    }
    if (bestBatch <= 0) throw std::runtime_error("BModel has no supported 4-D input stage");
    const bm_shape_t& inputShape = network_->stages[stageIndex_].input_shapes[0];
    batch_ = inputShape.dims[0];
    nchw_ = inputShape.dims[1] == 3;
#if defined(EASYAIOT_BM1684)
    if (!nchw_) throw std::runtime_error("BM1684 requires planar RGB NCHW input");
#endif
    inputHeight_ = nchw_ ? inputShape.dims[2] : inputShape.dims[1];
    inputWidth_ = nchw_ ? inputShape.dims[3] : inputShape.dims[2];
    if (batch_ < 1 || batch_ > 16 || inputWidth_ <= 0 || inputHeight_ <= 0) {
        throw std::runtime_error("unsupported BModel input shape");
    }

#if defined(EASYAIOT_BM1684)
    const auto* outputShapes = network_->stages[stageIndex_].output_shapes;
    const bool threeYoloV5Heads = network_->output_num == 3 &&
        std::all_of(outputShapes, outputShapes + 3, [this](const bm_shape_t& shape) {
            return isYoloV5Head(shape);
        });
    const auto& outputShape = outputShapes[0];
    const int classes = static_cast<int>(classes_.size());
    const bool singleOutput = network_->output_num == 1 && outputShape.num_dims == 3 &&
        outputShape.dims[0] == batch_ && outputShape.dims[1] > 0 && outputShape.dims[2] > 0;
    const bool decodedOutput = singleOutput &&
        (outputShape.dims[1] == classes + 4 || outputShape.dims[2] == classes + 4 ||
         outputShape.dims[2] == classes + 5);
    // Preserve existing dense one- and two-class models where their shapes overlap.
    endToEndOutput_ = singleOutput && !decodedOutput && outputShape.dims[2] == 6;
    if (classes == 0 || (!threeYoloV5Heads && !decodedOutput && !endToEndOutput_)) {
        throw std::runtime_error("BM1684 requires a supported YOLO output layout and matching class labels");
    }
#endif

    allocateImages();
    allocateOutputs();
#if !defined(EASYAIOT_BM1684)
    const int core[] = {coreId_};
    if (!bmrt_pre_alloc_neuron_multi_cores(
            runtime_, networkName_.c_str(), stageIndex_, core, 1)) {
        throw std::runtime_error("bmrt_pre_alloc_neuron_multi_cores failed on core " +
                                 std::to_string(coreId_));
    }
#endif
    std::cerr << "[" << kRuntimeName << "] core=" << coreId_ << " network=" << networkName_
              << " batch=" << batch_ << " input=" << inputWidth_ << "x" << inputHeight_
              << " outputs=" << network_->output_num << '\n';
}

void SophonEngine::allocateImages() {
    resized_.resize(batch_);
    converted_.resize(batch_);
    const int alignedWidth = (inputWidth_ + 63) & ~63;
    int strides[] = {alignedWidth, alignedWidth, alignedWidth};
    for (int index = 0; index < batch_; ++index) {
        requireBm(
            bm_image_create(handle_, inputHeight_, inputWidth_, FORMAT_RGB_PLANAR,
                            DATA_TYPE_EXT_1N_BYTE, &resized_[index], strides),
            "bm_image_create resized");
    }
    requireBm(bm_image_alloc_contiguous_mem(batch_, resized_.data()),
              "bm_image_alloc_contiguous_mem resized");
    resizedAllocated_ = true;

    const auto dtype = network_->input_dtypes[0];
    bm_image_data_format_ext imageType = DATA_TYPE_EXT_FLOAT32;
    if (dtype == BM_INT8) imageType = DATA_TYPE_EXT_1N_BYTE_SIGNED;
    else if (dtype == BM_UINT8) imageType = DATA_TYPE_EXT_1N_BYTE;
    else if (dtype != BM_FLOAT32) {
        throw std::runtime_error("only FP32/INT8/UINT8 BModel input is supported");
    }
    for (int index = 0; index < batch_; ++index) {
        requireBm(
            bm_image_create(handle_, inputHeight_, inputWidth_, FORMAT_RGB_PLANAR,
                            imageType, &converted_[index]),
            "bm_image_create converted");
    }
    requireBm(bm_image_alloc_contiguous_mem(batch_, converted_.data()),
              "bm_image_alloc_contiguous_mem converted");
    convertedAllocated_ = true;
}

void SophonEngine::allocateOutputs() {
    outputTensors_.resize(network_->output_num);
    outputMemory_.resize(network_->output_num);
    const auto& stage = network_->stages[stageIndex_];
    for (int index = 0; index < network_->output_num; ++index) {
        const std::size_t bytes = network_->max_output_bytes[index];
        requireBm(bm_malloc_device_byte(handle_, &outputMemory_[index], bytes),
                  "bm_malloc_device_byte output");
        bmrt_tensor_with_device(&outputTensors_[index], outputMemory_[index],
                                network_->output_dtypes[index], stage.output_shapes[index]);
    }
}

std::vector<std::vector<Detection>> SophonEngine::infer(const std::vector<cv::Mat>& frames) {
    if (!runtime_) initialize();
    if (frames.empty()) return {};
    if (frames.size() > static_cast<std::size_t>(batch_)) {
        throw std::runtime_error("infer batch exceeds BModel batch");
    }


    for (int index = 0; index < batch_; ++index) {
        cv::Mat& frame = const_cast<cv::Mat&>(frames[std::min<std::size_t>(index, frames.size() - 1)]);
        bm_image source{};
        if (!frame.avOK() || !frame.avAddr(0)) {
            throw std::runtime_error(std::string(kRuntimeName) + " requires a device-backed decoded frame");
        }
        if (cv::bmcv::toBMI(frame, &source, true) != 0) {
            throw std::runtime_error("cv::bmcv::toBMI failed; Sophon device frame is required");
        }
        auto destroyImage = [](bm_image* image) { destroyBmImage(image); };
        const std::unique_ptr<bm_image, decltype(destroyImage)> borrowed(&source, destroyImage);

        const float ratio = std::min(
            static_cast<float>(inputWidth_) / source.width,
            static_cast<float>(inputHeight_) / source.height);
        bmcv_padding_atrr_t padding{};
        padding.dst_crop_w = static_cast<int>(std::round(source.width * ratio));
        padding.dst_crop_h = static_cast<int>(std::round(source.height * ratio));
        padding.dst_crop_stx = (inputWidth_ - padding.dst_crop_w) / 2;
        padding.dst_crop_sty = (inputHeight_ - padding.dst_crop_h) / 2;
        padding.padding_r = 114;
        padding.padding_g = 114;
        padding.padding_b = 114;
        padding.if_memset = 1;
        bmcv_rect_t crop{0, 0, static_cast<decltype(bmcv_rect_t::crop_w)>(source.width),
                        static_cast<decltype(bmcv_rect_t::crop_h)>(source.height)};
        requireBm(
            bmcv_image_vpp_convert_padding(handle_, 1, source, &resized_[index],
                                           &padding, &crop, BMCV_INTER_NEAREST),
            "bmcv_image_vpp_convert_padding");
    }

    bmcv_convert_to_attr conversion{};
    const float alpha = network_->input_scales[0] / 255.0F;
    conversion.alpha_0 = alpha;
    conversion.alpha_1 = alpha;
    conversion.alpha_2 = alpha;
    conversion.beta_0 = inputZeroPoint_;
    conversion.beta_1 = inputZeroPoint_;
    conversion.beta_2 = inputZeroPoint_;
    requireBm(bmcv_image_convert_to(handle_, batch_, conversion,
                                    resized_.data(), converted_.data()),
              "bmcv_image_convert_to");

    bm_device_mem_t inputMemory{};
    requireBm(bm_image_get_contiguous_device_mem(batch_, converted_.data(), &inputMemory),
              "bm_image_get_contiguous_device_mem");
    bm_tensor_t input{};
    bmrt_tensor_with_device(&input, inputMemory, network_->input_dtypes[0],
                            network_->stages[stageIndex_].input_shapes[0]);
#if defined(EASYAIOT_BM1684)
    if (!bmrt_launch_tensor_ex(runtime_, networkName_.c_str(), &input, 1,
                              outputTensors_.data(), network_->output_num, true, false)) {
        throw std::runtime_error("bmrt_launch_tensor_ex failed");
    }
    requireBm(bm_thread_sync(handle_), "bm_thread_sync");
#else
    const int core[] = {coreId_};
    if (!bmrt_launch_tensor_multi_cores(
            runtime_, networkName_.c_str(), &input, 1, outputTensors_.data(),
            network_->output_num, true, false, core, 1)) {
        throw std::runtime_error("bmrt_launch_tensor_multi_cores failed");
    }
    requireBm(bm_thread_sync_from_core(handle_, coreId_), "bm_thread_sync_from_core");
#endif

    std::vector<std::vector<Detection>> results(frames.size());
    for (int outputIndex = 0; outputIndex < network_->output_num; ++outputIndex) {
        const auto host = readOutput(outputIndex);
        const auto& shape = outputTensors_[outputIndex].shape;
        for (std::size_t batchIndex = 0; batchIndex < frames.size(); ++batchIndex) {
            auto decoded = decodeOutput(host, shape, static_cast<int>(batchIndex),
                                        frames[batchIndex].cols, frames[batchIndex].rows);
            results[batchIndex].insert(results[batchIndex].end(), decoded.begin(), decoded.end());
        }
    }
#if defined(EASYAIOT_BM1684)
    if (endToEndOutput_) return results;
#endif
    for (auto& detections : results) nms(detections, nmsThreshold_);
    return results;
}

std::vector<float> SophonEngine::readOutput(int outputIndex) {
    const auto& tensor = outputTensors_.at(outputIndex);
    const std::size_t count = shapeCount(tensor.shape);
    std::vector<float> output(count);
    if (tensor.dtype == BM_FLOAT32) {
        requireBm(bm_memcpy_d2s_partial(handle_, output.data(), tensor.device_mem,
                                       bmrt_tensor_bytesize(&tensor)), "bm_memcpy_d2s_partial FP32");
        return output;
    }
    if (tensor.dtype == BM_INT8) {
        std::vector<std::int8_t> raw(count);
        requireBm(bm_memcpy_d2s_partial(handle_, raw.data(), tensor.device_mem,
                                       bmrt_tensor_bytesize(&tensor)), "bm_memcpy_d2s_partial INT8");
        const float scale = network_->output_scales[outputIndex];
        const int zero = outputZeroPoints_ ? outputZeroPoints_[outputIndex] : 0;
        for (std::size_t i = 0; i < count; ++i) output[i] = (raw[i] - zero) * scale;
        return output;
    }
    if (tensor.dtype == BM_UINT8) {
        std::vector<std::uint8_t> raw(count);
        requireBm(bm_memcpy_d2s_partial(handle_, raw.data(), tensor.device_mem,
                                       bmrt_tensor_bytesize(&tensor)), "bm_memcpy_d2s_partial UINT8");
        const float scale = network_->output_scales[outputIndex];
        const int zero = outputZeroPoints_ ? outputZeroPoints_[outputIndex] : 0;
        for (std::size_t i = 0; i < count; ++i) output[i] = (raw[i] - zero) * scale;
        return output;
    }
    throw std::runtime_error("unsupported BModel output dtype; use FP32/INT8/UINT8 output");
}

std::vector<Detection> SophonEngine::decodeOutput(
    const std::vector<float>& output, const bm_shape_t& shape, int batchIndex,
    int sourceWidth, int sourceHeight) const {
    std::vector<Detection> detections;
    if (batchIndex < 0 || batchIndex >= shape.dims[0]) return detections;
#if defined(EASYAIOT_BM1684)
    if (isYoloV5Head(shape)) {
        const std::size_t perBatch = shapeCount(shape) / shape.dims[0];
        if (output.size() < perBatch * (batchIndex + 1)) return detections;
        return decodeYoloV5Head(output.data() + perBatch * batchIndex, shape, sourceWidth, sourceHeight);
    }
#endif
    if (shape.num_dims != 3) return detections;
    const int dim1 = shape.dims[1];
    const int dim2 = shape.dims[2];
#if defined(EASYAIOT_BM1684)
    const int classes = static_cast<int>(classes_.size());
    const bool channelsFirst = !endToEndOutput_ && dim1 == classes + 4;
    const bool yoloV5 = !channelsFirst && dim2 == classes + 5;
    const bool fused = endToEndOutput_;
#else
    const int attributesWithLabels = static_cast<int>(classes_.size()) + 4;
    const bool denseFirst = dim1 == attributesWithLabels && dim2 > dim1;
    const bool denseLast = dim2 == attributesWithLabels && dim1 > dim2;
    const bool channelsFirst = denseFirst ||
        (!denseLast && dim1 >= 6 && dim1 <= 512 && dim2 > dim1);
    const bool yoloV5 = false;
    const bool fused = !denseFirst && !denseLast && (channelsFirst ? dim1 : dim2) == 6;
#endif
    const int candidates = channelsFirst ? dim2 : dim1;
    const int attributes = channelsFirst ? dim1 : dim2;
    if (attributes < 5 || candidates <= 0) return detections;
    const std::size_t perBatch = static_cast<std::size_t>(dim1) * dim2;
    const std::size_t offset = perBatch * batchIndex;
    if (offset + perBatch > output.size()) return detections;

    auto at = [&](int candidate, int attribute) -> float {
        const std::size_t index = channelsFirst
            ? offset + static_cast<std::size_t>(attribute) * candidates + candidate
            : offset + static_cast<std::size_t>(candidate) * attributes + attribute;
        return output[index];
    };
    const float ratio = std::min(static_cast<float>(inputWidth_) / sourceWidth,
                                 static_cast<float>(inputHeight_) / sourceHeight);
    const float padX = (inputWidth_ - sourceWidth * ratio) * 0.5F;
    const float padY = (inputHeight_ - sourceHeight * ratio) * 0.5F;

    for (int candidate = 0; candidate < candidates; ++candidate) {
        Detection detection;
        if (fused) {
            detection.score = at(candidate, 4);
            if (detection.score < confidence_) continue;
#if defined(EASYAIOT_BM1684)
            const float classId = at(candidate, 5);
            if (!(classId >= 0.0F && classId < classes)) continue;
            detection.classId = static_cast<int>(classId);
#else
            detection.classId = static_cast<int>(std::round(at(candidate, 5)));
#endif
            detection.x1 = (at(candidate, 0) - padX) / ratio;
            detection.y1 = (at(candidate, 1) - padY) / ratio;
            detection.x2 = (at(candidate, 2) - padX) / ratio;
            detection.y2 = (at(candidate, 3) - padY) / ratio;
        } else {
            int bestClass = -1;
            float bestScore = 0.0F;
            const int firstClass = yoloV5 ? 5 : 4;
            const float objectness = yoloV5 ? at(candidate, 4) : 1.0F;
            for (int cls = firstClass; cls < attributes; ++cls) {
                const float score = at(candidate, cls) * objectness;
                if (score > bestScore) { bestScore = score; bestClass = cls - firstClass; }
            }
            if (bestScore < confidence_) continue;
            const float cx = at(candidate, 0);
            const float cy = at(candidate, 1);
            const float width = at(candidate, 2);
            const float height = at(candidate, 3);
            detection.score = bestScore;
            detection.classId = bestClass;
            detection.x1 = (cx - width * 0.5F - padX) / ratio;
            detection.y1 = (cy - height * 0.5F - padY) / ratio;
            detection.x2 = (cx + width * 0.5F - padX) / ratio;
            detection.y2 = (cy + height * 0.5F - padY) / ratio;
        }
        detection.x1 = std::clamp(detection.x1, 0.0F, static_cast<float>(sourceWidth - 1));
        detection.y1 = std::clamp(detection.y1, 0.0F, static_cast<float>(sourceHeight - 1));
        detection.x2 = std::clamp(detection.x2, 0.0F, static_cast<float>(sourceWidth - 1));
        detection.y2 = std::clamp(detection.y2, 0.0F, static_cast<float>(sourceHeight - 1));
#if defined(EASYAIOT_BM1684)
        if (fused && !(detection.x2 > detection.x1 && detection.y2 > detection.y1)) continue;
#endif
        detection.modelId = model_.id;
        detection.className = detection.classId >= 0 && detection.classId < static_cast<int>(classes_.size())
            ? classes_[detection.classId]
            : "class_" + std::to_string(detection.classId);
        detections.push_back(std::move(detection));
    }
    return detections;
}

#if defined(EASYAIOT_BM1684)
bool SophonEngine::isYoloV5Head(const bm_shape_t& shape) const {
    if (shape.num_dims != 5 || shape.dims[0] != batch_ || shape.dims[1] != 3 ||
        shape.dims[2] <= 0 || shape.dims[3] <= 0 ||
        shape.dims[4] != static_cast<int>(classes_.size()) + 5) return false;
    for (const int stride : {8, 16, 32}) {
        if (shape.dims[2] == inputHeight_ / stride && shape.dims[3] == inputWidth_ / stride &&
            inputHeight_ % stride == 0 && inputWidth_ % stride == 0) return true;
    }
    return false;
}

std::vector<Detection> SophonEngine::decodeYoloV5Head(
    const float* output, const bm_shape_t& shape, int sourceWidth, int sourceHeight) const {
    // Standard YOLOv5 P5 anchors for heads at strides 8, 16 and 32.
    constexpr int anchors[3][3][2] = {
        {{10, 13}, {16, 30}, {33, 23}},
        {{30, 61}, {62, 45}, {59, 119}},
        {{116, 90}, {156, 198}, {373, 326}},
    };
    const int rows = shape.dims[2];
    const int columns = shape.dims[3];
    const int attributes = shape.dims[4];
    const int stride = inputWidth_ / columns;
    const auto& headAnchors = anchors[stride == 8 ? 0 : stride == 16 ? 1 : 2];
    const auto sigmoid = [](float value) { return 1.0F / (1.0F + std::exp(-value)); };
    const float ratio = std::min(static_cast<float>(inputWidth_) / sourceWidth,
                                 static_cast<float>(inputHeight_) / sourceHeight);
    const int padX = (inputWidth_ - static_cast<int>(std::round(sourceWidth * ratio))) / 2;
    const int padY = (inputHeight_ - static_cast<int>(std::round(sourceHeight * ratio))) / 2;
    const auto clampX = [&](float x) {
        return std::clamp((x - padX) / ratio, 0.0F, static_cast<float>(sourceWidth - 1));
    };
    const auto clampY = [&](float y) {
        return std::clamp((y - padY) / ratio, 0.0F, static_cast<float>(sourceHeight - 1));
    };

    std::vector<Detection> detections;
    for (int anchor = 0; anchor < 3; ++anchor) {
        for (int cell = 0; cell < rows * columns; ++cell, output += attributes) {
            const float objectness = sigmoid(output[4]);
            if (objectness < confidence_) continue;
            const float* best = std::max_element(output + 5, output + attributes);
            const float score = sigmoid(*best) * objectness;
            if (score < confidence_) continue;
            const float x = (sigmoid(output[0]) * 2 - 0.5F + cell % columns) * stride;
            const float y = (sigmoid(output[1]) * 2 - 0.5F + cell / columns) * stride;
            const float w = sigmoid(output[2]) * 2;
            const float h = sigmoid(output[3]) * 2;
            const float halfWidth = w * w * headAnchors[anchor][0] * 0.5F;
            const float halfHeight = h * h * headAnchors[anchor][1] * 0.5F;
            const int classId = static_cast<int>(best - (output + 5));
            detections.push_back({
                clampX(x - halfWidth), clampY(y - halfHeight),
                clampX(x + halfWidth), clampY(y + halfHeight),
                score, classId, model_.id, classes_[classId],
            });
        }
    }
    return detections;
}
#endif

void SophonEngine::nms(std::vector<Detection>& detections, float threshold) {
    std::sort(detections.begin(), detections.end(), [](const Detection& a, const Detection& b) {
        return a.score > b.score;
    });
    std::vector<Detection> kept;
    kept.reserve(detections.size());
    for (const auto& detection : detections) {
        const bool suppressed = std::any_of(kept.begin(), kept.end(), [&](const Detection& item) {
            return item.classId == detection.classId && overlap(item, detection) > threshold;
        });
        if (!suppressed) kept.push_back(detection);
    }
    detections.swap(kept);
}

}  // namespace easyaiot::bm1688
