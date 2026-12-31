#include "RtmpEncoder.h"

#include "HipPreprocess.h"

extern "C" {
#include <libavcodec/avcodec.h>
#include <libavformat/avformat.h>
#include <libavutil/hwcontext.h>
#include <libavutil/imgutils.h>
#include <libavutil/opt.h>
}

#include <algorithm>
#include <cmath>
#include <cstring>
#include <filesystem>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

namespace easyaiot::amd {
namespace {

std::string ffmpegError(int code) {
    char buffer[AV_ERROR_MAX_STRING_SIZE]{};
    av_strerror(code, buffer, sizeof(buffer));
    return buffer;
}

GpuBox makeBox(const Detection& detection, float scaleX, float scaleY, int outputWidth,
               int outputHeight, int classId) {
    static constexpr unsigned char palette[][3] = {
        {76, 85, 255}, {150, 44, 21}, {29, 255, 107}, {210, 16, 146},
        {179, 171, 0}, {105, 212, 234}, {160, 60, 190}, {235, 128, 128},
    };
    const int colorIndex = std::abs(classId) % static_cast<int>(sizeof(palette) / sizeof(palette[0]));
    GpuBox box;
    box.x1 = std::clamp(detection.x1 * scaleX, 0.0F, static_cast<float>(outputWidth - 1));
    box.y1 = std::clamp(detection.y1 * scaleY, 0.0F, static_cast<float>(outputHeight - 1));
    box.x2 = std::clamp(detection.x2 * scaleX, 0.0F, static_cast<float>(outputWidth - 1));
    box.y2 = std::clamp(detection.y2 * scaleY, 0.0F, static_cast<float>(outputHeight - 1));
    box.y = palette[colorIndex][0];
    box.u = palette[colorIndex][1];
    box.v = palette[colorIndex][2];
    return box;
}

constexpr int kMaxOverlayBoxes = 256;
}  // namespace

struct RtmpEncoder::Impl {
    explicit Impl(const RuntimeConfig& config)
        : rtmpUrl(config.rtmpUrl),
          vaapiDevice(config.vaapiDevice),
          gop(config.gop),
          drawOverlay(config.drawOverlay) {}

    ~Impl() {
        close();
        if (destinationDevice_) hipFreeDevice(destinationDevice_);
        if (sourceDevice_) hipFreeDevice(sourceDevice_);
    }

    void close() {
        if (codec_ && format_ && format_->nb_streams > 0) {
            avcodec_send_frame(codec_, nullptr);
            try {
                drainPackets();
            } catch (const std::exception& error) {
                std::cerr << "[AMD VAAPI encode] flush failed: " << error.what() << '\n';
            }
        }
        if (format_) {
            if (format_->pb) av_write_trailer(format_);
            if (format_->pb) avio_closep(&format_->pb);
            avformat_free_context(format_);
            format_ = nullptr;
        }
        avcodec_free_context(&codec_);
        av_frame_free(&hostFrame_);
        av_frame_free(&vaapiFrame_);
        av_packet_free(&packet_);
        av_buffer_unref(&hwDevice_);
        if (boxesDevice_) {
            hipFreeDevice(boxesDevice_);
            boxesDevice_ = nullptr;
        }
        boxes_.clear();
        opened_ = false;
    }

