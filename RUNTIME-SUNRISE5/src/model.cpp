#include "runtime.h"
#include <dnn/hb_dnn.h>
#include <opencv2/imgproc.hpp>
#include <array>
#include <cmath>
#include <cstring>
#include <fstream>

namespace {
constexpr int bins = 16;

void allocate(hbDNNTensor& tensor) {
    auto size = tensor.properties.alignedByteSize;
    if (size <= 0) throw std::runtime_error("invalid tensor size");
    check(hbSysAllocCachedMem(&tensor.sysMem[0], size), "hbSysAllocCachedMem");
}

float distance(const int32_t* data, const float* scale) {
    float logits[bins];
    for (int i = 0; i < bins; ++i) logits[i] = data[i] * scale[i];
    const float peak = *std::max_element(logits, logits + bins);
    float sum = 0, weighted = 0;
    for (int i = 0; i < bins; ++i) {
        const float weight = std::exp(logits[i] - peak);
        weighted += weight * i;
        sum += weight;
    }
    return weighted / sum;
}

std::vector<Detection> suppress(std::vector<Detection>& boxes) {
    std::sort(boxes.begin(), boxes.end(), [](const auto& a, const auto& b) {
        return a.score > b.score;
    });
    std::vector<Detection> keep;
    for (const auto& candidate : boxes) {
        bool overlap = false;
        for (const auto& prior : keep) {
            if (prior.label != candidate.label) continue;
            double area = (prior.box & candidate.box).area();
            if (area > .45 * (prior.box.area() + candidate.box.area() - area)) {
                overlap = true;
                break;
            }
        }
        if (!overlap) keep.push_back(candidate);
        if (keep.size() == 300) break;
    }
    return keep;
}
}

struct Model::Impl {
    hbPackedDNNHandle_t packed{};
    hbDNNHandle_t model{};
    hbDNNTensor input{};
    std::array<hbDNNTensor, 6> outputs{};
    int side = 0;

    ~Impl() {
        for (auto& output : outputs)
            if (output.sysMem[0].virAddr) hbSysFreeMem(&output.sysMem[0]);
        if (input.sysMem[0].virAddr) hbSysFreeMem(&input.sysMem[0]);
        if (packed) hbDNNRelease(packed);
    }

    void load(const char* path, int classes) {
        check(hbDNNInitializeFromFiles(&packed, &path, 1), "hbDNNInitializeFromFiles");
        const char** names = nullptr;
        int count = 0;
        check(hbDNNGetModelNameList(&names, &count, packed), "model list");
        if (count != 1) throw std::runtime_error("expected one model per .bin");
        check(hbDNNGetModelHandle(&model, packed, names[0]), "model handle");
        check(hbDNNGetInputCount(&count, model), "input count");
        if (count != 1) throw std::runtime_error("expected one NV12 input");
        auto& p = input.properties;
        check(hbDNNGetInputTensorProperties(&p, model, 0), "input properties");
        side = p.validShape.dimensionSize[2];
        if (p.tensorType != HB_DNN_IMG_TYPE_NV12 || p.tensorLayout != HB_DNN_LAYOUT_NCHW ||
            p.validShape.numDimensions != 4 || p.validShape.dimensionSize[0] != 1 ||
            side != p.validShape.dimensionSize[3] || side < 32 || side > 4096 || side % 32 ||
            p.alignedByteSize != side * side * 3 / 2)
            throw std::runtime_error("expected square packed NV12 input, multiple of 32");
        allocate(input);
        check(hbDNNGetOutputCount(&count, model), "output count");
        if (count != 6) throw std::runtime_error("expected six YOLOv8 detection heads");
        for (int i = 0; i < count; ++i) {
            auto& out = outputs[i];
            auto& t = out.properties;
            check(hbDNNGetOutputTensorProperties(&t, model, i), "output properties");
            const int cells = side / (8 << (i / 2));
            const int channels = i % 2 ? 4 * bins : classes;
            auto* dims = t.validShape.dimensionSize;
            if (t.tensorLayout != HB_DNN_LAYOUT_NHWC || t.validShape.numDimensions != 4 ||
                dims[0] != 1 || dims[1] != cells || dims[2] != cells || dims[3] != channels ||
                t.stride[3] != 4 || t.stride[2] != channels * 4 ||
                t.stride[1] != cells * channels * 4 || t.alignedByteSize < cells * cells * channels * 4)
                throw std::runtime_error("invalid NHWC YOLOv8 head or label count");
            if (i % 2) {
                if (t.tensorType != HB_DNN_TENSOR_TYPE_S32 || t.quantiType != SCALE ||
                    t.scale.scaleLen != channels || t.quantizeAxis != 3 || t.scale.zeroPointLen)
                    throw std::runtime_error("expected per-channel symmetric S32 DFL");
            } else if (t.tensorType != HB_DNN_TENSOR_TYPE_F32 || t.quantiType != NONE) {
                throw std::runtime_error("expected float32 class logits");
            }
            allocate(out);
        }
    }

