#pragma once

#include "Config.h"
#include "OnnxEngine.h"
#include "VaapiDecoder.h"

#include <cstdint>
#include <memory>
#include <vector>

namespace easyaiot::amd {

class RtmpEncoder {
public:
    explicit RtmpEncoder(const RuntimeConfig& config);
    ~RtmpEncoder();

    RtmpEncoder(const RtmpEncoder&) = delete;
    RtmpEncoder& operator=(const RtmpEncoder&) = delete;

    void push(const DecodedFrame& frame, const std::vector<Detection>& detections);
    bool enabled() const noexcept;
    static void validateHardware(const RuntimeConfig& config);

private:
    struct Impl;
    std::unique_ptr<Impl> impl_;
};

}  // namespace easyaiot::amd