    void open(int width, int height, int inputFpsNum, int inputFpsDen, int inputBitrateKbps) {
        frameCounter_ = 0;
        outputWidth = width;
        outputHeight = height;
        fpsNum = inputFpsNum > 0 ? inputFpsNum : 25;
        fpsDen = inputFpsDen > 0 ? inputFpsDen : 1;
        bitrateKbps = inputBitrateKbps;
        std::cerr << "[AMD VAAPI encode] output " << outputWidth << "x" << outputHeight
                  << " fps=" << fpsNum << "/" << fpsDen
                  << " bitrate=" << bitrateKbps << "kbps\n";
        avformat_network_init();
        int result = avformat_alloc_output_context2(&format_, nullptr, "flv", rtmpUrl.c_str());
        if (result < 0 || !format_) {
            throw std::runtime_error("create FLV output context failed: " + rtmpUrl);
        }
        const AVCodec* encoder = avcodec_find_encoder_by_name("h264_vaapi");
        if (!encoder) {
            throw std::runtime_error("FFmpeg h264_vaapi encoder is unavailable; software encode is forbidden");
        }
        codec_ = avcodec_alloc_context3(encoder);
        if (!codec_) throw std::runtime_error("allocate VAAPI encoder context failed");
        result = av_hwdevice_ctx_create(&hwDevice_, AV_HWDEVICE_TYPE_VAAPI,
                                        vaapiDevice.c_str(), nullptr, 0);
        if (result < 0) throw std::runtime_error("create VAAPI encode device failed: " + ffmpegError(result));
        codec_->width = outputWidth;
        codec_->height = outputHeight;
        codec_->time_base = AVRational{fpsDen, fpsNum};
        codec_->framerate = AVRational{fpsNum, fpsDen};
        codec_->pix_fmt = AV_PIX_FMT_VAAPI;
        if (bitrateKbps > 0) {
            codec_->bit_rate = static_cast<int64_t>(bitrateKbps) * 1000;
            codec_->rc_max_rate = codec_->bit_rate;
            codec_->rc_buffer_size = static_cast<int>(codec_->bit_rate);
        }
        codec_->gop_size = gop;
        codec_->max_b_frames = 0;
        codec_->flags |= AV_CODEC_FLAG_LOW_DELAY | AV_CODEC_FLAG_GLOBAL_HEADER;
        codec_->hw_device_ctx = av_buffer_ref(hwDevice_);
        codec_->hw_frames_ctx = av_hwframe_ctx_alloc(hwDevice_);
        if (!codec_->hw_frames_ctx) {
            throw std::runtime_error("allocate VAAPI frames context failed");
        }
        auto* frames = reinterpret_cast<AVHWFramesContext*>(codec_->hw_frames_ctx->data);
        frames->format = AV_PIX_FMT_VAAPI;
        frames->sw_format = AV_PIX_FMT_NV12;
        frames->width = outputWidth;
        frames->height = outputHeight;
        result = av_hwframe_ctx_init(codec_->hw_frames_ctx);
        if (result < 0) {
            throw std::runtime_error("init VAAPI frames context failed: " + ffmpegError(result));
        }
        result = avcodec_open2(codec_, encoder, nullptr);
        if (result < 0) throw std::runtime_error("open h264_vaapi encoder failed: " + ffmpegError(result));

        AVStream* stream = avformat_new_stream(format_, nullptr);
        if (!stream) throw std::runtime_error("create RTMP video stream failed");
        stream->time_base = codec_->time_base;
        result = avcodec_parameters_from_context(stream->codecpar, codec_);
        if (result < 0) throw std::runtime_error("copy encoder parameters failed: " + ffmpegError(result));

        result = avio_open2(&format_->pb, rtmpUrl.c_str(), AVIO_FLAG_WRITE, nullptr, nullptr);
        if (result < 0) throw std::runtime_error("open RTMP output failed: " + ffmpegError(result));
        result = avformat_write_header(format_, nullptr);
        if (result < 0) throw std::runtime_error("write RTMP header failed: " + ffmpegError(result));

        hostFrame_ = av_frame_alloc();
        vaapiFrame_ = av_frame_alloc();
        packet_ = av_packet_alloc();
        if (!hostFrame_ || !vaapiFrame_ || !packet_) {
            throw std::runtime_error("allocate encoder frames failed");
        }
        hostFrame_->format = AV_PIX_FMT_NV12;
        hostFrame_->width = outputWidth;
        hostFrame_->height = outputHeight;
        result = av_frame_get_buffer(hostFrame_, 32);
        if (result < 0) throw std::runtime_error("allocate host NV12 frame failed: " + ffmpegError(result));
        boxes_.resize(kMaxOverlayBoxes);
        boxesDevice_ = hipAllocDevice(boxes_.size() * sizeof(GpuBox));
        allocatedBytes_ += boxes_.size() * sizeof(GpuBox);
        opened_ = true;
    }

    void ensureBuffers(int sourceWidth, int sourceHeight) {
        const std::size_t sourceBytes = static_cast<std::size_t>(sourceWidth) * sourceHeight * 3 / 2;
        if (sourceBytes > sourceBytes_) {
            if (sourceDevice_) hipFreeDevice(sourceDevice_);
            sourceDevice_ = hipAllocDevice(sourceBytes);
            sourceBytes_ = sourceBytes;
            allocatedBytes_ += sourceBytes;
        }
        const std::size_t destinationBytes =
            static_cast<std::size_t>(outputWidth) * outputHeight * 3 / 2;
        if (destinationBytes > destinationBytes_) {
            if (destinationDevice_) hipFreeDevice(destinationDevice_);
            destinationDevice_ = hipAllocDevice(destinationBytes);
            destinationBytes_ = destinationBytes;
            allocatedBytes_ += destinationBytes;
        }
    }

    void drainPackets() {
        for (;;) {
            const int result = avcodec_receive_packet(codec_, packet_);
            if (result == AVERROR(EAGAIN) || result == AVERROR_EOF) return;
            if (result < 0) throw std::runtime_error("VAAPI encode failed: " + ffmpegError(result));
            av_packet_rescale_ts(packet_, codec_->time_base, format_->streams[0]->time_base);
            packet_->stream_index = 0;
            const int written = av_interleaved_write_frame(format_, packet_);
            av_packet_unref(packet_);
            if (written < 0) throw std::runtime_error("write RTMP packet failed: " + ffmpegError(written));
        }
    }

    void push(const DecodedFrame& frame, const std::vector<Detection>& detections) {
        if (opened_ &&
            (frame.width != outputWidth || frame.height != outputHeight ||
             (frame.fpsNum > 0 && frame.fpsDen > 0 &&
              (frame.fpsNum != fpsNum || frame.fpsDen != fpsDen)))) {
            close();
            skippedFrames_ = 0;
        }
        if (!opened_) {
            if (!frame.bitrateReady && ++skippedFrames_ < 150) return;
            open(frame.width, frame.height,
                 frame.fpsNum > 0 ? frame.fpsNum : 25,
                 frame.fpsDen > 0 ? frame.fpsDen : 1,
                 frame.bitrateReady ? frame.bitrateKbps : 0);
        }
        encode(frame, detections);
    }

