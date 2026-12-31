#pragma once

#include <cstdint>
#include <memory>
#include <string>

extern "C" {
#include <libavutil/frame.h>
struct AVCodecContext;
struct AVFormatContext;
struct AVBufferRef;
struct AVPacket;
}

namespace easyaiot::amd {

struct DecodedFrame {
    std::uint64_t sequence{0};
    std::shared_ptr<void> owner;
    const unsigned char* y{nullptr};
    const unsigned char* uv{nullptr};
    int yPitch{0};
    int uvPitch{0};
    int width{0};
    int height{0};
    int fpsNum{0};
    int fpsDen{1};
    int bitrateKbps{0};
    bool bitrateReady{false};

    bool valid() const noexcept { return owner && y && uv; }
};

class VaapiDecoder {
public:
    VaapiDecoder(std::string source, std::string vaapiDevice, int extraSurfaces);
    ~VaapiDecoder();

    VaapiDecoder(const VaapiDecoder&) = delete;
    VaapiDecoder& operator=(const VaapiDecoder&) = delete;

    DecodedFrame next();
    static void validateHardware(const std::string& vaapiDevice);
    static constexpr const char* endpoint = "vaapi-vcn-surface";

private:
    static AVPixelFormat selectVaapiFormat(AVCodecContext* context, const AVPixelFormat* formats);
    void open();
    DecodedFrame receive();

    std::string source_;
    std::string vaapiDevice_;
    int extraSurfaces_{16};
    int videoStream_{-1};
    bool inputEnded_{false};
    int fpsNum_{25};
    int fpsDen_{1};
    int lastOutputWidth_{0};
    int lastOutputHeight_{0};
    std::int64_t declaredBitRate_{0};
    double streamTimeBase_{0.0};
    bool estimateActive_{false};
    std::int64_t estimateStartTimestamp_{0};
    std::int64_t estimateLastTimestamp_{0};
    std::uint64_t inputPacketBytes_{0};
    int inputBitrateKbps_{0};
    bool inputBitrateReady_{false};
    AVFormatContext* format_{nullptr};
    AVCodecContext* codec_{nullptr};
    AVBufferRef* hardwareDevice_{nullptr};
    AVPacket* packet_{nullptr};
    AVFrame* receiveFrame_{nullptr};
    std::uint64_t sequence_{0};
};

}  // namespace easyaiot::amd
