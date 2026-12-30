#pragma once

#include "Config.h"
#include "HipPreprocess.h"
#include "VaapiDecoder.h"

#include <cstddef>
#include <cstdint>
#include <memory>
#include <string>
#include <vector>

namespace easyaiot::amd {

struct Detection {
    float x1{0};
    float y1{0};
    float x2{0};
    float y2{0};
    float score{0};
    int classId{0};
    int modelId{0};
    std::string className;
};

class OnnxSession;

class OnnxModel {
public:
    OnnxModel(ModelConfig config, float confidence, float nmsThreshold);

    OnnxModel(const OnnxModel&) = delete;
    OnnxModel& operator=(const OnnxModel&) = delete;

    std::unique_ptr<OnnxSession> createSession(int deviceId);
    std::size_t modelBytes() const noexcept { return modelBytes_; }

private:
    friend class OnnxSession;
    ModelConfig config_;
    float confidence_{0.5F};
    float nmsThreshold_{0.45F};
    std::vector<std::string> classes_;
    std::size_t modelBytes_{0};
};

class OnnxSession {
public:
    OnnxSession(OnnxModel& model, int deviceId);
    ~OnnxSession();

    OnnxSession(const OnnxSession&) = delete;
    OnnxSession& operator=(const OnnxSession&) = delete;

    std::vector<Detection> infer(const DecodedFrame& frame);
    std::size_t allocatedBytes() const noexcept { return allocatedBytes_; }
    int inputWidth() const noexcept { return inputWidth_; }
    int inputHeight() const noexcept { return inputHeight_; }

private:
    struct OutputBuffer {
        std::string name;
        std::vector<int64_t> shape;
        int elementType{0};
        std::size_t elements{0};
        std::vector<std::uint8_t> host;
    };

    void initialize(const std::string& modelPath, int deviceId);
    std::vector<Detection> decode(const DecodedFrame& frame, const Letterbox& transform) const;
    void warmup();

    OnnxModel& model_;
    int deviceId_{0};
    int inputWidth_{0};
    int inputHeight_{0};
    int inputElementType_{0};
    std::size_t inputElements_{0};
    std::size_t inputBytes_{0};
    std::size_t allocatedBytes_{0};
    std::string inputName_;
    std::vector<OutputBuffer> outputs_;
    std::vector<std::uint8_t> inputHost_;
    void* deviceNv12_{nullptr};
    std::size_t deviceNv12Bytes_{0};
    void* inputDevice_{nullptr};
    struct Impl;
    std::unique_ptr<Impl> impl_;
};

}  // namespace easyaiot::amd