    void encode(const DecodedFrame& frame, const std::vector<Detection>& detections) {
        ensureBuffers(frame.width, frame.height);
        hipUploadNv12(sourceDevice_, frame.y, frame.yPitch, frame.uv, frame.uvPitch,
                      frame.width, frame.height);
        int boxCount = 0;
        if (drawOverlay && !detections.empty()) {
            const float scaleX = static_cast<float>(outputWidth) / frame.width;
            const float scaleY = static_cast<float>(outputHeight) / frame.height;
            boxCount = static_cast<int>(std::min<std::size_t>(detections.size(), boxes_.size()));
            for (int index = 0; index < boxCount; ++index) {
                const auto& detection = detections[static_cast<std::size_t>(index)];
                boxes_[static_cast<std::size_t>(index)] =
                    makeBox(detection, scaleX, scaleY, outputWidth, outputHeight, detection.classId);
            }
            hipCopyToDevice(boxesDevice_, boxes_.data(),
                            static_cast<std::size_t>(boxCount) * sizeof(GpuBox));
        }
        launchNv12ScaleOverlay(sourceDevice_, frame.width, frame.height,
                               destinationDevice_, outputWidth, outputHeight,
                               boxCount > 0 ? boxesDevice_ : nullptr, boxCount);
        hipSynchronize();
        hipDownloadNv12(hostFrame_->data[0], hostFrame_->linesize[0],
                        hostFrame_->data[1], hostFrame_->linesize[1],
                        destinationDevice_, outputWidth, outputHeight);

        av_frame_unref(vaapiFrame_);
        vaapiFrame_->format = AV_PIX_FMT_VAAPI;
        vaapiFrame_->width = outputWidth;
        vaapiFrame_->height = outputHeight;
        int result = av_hwframe_get_buffer(codec_->hw_frames_ctx, vaapiFrame_, 0);
        if (result < 0) throw std::runtime_error("allocate VAAPI frame failed: " + ffmpegError(result));
        result = av_hwframe_transfer_data(vaapiFrame_, hostFrame_, 0);
        if (result < 0) throw std::runtime_error("upload NV12 frame to VAAPI failed: " + ffmpegError(result));
        vaapiFrame_->pts = frameCounter_++;

        result = avcodec_send_frame(codec_, vaapiFrame_);
        if (result < 0 && result != AVERROR(EAGAIN)) {
            throw std::runtime_error("VAAPI encode send frame failed: " + ffmpegError(result));
        }
        drainPackets();
    }

    std::string rtmpUrl;
    std::string vaapiDevice;
    int outputWidth{0};
    int outputHeight{0};
    int fpsNum{25};
    int fpsDen{1};
    int bitrateKbps{0};
    int gop{50};
    bool drawOverlay{true};
    bool opened_{false};
    std::uint64_t skippedFrames_{0};
    AVFormatContext* format_{nullptr};
    AVCodecContext* codec_{nullptr};
    AVBufferRef* hwDevice_{nullptr};
    AVFrame* hostFrame_{nullptr};
    AVFrame* vaapiFrame_{nullptr};
    AVPacket* packet_{nullptr};
    void* sourceDevice_{nullptr};
    std::size_t sourceBytes_{0};
    void* destinationDevice_{nullptr};
    std::size_t destinationBytes_{0};
    void* boxesDevice_{nullptr};
    std::vector<GpuBox> boxes_;
    std::int64_t frameCounter_{0};
    std::size_t allocatedBytes_{0};
};

RtmpEncoder::RtmpEncoder(const RuntimeConfig& config) {
    if (config.enableRtmp) impl_ = std::make_unique<Impl>(config);
}

RtmpEncoder::~RtmpEncoder() = default;

void RtmpEncoder::push(const DecodedFrame& frame, const std::vector<Detection>& detections) {
    if (impl_) impl_->push(frame, detections);
}

bool RtmpEncoder::enabled() const noexcept {
    return static_cast<bool>(impl_);
}

void RtmpEncoder::validateHardware(const RuntimeConfig& config) {
    if (!config.enableRtmp) return;
    if (!std::filesystem::exists(config.vaapiDevice)) {
        throw std::runtime_error("VAAPI render device does not exist: " + config.vaapiDevice);
    }
    if (!avcodec_find_encoder_by_name("h264_vaapi")) {
        throw std::runtime_error("FFmpeg h264_vaapi encoder is unavailable; software encode is forbidden");
    }
    AVBufferRef* device = nullptr;
    const int result = av_hwdevice_ctx_create(&device, AV_HWDEVICE_TYPE_VAAPI,
                                              config.vaapiDevice.c_str(), nullptr, 0);
    if (result < 0) {
        throw std::runtime_error("VAAPI encode device open failed: " + ffmpegError(result));
    }
    av_buffer_unref(&device);
}

}  // namespace easyaiot::amd
