#pragma once

#include <cstdint>
#include <memory>
#include <string>

#ifndef NVIDIA_JETSON
extern "C" {
#include <libavutil/frame.h>
struct AVCodecContext;
struct AVFormatContext;
struct AVBufferRef;
struct AVPacket;
}
#endif

namespace easyaiot::nvidia {

struct DeviceFrame {
    std::uint64_t sequence{0};
    // Keeps both CUDA planes alive through queue drops and stream synchronization.
    std::shared_ptr<void> owner;
    const unsigned char* y{nullptr};
    const unsigned char* uv{nullptr};
    int yPitch{0};
    int uvPitch{0};
    int width{0};
    int height{0};
};

class NvDecoder {
public:
    NvDecoder(std::string source, int cudaDevice, int extraSurfaces);
    ~NvDecoder();

    NvDecoder(const NvDecoder&) = delete;
    NvDecoder& operator=(const NvDecoder&) = delete;

    DeviceFrame next();
    static void validateHardware();
#ifdef NVIDIA_JETSON
    static constexpr const char* endpoint = "jetson-nvv4l2decoder-nvmm-egl";
#else
    static constexpr const char* endpoint = "nvdec-cuda-surface";
#endif

private:
#ifdef NVIDIA_JETSON
    struct Pipeline;
    std::unique_ptr<Pipeline> pipeline_;
#else
    static AVPixelFormat selectCudaFormat(AVCodecContext* context, const AVPixelFormat* formats);
    void open();
    DeviceFrame receive();

    std::string source_;
    int cudaDevice_{0};
    int extraSurfaces_{16};
    int videoStream_{-1};
    bool inputEnded_{false};
    struct AVFormatContext* format_{nullptr};
    struct AVCodecContext* codec_{nullptr};
    struct AVBufferRef* hardwareDevice_{nullptr};
    struct AVPacket* packet_{nullptr};
    struct AVFrame* receiveFrame_{nullptr};
#endif
    std::uint64_t sequence_{0};
};

}  // namespace easyaiot::nvidia