    void forward() {
        check(hbSysFlushMem(&input.sysMem[0], HB_SYS_MEM_CACHE_CLEAN), "flush input");
        hbDNNInferCtrlParam ctrl{};
        HB_DNN_INITIALIZE_INFER_CTRL_PARAM(&ctrl);
        hbDNNTaskHandle_t task{};
        auto* output = outputs.data();
        check(hbDNNInfer(&task, &output, &input, model, &ctrl), "hbDNNInfer");
        int status = hbDNNWaitTaskDone(task, 0);
        int release = hbDNNReleaseTask(task);
        check(status, "hbDNNWaitTaskDone");
        check(release, "hbDNNReleaseTask");
        for (auto& tensor : outputs)
            check(hbSysFlushMem(&tensor.sysMem[0], HB_SYS_MEM_CACHE_INVALIDATE), "invalidate output");
    }
};

Model::Model(const std::string& path, const std::string& names, const std::string& id)
    : impl(std::make_unique<Impl>()), id(id) {
    if (path.size() < 5 || path.substr(path.size()-4) != ".bin")
        throw std::runtime_error("Sunrise 5 requires a X5 NV12 .bin");
    std::ifstream file(names);
    for (std::string line; std::getline(file, line); ) {
        if (!line.empty() && line.back() == '\r') line.pop_back();
        if (!line.empty()) labels.push_back(line);
    }
    if (labels.empty() || labels.size() > 4096) throw std::runtime_error("invalid classes_path");
    impl->load(path.c_str(), static_cast<int>(labels.size()));
}
Model::~Model() = default;

std::vector<Detection> Model::infer(const cv::Mat& bgr, float threshold) {
    const int side = impl->side;
    const float scale = float(side) / std::max(bgr.cols, bgr.rows);
    int w = std::max(1, cvRound(bgr.cols * scale)), h = std::max(1, cvRound(bgr.rows * scale));
    int left = (side-w)/2, top = (side-h)/2;
    cv::Mat padded(side, side, CV_8UC3, cv::Scalar::all(114)), i420;
    cv::resize(bgr, padded(cv::Rect(left, top, w, h)), {w, h});
    cv::cvtColor(padded, i420, cv::COLOR_BGR2YUV_I420);
    auto* dst = static_cast<uint8_t*>(impl->input.sysMem[0].virAddr);
    int pixels = side * side;
    std::memcpy(dst, i420.data, pixels);
    for (int i = 0; i < pixels/4; ++i) {
        dst[pixels + 2*i] = i420.data[pixels + i];
        dst[pixels + 2*i + 1] = i420.data[pixels + pixels/4 + i];
    }
    impl->forward();
    std::vector<Detection> boxes;
    const float cutoff = std::log(threshold / (1 - threshold));
    for (int level = 0; level < 3; ++level) {
        int stride = 8 << level, cells = side/stride;
        const auto& cls = impl->outputs[level*2];
        const auto& reg = impl->outputs[level*2+1];
        auto* scores = static_cast<const float*>(cls.sysMem[0].virAddr);
        auto* raw = static_cast<const int32_t*>(reg.sysMem[0].virAddr);
        for (int i = 0; i < cells*cells; ++i) {
            auto* row = scores + i*labels.size();
            auto* best = std::max_element(row, row + labels.size());
            if (!std::isfinite(*best) || *best < cutoff) continue;
            float d[4];
            for (int j = 0; j < 4; ++j)
                d[j] = distance(raw + (i*4+j)*bins, reg.properties.scale.scaleData + j*bins);
            float x = i%cells + .5f, y = i/cells + .5f;
            cv::Point a(cvRound(((x-d[0])*stride-left)/scale), cvRound(((y-d[1])*stride-top)/scale));
            cv::Point b(cvRound(((x+d[2])*stride-left)/scale), cvRound(((y+d[3])*stride-top)/scale));
            auto box = cv::Rect(a, b) & cv::Rect(0, 0, bgr.cols, bgr.rows);
            if (!box.empty()) boxes.push_back({int(best-row), 1.f/(1.f+std::exp(-*best)), box});
        }
    }
    return suppress(boxes);
}
