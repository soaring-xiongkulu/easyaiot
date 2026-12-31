#include "VaapiDecoder.h"

extern "C" {
#include <libavcodec/avcodec.h>
#include <libavformat/avformat.h>
#include <libavutil/hwcontext.h>
#include <libavutil/pixdesc.h>
}

#include <algorithm>
#include <cmath>
#include <filesystem>
#include <stdexcept>
#include <utility>

namespace easyaiot::amd {
namespace {

std::string ffmpegError(int code) {
    char buffer[AV_ERROR_MAX_STRING_SIZE]{};
    av_strerror(code, buffer, sizeof(buffer));
    return buffer;
}

const AVCodec* findVaapiCodec(AVCodecID id) {
    const AVCodec* codec = avcodec_find_decoder(id);
    if (!codec) return nullptr;
    for (int index = 0;; ++index) {
        const AVCodecHWConfig* hardware = avcodec_get_hw_config(codec, index);
        if (!hardware) break;
        if (hardware->device_type == AV_HWDEVICE_TYPE_VAAPI &&
            hardware->pix_fmt == AV_PIX_FMT_VAAPI) {
            return codec;
        }
    }
    return nullptr;
}

}  // namespace

VaapiDecoder::VaapiDecoder(std::string source, std::string vaapiDevice, int extraSurfaces)
    : source_(std::move(source)), vaapiDevice_(std::move(vaapiDevice)), extraSurfaces_(extraSurfaces) {
    open();
}

VaapiDecoder::~VaapiDecoder() {
    av_frame_free(&receiveFrame_);
    av_packet_free(&packet_);
    avcodec_free_context(&codec_);
    avformat_close_input(&format_);
    av_buffer_unref(&hardwareDevice_);
}

AVPixelFormat VaapiDecoder::selectVaapiFormat(AVCodecContext*, const AVPixelFormat* formats) {
    for (const AVPixelFormat* candidate = formats; *candidate != AV_PIX_FMT_NONE; ++candidate) {
        if (*candidate == AV_PIX_FMT_VAAPI) return *candidate;
    }
    return AV_PIX_FMT_NONE;
}

void VaapiDecoder::open() {
    AVDictionary* options = nullptr;
    av_dict_set(&options, "rtsp_transport", "tcp", 0);
    av_dict_set(&options, "rtsp_flags", "prefer_tcp", 0);
    int result = avformat_open_input(&format_, source_.c_str(), nullptr, &options);
    av_dict_free(&options);
    if (result < 0) throw std::runtime_error("open RTSP failed: " + ffmpegError(result));
    if ((result = avformat_find_stream_info(format_, nullptr)) < 0) {
        throw std::runtime_error("read stream information failed: " + ffmpegError(result));
    }
    videoStream_ = av_find_best_stream(format_, AVMEDIA_TYPE_VIDEO, -1, -1, nullptr, 0);
    if (videoStream_ < 0) throw std::runtime_error("RTSP has no video stream");
    AVStream* stream = format_->streams[videoStream_];
    const AVCodecParameters* parameters = stream->codecpar;
    AVRational frameRate = stream->avg_frame_rate;
    if (frameRate.num <= 0 || frameRate.den <= 0) frameRate = stream->r_frame_rate;
    if (frameRate.num <= 0 || frameRate.den <= 0) {
        frameRate = av_guess_frame_rate(format_, stream, nullptr);
    }
    if (frameRate.num > 0 && frameRate.den > 0) {
        fpsNum_ = frameRate.num;
        fpsDen_ = frameRate.den;
    }
    declaredBitRate_ = parameters->bit_rate > 0 ? parameters->bit_rate : format_->bit_rate;
    streamTimeBase_ = av_q2d(stream->time_base);
    const AVCodec* decoder = findVaapiCodec(parameters->codec_id);
    if (!decoder) {
        throw std::runtime_error("VAAPI decoder is unavailable for source codec; software decode is forbidden");
    }

    result = av_hwdevice_ctx_create(&hardwareDevice_, AV_HWDEVICE_TYPE_VAAPI,
                                    vaapiDevice_.c_str(), nullptr, 0);
    if (result < 0) throw std::runtime_error("create FFmpeg VAAPI device failed: " + ffmpegError(result));
    codec_ = avcodec_alloc_context3(decoder);
    if (!codec_) throw std::runtime_error("allocate VAAPI context failed");
    if ((result = avcodec_parameters_to_context(codec_, parameters)) < 0) {
        throw std::runtime_error("copy codec parameters failed: " + ffmpegError(result));
    }
    codec_->pkt_timebase = format_->streams[videoStream_]->time_base;
    codec_->get_format = &VaapiDecoder::selectVaapiFormat;
    codec_->hw_device_ctx = av_buffer_ref(hardwareDevice_);
    codec_->extra_hw_frames = extraSurfaces_;
    codec_->thread_count = 1;
    codec_->flags |= AV_CODEC_FLAG_LOW_DELAY;
    if ((result = avcodec_open2(codec_, decoder, nullptr)) < 0) {
        throw std::runtime_error("open VAAPI decoder failed: " + ffmpegError(result));
    }
    packet_ = av_packet_alloc();
    receiveFrame_ = av_frame_alloc();
    if (!packet_ || !receiveFrame_) throw std::runtime_error("allocate FFmpeg packet/frame failed");
}

DecodedFrame VaapiDecoder::receive() {
    const int result = avcodec_receive_frame(codec_, receiveFrame_);
    if (result < 0) {
        if (result == AVERROR(EAGAIN)) return {};
        if (result == AVERROR_EOF) throw std::runtime_error("VAAPI stream ended");
        throw std::runtime_error("VAAPI receive failed: " + ffmpegError(result));
    }
    auto* frames = receiveFrame_->hw_frames_ctx
        ? reinterpret_cast<AVHWFramesContext*>(receiveFrame_->hw_frames_ctx->data)
        : nullptr;
    if (receiveFrame_->format != AV_PIX_FMT_VAAPI || !frames) {
        av_frame_unref(receiveFrame_);
        throw std::runtime_error("decoder returned a host frame; VAAPI hardware contract was violated");
    }
    if (frames->sw_format != AV_PIX_FMT_NV12) {
        const char* formatName = av_get_pix_fmt_name(frames->sw_format);
        const std::string format = formatName ? formatName : "unknown";
        av_frame_unref(receiveFrame_);
        throw std::runtime_error("VAAPI output must be NV12, got " + format);
    }

    AVFrame* software = av_frame_alloc();
    if (!software) {
        av_frame_unref(receiveFrame_);
        throw std::runtime_error("allocate host NV12 frame failed");
    }
    software->format = AV_PIX_FMT_NV12;
    software->width = receiveFrame_->width;
    software->height = receiveFrame_->height;
    int status = av_frame_get_buffer(software, 0);
    if (status >= 0) status = av_hwframe_transfer_data(software, receiveFrame_, 0);
    if (status < 0) {
        av_frame_free(&software);
        av_frame_unref(receiveFrame_);
        throw std::runtime_error("transfer VAAPI frame to host failed: " + ffmpegError(status));
    }
    DecodedFrame output;
    output.sequence = ++sequence_;
    output.owner = std::shared_ptr<void>(software, [](void* pointer) {
        auto* frame = static_cast<AVFrame*>(pointer);
        av_frame_free(&frame);
    });
    output.y = software->data[0];
    output.uv = software->data[1];
    output.yPitch = software->linesize[0];
    output.uvPitch = software->linesize[1];
    if (lastOutputWidth_ > 0 &&
        (software->width != lastOutputWidth_ || software->height != lastOutputHeight_)) {
        inputBitrateReady_ = false;
        estimateActive_ = false;
        inputPacketBytes_ = 0;
        inputBitrateKbps_ = 0;
    }
    lastOutputWidth_ = software->width;
    lastOutputHeight_ = software->height;
    output.width = software->width;
    output.height = software->height;
    output.fpsNum = fpsNum_;
    output.fpsDen = fpsDen_;
    if (declaredBitRate_ > 0) {
        output.bitrateKbps = static_cast<int>(std::max<std::int64_t>(
            1, (declaredBitRate_ + 500) / 1000));
        output.bitrateReady = true;
    } else {
        output.bitrateKbps = inputBitrateKbps_;
        output.bitrateReady = inputBitrateReady_;
    }
    av_frame_unref(receiveFrame_);
    return output;
}

DecodedFrame VaapiDecoder::next() {
    for (;;) {
        if (DecodedFrame output = receive(); output.valid()) return output;
        if (inputEnded_) {
            const int sent = avcodec_send_packet(codec_, nullptr);
            if (sent < 0 && sent != AVERROR_EOF) {
                throw std::runtime_error("flush VAAPI decoder failed: " + ffmpegError(sent));
            }
            continue;
        }
        int result = av_read_frame(format_, packet_);
        if (result == AVERROR_EOF) {
            inputEnded_ = true;
            continue;
        }
        if (result < 0) throw std::runtime_error("read RTSP packet failed: " + ffmpegError(result));
        if (packet_->stream_index != videoStream_) {
            av_packet_unref(packet_);
            continue;
        }
        const bool isKeyframe = (packet_->flags & AV_PKT_FLAG_KEY) != 0;
        const std::int64_t timestamp =
            packet_->dts != AV_NOPTS_VALUE ? packet_->dts : packet_->pts;
        if (!inputBitrateReady_) {
            if (!estimateActive_) {
                if (isKeyframe) {
                    estimateActive_ = true;
                    estimateStartTimestamp_ =
                        timestamp != AV_NOPTS_VALUE ? timestamp : 0;
                    estimateLastTimestamp_ = estimateStartTimestamp_;
                    inputPacketBytes_ =
                        packet_->size > 0 ? static_cast<std::uint64_t>(packet_->size) : 0;
                }
            } else if (timestamp != AV_NOPTS_VALUE && streamTimeBase_ > 0.0) {
                const double elapsed =
                    static_cast<double>(estimateLastTimestamp_ - estimateStartTimestamp_) *
                    streamTimeBase_;
                const double pendingElapsed =
                    static_cast<double>(timestamp - estimateStartTimestamp_) * streamTimeBase_;
                if (isKeyframe && elapsed >= 0.5) {
                    if (elapsed > 0.0 && inputPacketBytes_ > 0) {
                        inputBitrateKbps_ = static_cast<int>(std::lround(
                            static_cast<double>(inputPacketBytes_) * 8.0 / elapsed / 1000.0));
                        inputBitrateReady_ = inputBitrateKbps_ > 0;
                    }
                } else {
                    if (timestamp >= estimateStartTimestamp_) {
                        if (packet_->size > 0) {
                            inputPacketBytes_ += static_cast<std::uint64_t>(packet_->size);
                        }
                        estimateLastTimestamp_ = timestamp;
                    }
                    if (pendingElapsed >= 3.0) {
                        const double finalElapsed =
                            static_cast<double>(estimateLastTimestamp_ - estimateStartTimestamp_) *
                            streamTimeBase_;
                        if (finalElapsed > 0.0 && inputPacketBytes_ > 0) {
                            inputBitrateKbps_ = static_cast<int>(std::lround(
                                static_cast<double>(inputPacketBytes_) * 8.0 / finalElapsed / 1000.0));
                            inputBitrateReady_ = inputBitrateKbps_ > 0;
                        }
                    }
                }
            }
        }
        result = avcodec_send_packet(codec_, packet_);
        av_packet_unref(packet_);
        if (result < 0 && result != AVERROR(EAGAIN)) {
            throw std::runtime_error("send packet to VAAPI decoder failed: " + ffmpegError(result));
        }
    }
}

void VaapiDecoder::validateHardware(const std::string& vaapiDevice) {
    if (!std::filesystem::exists(vaapiDevice)) {
        throw std::runtime_error("VAAPI render device does not exist: " + vaapiDevice);
    }
    if (av_hwdevice_find_type_by_name("vaapi") == AV_HWDEVICE_TYPE_NONE) {
        throw std::runtime_error("FFmpeg VAAPI hardware context is unavailable; software fallback is forbidden");
    }
    AVBufferRef* device = nullptr;
    const int result = av_hwdevice_ctx_create(&device, AV_HWDEVICE_TYPE_VAAPI,
                                              vaapiDevice.c_str(), nullptr, 0);
    if (result < 0) {
        throw std::runtime_error("VAAPI device open failed: " + ffmpegError(result));
    }
    av_buffer_unref(&device);
}

}  // namespace easyaiot::amd
