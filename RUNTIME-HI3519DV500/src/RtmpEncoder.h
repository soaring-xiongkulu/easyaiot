#pragma once

#include "Config.h"

#include <cstdint>
#include <vector>

struct AVFormatContext;
struct AVStream;

namespace easyaiot::hisi {

// Muxes Annex-B H264 access units produced by MPP VENC into FLV/RTMP via FFmpeg.
class RtmpEncoder {
public:
    explicit RtmpEncoder(const RuntimeConfig& config);
    ~RtmpEncoder();

    RtmpEncoder(const RtmpEncoder&) = delete;
    RtmpEncoder& operator=(const RtmpEncoder&) = delete;

    void validateHardware() const;
    bool push(const std::vector<std::uint8_t>& annexB);
    void close();

private:
    bool openOutput();
    void closeOutput();

    const RuntimeConfig& config_;
    AVFormatContext* format_ = nullptr;
    AVStream* stream_ = nullptr;
    std::vector<std::uint8_t> sps_;
    std::vector<std::uint8_t> pps_;
    bool headerWritten_ = false;
    std::int64_t frameIndex_ = 0;
    int ptsStepMs_ = 40;
};

}  // namespace easyaiot::hisi
