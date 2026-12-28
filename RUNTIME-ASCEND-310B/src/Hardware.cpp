#include "Hardware.h"

#include <acl/acl_mdl.h>
extern "C" {
#include <libavcodec/avcodec.h>
}

#include <algorithm>
#include <chrono>
#include <cstring>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <thread>
#include <vector>

namespace easyaiot::ascend {
namespace {

void check(int result, const char* operation) {
    if (result == 0) return;
    std::ostringstream error;
    error << operation << " failed (0x" << std::hex << static_cast<uint32_t>(result) << ')';
    throw std::runtime_error(error.str());
}

bool cleanup(int result, const char* operation) noexcept {
    if (result == 0) return true;
    std::cerr << operation << " failed during cleanup (0x" << std::hex
              << static_cast<uint32_t>(result) << std::dec << ")\n";
    return false;
}

void avCheck(int result, const char* operation) {
    if (result >= 0) return;
    char message[AV_ERROR_MAX_STRING_SIZE]{};
    av_strerror(result, message, sizeof(message));
    throw std::runtime_error(std::string(operation) + ": " + message);
}

struct MediaFree {
    void operator()(void* pointer) const noexcept { cleanup(hi_mpi_dvpp_free(pointer), "hi_mpi_dvpp_free"); }
};
using MediaBuffer = std::unique_ptr<void, MediaFree>;

MediaBuffer mediaBuffer(unsigned size) {
    void* pointer{};
    // The first parameter is reserved. CANN uses the current device context.
    check(hi_mpi_dvpp_malloc(0, &pointer, size), "hi_mpi_dvpp_malloc");
    return MediaBuffer(pointer);
}

}  // namespace

Device::Device(int id) : id_(id) {
    try {
        check(aclInit(nullptr), "aclInit");
        initialized_ = true;
        uint32_t count{};
        check(aclrtGetDeviceCount(&count), "aclrtGetDeviceCount");
        if (id < 0 || static_cast<uint32_t>(id) >= count) throw std::runtime_error("Ascend device ID is unavailable");
        check(aclrtSetDevice(id_), "aclrtSetDevice");
        selected_ = true;
        check(aclrtCreateContext(&context_, id_), "aclrtCreateContext");
        check(aclrtSetCurrentContext(context_), "aclrtSetCurrentContext");
        check(aclrtGetRunMode(&mode_), "aclrtGetRunMode");
        const char* name = aclrtGetSocName();
        soc_ = name ? name : "";
        mediaProfile_ = mediaProfileForSoc(soc_);
        check(hi_mpi_sys_init(), "hi_mpi_sys_init");
        media_ = true;
    } catch (...) {
        close();
        throw;
    }
}

Device::~Device() { close(); }

void Device::close() noexcept {
    if (media_) cleanup(hi_mpi_sys_exit(), "hi_mpi_sys_exit");
    if (context_) cleanup(aclrtDestroyContext(context_), "aclrtDestroyContext");
    if (selected_) cleanup(aclrtResetDevice(id_), "aclrtResetDevice");
    if (initialized_) cleanup(aclFinalize(), "aclFinalize");
}

bool probeVdec(const Device& device, std::string& error) {
    (void)device;
    try {
        hi_pic_buf_attr image{};
        image.width = 128;
        image.height = 128;
        image.align = 16;
        image.bit_width = HI_DATA_BIT_WIDTH_8;
        image.pixel_format = HI_PIXEL_FORMAT_YUV_SEMIPLANAR_420;
        image.compress_mode = HI_COMPRESS_MODE_NONE;
        const unsigned frameSize = hi_vdec_get_pic_buf_size(HI_PT_H264, &image);
        hi_vdec_chn_attr attrs{};
        attrs.type = HI_PT_H264;
        attrs.mode = HI_VDEC_SEND_MODE_FRAME;
        attrs.pic_width = image.width;
        attrs.pic_height = image.height;
        attrs.stream_buf_size = image.width * image.height * 3 / 2;
        attrs.frame_buf_size = frameSize ? frameSize : image.width * image.height * 3 / 2;
        attrs.frame_buf_cnt = 8;
        attrs.video_attr.ref_frame_num = 4;
        attrs.video_attr.temporal_mvp_en = HI_TRUE;
        attrs.video_attr.tmv_buf_size = hi_vdec_get_tmv_buf_size(HI_PT_H264, image.width, image.height);
        const auto result = hi_mpi_vdec_create_chn(0, &attrs);
        if (result == 0) {
            cleanup(hi_mpi_vdec_destroy_chn(0), "hi_mpi_vdec_destroy_chn");
            return true;
        }
        if (static_cast<uint32_t>(result) == static_cast<uint32_t>(HI_ERR_VDEC_EXIST)) return true;
        std::ostringstream message;
        message << "hi_mpi_vdec_create_chn failed (0x" << std::hex << static_cast<uint32_t>(result) << ')';
        error = message.str();
    } catch (const std::exception& exception) {
        error = exception.what();
    }
    return false;
}

namespace {

// DVPP VDEC backend. Used on Ascend 310B devices whose kernel supports the
// protected-memory SMMU path required by the hardware decoder.
struct VdecDecoder {
    struct Slot {
        MediaBuffer stream;
        MediaBuffer output;
        bool busy{};
    };

    VdecDecoder(const Config& config, const AVCodecParameters& source, const Device& device)
        : channel(config.vdecChannel), mode(device.mode()), timeout(config.timeoutMs),
          packetLimit(static_cast<unsigned>(config.packetLimitMiB) * 1024 * 1024),
          width(source.width), height(source.height) {
        const auto profile = device.mediaProfile();
        if (channel >= profile.decoderChannels) {
            throw std::runtime_error("ascend.vdec_channel must be between 0 and " +
                                     std::to_string(profile.decoderChannels - 1) + " on " + device.soc());
        }
        if (source.width < 128 || source.height < 128 || width > 4096 || height > 4096 ||
            width % 2 || height % 2) {
            throw std::runtime_error("DVPP requires known, even stream dimensions from 128 to 4096");
        }
        if (source.bits_per_raw_sample > 8 ||
            (source.format != AV_PIX_FMT_NONE && source.format != AV_PIX_FMT_YUV420P &&
             source.format != AV_PIX_FMT_YUVJ420P && source.format != AV_PIX_FMT_NV12)) {
            throw std::runtime_error("DVPP pipeline requires an 8-bit 4:2:0 video stream");
        }
        const auto codec = source.codec_id == AV_CODEC_ID_H264 ? HI_PT_H264 : HI_PT_H265;
        hi_pic_buf_attr image{};
        image.width = width;
        image.height = height;
        image.align = 16;
        image.bit_width = HI_DATA_BIT_WIDTH_8;
        image.pixel_format = HI_PIXEL_FORMAT_YUV_SEMIPLANAR_420;
        image.compress_mode = HI_COMPRESS_MODE_NONE;
        const unsigned frameSize = hi_vdec_get_pic_buf_size(codec, &image);
        if (!frameSize) throw std::runtime_error("hi_vdec_get_pic_buf_size failed");
        frameLayout = nv12Layout(width, height, profile);
        outputSize = std::max(frameSize, frameLayout.bytes);

        slots.reserve(config.decodeBuffers);
        for (int i = 0; i < config.decodeBuffers; ++i) {
            slots.push_back({mediaBuffer(packetLimit), mediaBuffer(outputSize)});
        }
        hi_vdec_chn_attr attrs{};
        attrs.type = codec;
        attrs.mode = HI_VDEC_SEND_MODE_FRAME;
        attrs.pic_width = width;
        attrs.pic_height = height;
        attrs.stream_buf_size = std::max(packetLimit, width * height * 3 / 2);
        attrs.frame_buf_size = frameSize;
        attrs.frame_buf_cnt = config.decodeBuffers;
        attrs.video_attr.ref_frame_num = std::min(config.decodeBuffers - 3, 16);
        attrs.video_attr.temporal_mvp_en = HI_TRUE;
        attrs.video_attr.tmv_buf_size = hi_vdec_get_tmv_buf_size(codec, width, height);
        if (channel < 0) {
            for (channel = 0; channel < profile.decoderChannels; ++channel) {
                const auto result = hi_mpi_vdec_create_chn(channel, &attrs);
                if (static_cast<uint32_t>(result) == static_cast<uint32_t>(HI_ERR_VDEC_EXIST)) continue;
                check(result, "hi_mpi_vdec_create_chn");
                break;
            }
            if (channel == profile.decoderChannels) throw std::runtime_error("No free Ascend VDEC channel");
        } else {
            check(hi_mpi_vdec_create_chn(channel, &attrs), "hi_mpi_vdec_create_chn");
        }
        try {
            hi_vdec_chn_param params{};
            check(hi_mpi_vdec_get_chn_param(channel, &params), "hi_mpi_vdec_get_chn_param");
            params.display_frame_num = 2;
            params.video_param.dec_mode = HI_VIDEO_DEC_MODE_IPB;
            // The decoder uses tiled HFBC reference frames. The output buffer
            // passed to hi_mpi_vdec_send_stream still receives linear NV12.
            params.video_param.compress_mode = HI_COMPRESS_MODE_HFBC;
            params.video_param.video_format = HI_VIDEO_FORMAT_TILE_64x16;
            params.video_param.out_order = HI_VIDEO_OUT_ORDER_DISPLAY;
            check(hi_mpi_vdec_set_chn_param(channel, &params), "hi_mpi_vdec_set_chn_param");
            check(hi_mpi_vdec_start_recv_stream(channel), "hi_mpi_vdec_start_recv_stream");
        } catch (...) {
            cleanup(hi_mpi_vdec_destroy_chn(channel), "hi_mpi_vdec_destroy_chn");
            throw;
        }
    }

    ~VdecDecoder() {
        cleanup(hi_mpi_vdec_stop_recv_stream(channel), "hi_mpi_vdec_stop_recv_stream");
        if (!cleanup(hi_mpi_vdec_destroy_chn(channel), "hi_mpi_vdec_destroy_chn")) {
            // The process is exiting. Never free buffers still owned by an active channel.
            for (auto& slot : slots) {
                slot.stream.release();
                slot.output.release();
            }
        }
    }

    bool receive(const Decoder::FrameHandler& handle, int waitMs) {
        hi_video_frame_info frame{};
        hi_vdec_stream stream{};
        hi_vdec_supplement_info supplement{};
        const auto result = hi_mpi_vdec_get_frame(channel, &frame, &supplement, &stream, waitMs);
        if (static_cast<uint32_t>(result) == static_cast<uint32_t>(HI_ERR_VDEC_BUF_EMPTY)) return false;
        check(result, "hi_mpi_vdec_get_frame");

        auto slot = std::find_if(slots.begin(), slots.end(), [&](const Slot& item) {
            return item.busy && item.stream.get() == stream.addr;
        });
        hi_vpc_pic_info pic{};
        const auto& decoded = frame.v_frame;
        const bool ok = decoded.frame_flag == 0 && decoded.virt_addr[0] != 0;
        try {
            if (slot == slots.end()) {
                if (stream.end_of_stream != HI_TRUE) throw std::runtime_error("VDEC returned an unknown buffer");
            } else if (ok) {
                if (decoded.width != width || decoded.height != height ||
                    decoded.pixel_format != HI_PIXEL_FORMAT_YUV_SEMIPLANAR_420 ||
                    reinterpret_cast<void*>(decoded.virt_addr[0]) != slot->output.get() ||
                    decoded.width_stride[0] != frameLayout.widthStride ||
                    decoded.height_stride[0] != frameLayout.heightStride) {
                    throw std::runtime_error("VDEC output layout does not match the configured NV12 frame");
                }
                pic.picture_address = slot->output.get();
                pic.picture_buffer_size = frameLayout.bytes;
                pic.picture_width = width;
                pic.picture_height = height;
                pic.picture_width_stride = frameLayout.widthStride;
                pic.picture_height_stride = frameLayout.heightStride;
                pic.picture_format = HI_PIXEL_FORMAT_YUV_SEMIPLANAR_420;
                handle(&pic);
            } else {
                handle(nullptr);
            }
        } catch (...) {
            cleanup(hi_mpi_vdec_release_frame(channel, &frame), "hi_mpi_vdec_release_frame");
            throw;
        }
        check(hi_mpi_vdec_release_frame(channel, &frame), "hi_mpi_vdec_release_frame");
        if (slot != slots.end()) {
            slot->busy = false;
            --pending;
        }
        return true;
    }

    void send(hi_vdec_stream& stream, hi_vdec_pic_info* picture, const Decoder::FrameHandler& handle,
              const std::function<bool()>& stop, const std::chrono::steady_clock::time_point deadline) {
        while (!stop()) {
            const auto result = hi_mpi_vdec_send_stream(channel, &stream, picture, 0);
            if (result == 0) return;
            if (static_cast<uint32_t>(result) != static_cast<uint32_t>(HI_ERR_VDEC_BUF_FULL)) {
                check(result, "hi_mpi_vdec_send_stream");
            }
            if (std::chrono::steady_clock::now() >= deadline) throw std::runtime_error("VDEC send timed out");
            if (!receive(handle, 10)) std::this_thread::sleep_for(std::chrono::milliseconds(1));
        }
    }

    void submit(const AVPacket& packet, const Decoder::FrameHandler& handle, const std::function<bool()>& stop) {
        if (packet.size <= 0 || static_cast<unsigned>(packet.size) > packetLimit) {
            throw std::runtime_error("Annex B access unit exceeds ascend.packet_limit_mib");
        }
        const auto deadline = std::chrono::steady_clock::now() + timeout;
        auto slot = slots.begin();
        while (!stop()) {
            slot = std::find_if(slots.begin(), slots.end(), [](const auto& item) { return !item.busy; });
            if (slot != slots.end()) break;
            if (std::chrono::steady_clock::now() >= deadline) throw std::runtime_error("VDEC buffer pool stalled");
            receive(handle, 10);
        }
        if (stop()) return;
        if (mode == ACL_DEVICE) {
            std::memcpy(slot->stream.get(), packet.data, packet.size);
        } else {
            check(aclrtMemcpy(slot->stream.get(), packetLimit, packet.data, packet.size,
                              ACL_MEMCPY_HOST_TO_DEVICE), "aclrtMemcpy(VDEC input)");
        }

        hi_vdec_stream stream{};
        stream.addr = static_cast<hi_u8*>(slot->stream.get());
        stream.len = packet.size;
        stream.pts = ++sequence;
        stream.end_of_frame = HI_TRUE;
        stream.need_display = HI_TRUE;
        hi_vdec_pic_info output{};
        output.width = width;
        output.height = height;
        output.width_stride = frameLayout.widthStride;
        output.height_stride = frameLayout.heightStride;
        output.pixel_format = HI_PIXEL_FORMAT_YUV_SEMIPLANAR_420;
        output.vir_addr = reinterpret_cast<uintptr_t>(slot->output.get());
        output.buffer_size = outputSize;
        send(stream, &output, handle, stop, deadline);
        if (stop()) return;
        slot->busy = true;
        ++pending;
        while (!stop() && receive(handle, 0)) {}
    }

    void finish(const Decoder::FrameHandler& handle, const std::function<bool()>& stop) {
        if (!sequence) return;
        hi_vdec_stream eos{};
        eos.end_of_stream = HI_TRUE;
        const auto deadline = std::chrono::steady_clock::now() + timeout;
        hi_vdec_pic_info unused{};
        send(eos, &unused, handle, stop, deadline);
        while (pending && !stop()) {
            if (std::chrono::steady_clock::now() >= deadline) throw std::runtime_error("VDEC EOS drain timed out");
            receive(handle, 10);
        }
    }

    hi_vdec_chn channel;
    aclrtRunMode mode;
    std::chrono::milliseconds timeout;
    unsigned packetLimit;
    unsigned width, height, outputSize{};
    Nv12Layout frameLayout{};
    uint64_t sequence{};
    std::size_t pending{};
    std::vector<Slot> slots;
};

// FFmpeg software decode backend. Used when the platform's DVPP VDEC is
// unavailable (for example on Orange Pi AIpro 20T images whose kernel rejects
// the protected-memory SMMU mapping) or when ascend.decoder=ffmpeg is set.
// Decoded YUV420P/NV12 frames are converted to NV12 and still go through the
// DVPP VPC and AscendCL inference pipeline.
struct SoftDecoder {
    SoftDecoder(const Config& config, const AVCodecParameters& source, const Device& device)
        : mode(device.mode()), packetLimit(static_cast<unsigned>(config.packetLimitMiB) * 1024 * 1024),
          width(source.width), height(source.height) {
        const auto profile = device.mediaProfile();
        if (source.width < 128 || source.height < 128 || width > 4096 || height > 4096 ||
            width % 2 || height % 2) {
            throw std::runtime_error("Software decode requires known, even stream dimensions from 128 to 4096");
        }
        if (source.bits_per_raw_sample > 8 ||
            (source.format != AV_PIX_FMT_NONE && source.format != AV_PIX_FMT_YUV420P &&
             source.format != AV_PIX_FMT_YUVJ420P && source.format != AV_PIX_FMT_NV12)) {
            throw std::runtime_error("Software decode requires an 8-bit 4:2:0 video stream");
        }
        if (source.codec_id != AV_CODEC_ID_H264 && source.codec_id != AV_CODEC_ID_HEVC) {
            throw std::runtime_error("Software decode requires an H.264 or H.265 source");
        }
        layout = nv12Layout(width, height, profile);
        const AVCodec* decoder = avcodec_find_decoder(source.codec_id);
        if (!decoder) throw std::runtime_error("FFmpeg decoder is unavailable for this stream");
        context = avcodec_alloc_context3(decoder);
        if (!context) throw std::runtime_error("avcodec_alloc_context3 failed");
        try {
            avCheck(avcodec_parameters_to_context(context, &source), "avcodec_parameters_to_context");
            avCheck(avcodec_open2(context, decoder, nullptr), "avcodec_open2");
            packet = av_packet_alloc();
            frame = av_frame_alloc();
            if (!packet || !frame) throw std::runtime_error("Cannot allocate FFmpeg decode buffers");
            // hi_mpi_dvpp_malloc returns device memory in ACL_HOST mode, so CPU
            // conversion must stage through host memory before copying it back.
            if (mode == ACL_HOST) staging.resize(layout.bytes);
            for (int i = 0; i < 2; ++i) buffers.push_back(mediaBuffer(layout.bytes));
        } catch (...) {
            if (frame) av_frame_free(&frame);
            if (packet) av_packet_free(&packet);
            avcodec_free_context(&context);
            throw;
        }
    }

    ~SoftDecoder() {
        av_frame_free(&frame);
        av_packet_free(&packet);
        avcodec_free_context(&context);
    }

    void submit(const AVPacket& input, const Decoder::FrameHandler& handle, const std::function<bool()>& stop) {
        if (input.size <= 0) return;
        if (static_cast<unsigned>(input.size) > packetLimit) {
            throw std::runtime_error("Annex B access unit exceeds ascend.packet_limit_mib");
        }
        av_packet_unref(packet);
        avCheck(av_new_packet(packet, input.size), "av_new_packet");
        std::memcpy(packet->data, input.data, static_cast<std::size_t>(input.size));
        for (;;) {
            const int result = avcodec_send_packet(context, packet);
            if (result == 0) break;
            if (result != AVERROR(EAGAIN)) avCheck(result, "avcodec_send_packet");
            if (!drain(handle, stop)) {
                av_packet_unref(packet);
                return;
            }
        }
        av_packet_unref(packet);
        drain(handle, stop);
    }

    void finish(const Decoder::FrameHandler& handle, const std::function<bool()>& stop) {
        const int result = avcodec_send_packet(context, nullptr);
        if (result < 0 && result != AVERROR_EOF) avCheck(result, "avcodec_send_packet(EOS)");
        drain(handle, stop);
    }

private:
    static void convert(const AVFrame& source, const Nv12Layout& layout, unsigned width, unsigned height,
                        uint8_t* target) {
        for (unsigned row = 0; row < height; ++row) {
            std::memcpy(target + static_cast<std::size_t>(row) * layout.widthStride,
                        source.data[0] + static_cast<std::size_t>(row) * source.linesize[0], width);
        }
        auto* uv = target + static_cast<std::size_t>(layout.widthStride) * layout.heightStride;
        if (source.format == AV_PIX_FMT_NV12) {
            for (unsigned row = 0; row < height / 2; ++row) {
                std::memcpy(uv + static_cast<std::size_t>(row) * layout.widthStride,
                            source.data[1] + static_cast<std::size_t>(row) * source.linesize[1], width);
            }
            return;
        }
        for (unsigned row = 0; row < height / 2; ++row) {
            const uint8_t* u = source.data[1] + static_cast<std::size_t>(row) * source.linesize[1];
            const uint8_t* v = source.data[2] + static_cast<std::size_t>(row) * source.linesize[2];
            uint8_t* dst = uv + static_cast<std::size_t>(row) * layout.widthStride;
            for (unsigned col = 0; col < width / 2; ++col) {
                dst[col * 2] = u[col];
                dst[col * 2 + 1] = v[col];
            }
        }
    }

    bool drain(const Decoder::FrameHandler& handle, const std::function<bool()>& stop) {
        for (;;) {
            const int result = avcodec_receive_frame(context, frame);
            if (result == AVERROR(EAGAIN) || result == AVERROR_EOF) return true;
            avCheck(result, "avcodec_receive_frame");
            try {
                if (stop()) {
                    av_frame_unref(frame);
                    return false;
                }
                if (static_cast<unsigned>(frame->width) != width ||
                    static_cast<unsigned>(frame->height) != height) {
                    throw std::runtime_error("Software decoded frame dimensions do not match the stream");
                }
                if (frame->format != AV_PIX_FMT_YUV420P && frame->format != AV_PIX_FMT_YUVJ420P &&
                    frame->format != AV_PIX_FMT_NV12) {
                    throw std::runtime_error("Software decode requires an 8-bit 4:2:0 decoded frame");
                }
                auto& buffer = buffers[next++ % buffers.size()];
                if (mode == ACL_HOST) {
                    convert(*frame, layout, width, height, staging.data());
                    check(aclrtMemcpy(buffer.get(), layout.bytes, staging.data(), layout.bytes,
                                      ACL_MEMCPY_HOST_TO_DEVICE), "aclrtMemcpy(soft frame)");
                } else {
                    convert(*frame, layout, width, height, static_cast<uint8_t*>(buffer.get()));
                }
                hi_vpc_pic_info pic{};
                pic.picture_address = buffer.get();
                pic.picture_buffer_size = layout.bytes;
                pic.picture_width = width;
                pic.picture_height = height;
                pic.picture_width_stride = layout.widthStride;
                pic.picture_height_stride = layout.heightStride;
                pic.picture_format = HI_PIXEL_FORMAT_YUV_SEMIPLANAR_420;
                handle(&pic);
            } catch (...) {
                av_frame_unref(frame);
                throw;
            }
            av_frame_unref(frame);
        }
    }

    aclrtRunMode mode;
    unsigned packetLimit{};
    AVCodecContext* context{};
    AVPacket* packet{};
    AVFrame* frame{};
    unsigned width{}, height{};
    Nv12Layout layout{};
    std::vector<MediaBuffer> buffers;
    std::vector<uint8_t> staging;
    std::size_t next{};
};

}  // namespace

struct Decoder::Impl {
    std::unique_ptr<VdecDecoder> vdec;
    std::unique_ptr<SoftDecoder> soft;
};

Decoder::Decoder(const Config& config, const AVCodecParameters& source, const Device& device)
    : impl_(std::make_unique<Impl>()) {
    if (config.decoder != "ffmpeg") {
        try {
            impl_->vdec = std::make_unique<VdecDecoder>(config, source, device);
            return;
        } catch (const std::exception& error) {
            if (config.decoder == "dvpp") throw;
            std::cerr << "DVPP VDEC unavailable (" << error.what()
                      << "), falling back to FFmpeg software decode\n";
        }
    }
    impl_->soft = std::make_unique<SoftDecoder>(config, source, device);
}

Decoder::~Decoder() = default;

void Decoder::submit(const AVPacket& packet, const FrameHandler& handle, const std::function<bool()>& stop) {
    if (impl_->vdec) {
        impl_->vdec->submit(packet, handle, stop);
    } else {
        impl_->soft->submit(packet, handle, stop);
    }
}

void Decoder::finish(const FrameHandler& handle, const std::function<bool()>& stop) {
    if (impl_->vdec) {
        impl_->vdec->finish(handle, stop);
    } else {
        impl_->soft->finish(handle, stop);
    }
}

const char* Decoder::endpoint() const {
    return impl_->vdec ? "cann-dvpp-vdec" : "ffmpeg-soft";
}

Vpc::Vpc() {
    hi_vpc_chn_attr attrs{};
    check(hi_mpi_vpc_sys_create_chn(&channel_, &attrs), "hi_mpi_vpc_sys_create_chn");
}

Vpc::~Vpc() {
    cleanup(hi_mpi_vpc_destroy_chn(channel_), "hi_mpi_vpc_destroy_chn");
}

void Vpc::prepare(const hi_vpc_pic_info& source, const hi_vpc_pic_info& target,
                  const Letterbox& fit, unsigned luma) const {
    hi_vpc_crop_resize_border_region request{};
    request.dest_pic_info = target;
    request.crop_region.crop_width = source.picture_width;
    request.crop_region.crop_height = source.picture_height;
    request.resize_info.resize_width = fit.width;
    request.resize_info.resize_height = fit.height;
    request.dest_left_offset = fit.left;
    request.dest_top_offset = fit.top;
    request.border_type = HI_BORDER_CONSTANT;
    request.scalar_value.val[0] = luma;
    request.scalar_value.val[1] = 128;
    request.scalar_value.val[2] = 128;
    hi_u32 task{};
    check(hi_mpi_vpc_crop_resize_make_border(channel_, &source, &request, 1, &task, -1),
          "hi_mpi_vpc_crop_resize_make_border");
    check(hi_mpi_vpc_get_process_result(channel_, task, -1), "hi_mpi_vpc_get_process_result");
}

struct Model::Impl {
    Impl(const ModelConfig& config, const Device& device)
        : config(config), mode(device.mode()), profile(device.mediaProfile()) {}

    ~Impl() {
        if (stream && inFlight) cleanup(aclrtSynchronizeStream(stream), "aclrtSynchronizeStream");
        if (loaded) cleanup(aclmdlUnload(modelId), "aclmdlUnload");
        if (inputBuffer) cleanup(aclDestroyDataBuffer(inputBuffer), "aclDestroyDataBuffer(input)");
        if (outputBuffer) cleanup(aclDestroyDataBuffer(outputBuffer), "aclDestroyDataBuffer(output)");
        if (input) cleanup(aclmdlDestroyDataset(input), "aclmdlDestroyDataset(input)");
        if (output) cleanup(aclmdlDestroyDataset(output), "aclmdlDestroyDataset(output)");
        if (desc) cleanup(aclmdlDestroyDesc(desc), "aclmdlDestroyDesc");
        if (outputMemory) cleanup(aclrtFree(outputMemory), "aclrtFree(model output)");
        if (hostOutput) cleanup(aclrtFreeHost(hostOutput), "aclrtFreeHost(model output)");
        if (stream) cleanup(aclrtDestroyStream(stream), "aclrtDestroyStream");
    }

    void load() {
        check(aclmdlLoadFromFile(config.path.c_str(), &modelId), "aclmdlLoadFromFile");
        loaded = true;
        desc = aclmdlCreateDesc();
        if (!desc) throw std::runtime_error("aclmdlCreateDesc failed");
        check(aclmdlGetDesc(desc, modelId), "aclmdlGetDesc");
        if (aclmdlGetNumInputs(desc) != 1 || aclmdlGetNumOutputs(desc) != 1) {
            throw std::runtime_error("Expected one NV12 AIPP input and one YOLO detection output");
        }

        aclmdlInputAippType type{};
        size_t dynamicIndex{};
        check(aclmdlGetAippType(modelId, 0, &type, &dynamicIndex), "aclmdlGetAippType");
        if (type != ACL_DATA_WITH_STATIC_AIPP) throw std::runtime_error("Model requires static AIPP");
        auto aipp = std::make_unique<aclAippInfo>();
        check(aclmdlGetFirstAippInfo(modelId, 0, aipp.get()), "aclmdlGetFirstAippInfo");
        if (aipp->inputFormat != ACL_YUV420SP_U8 || aipp->rbuvSwapSwitch || !aipp->cscSwitch ||
            aipp->cropSwitch || aipp->paddingSwitch || aipp->resizeSwitch || aipp->singleLineMode ||
            aipp->srcImageSizeW < 16 || aipp->srcImageSizeH < 16 ||
            aipp->srcImageSizeW > 4096 || aipp->srcImageSizeH > 4096 ||
            aipp->srcImageSizeW % 2 || aipp->srcImageSizeH % 2 ||
            (aipp->inputBias0 != 0 && aipp->inputBias0 != 16)) {
            throw std::runtime_error("Expected even NV12 AIPP dimensions, CSC, and no AIPP geometry transforms");
        }
        // For YUV gray, U=V=128. Use the AIPP range to obtain RGB approximately (114,114,114).
        borderY = aipp->inputBias0 == 16 ? 114U * 219U / 255U + 16U : 114U;
        target.picture_width = static_cast<unsigned>(aipp->srcImageSizeW);
        target.picture_height = static_cast<unsigned>(aipp->srcImageSizeH);
        const auto inputLayout = nv12Layout(target.picture_width, target.picture_height, profile);
        if (inputLayout.widthStride != target.picture_width) {
            throw std::runtime_error("The 310P AIPP input width must be a multiple of 16 for direct DVPP writes");
        }
        target.picture_width_stride = inputLayout.widthStride;
        target.picture_height_stride = inputLayout.heightStride;
        target.picture_format = HI_PIXEL_FORMAT_YUV_SEMIPLANAR_420;
        target.picture_buffer_size = inputLayout.bytes;
        const auto inputSize = aclmdlGetInputSizeByIndex(desc, 0);
        if (inputSize != target.picture_buffer_size) {
            throw std::runtime_error("AIPP input must be one tightly packed NV12 frame");
        }

        aclmdlIODims dims{};
        check(aclmdlGetOutputDims(desc, 0, &dims), "aclmdlGetOutputDims");
        if (dims.dimCount != 3 || aclmdlGetOutputDataType(desc, 0) != ACL_FLOAT) {
            throw std::runtime_error("Model output must be a static, three-dimensional FP32 tensor");
        }
        const auto format = aclmdlGetOutputFormat(desc, 0);
        if (format != ACL_FORMAT_ND && format != ACL_FORMAT_NCHW && format != ACL_FORMAT_NHWC) {
            throw std::runtime_error("Expected a dense output tensor");
        }
        layout = YoloOutput::parse({dims.dims[0], dims.dims[1], dims.dims[2]}, config.classes.size());
        outputSize = aclmdlGetOutputSizeByIndex(desc, 0);
        if (outputSize != layout.candidates * (layout.classes + 4) * sizeof(float)) {
            throw std::runtime_error("Output shape and tensor buffer size do not match");
        }

        check(aclrtCreateStream(&stream), "aclrtCreateStream");
        inputMemory = mediaBuffer(target.picture_buffer_size);
        target.picture_address = inputMemory.get();
        check(aclrtMalloc(&outputMemory, outputSize, ACL_MEM_MALLOC_HUGE_FIRST), "aclrtMalloc(model output)");
        if (mode == ACL_HOST) {
            check(aclrtMallocHost(&hostOutput, outputSize), "aclrtMallocHost(model output)");
        }
        input = aclmdlCreateDataset();
        output = aclmdlCreateDataset();
        if (!input || !output) throw std::runtime_error("aclmdlCreateDataset failed");
        inputBuffer = aclCreateDataBuffer(inputMemory.get(), inputSize);
        outputBuffer = aclCreateDataBuffer(outputMemory, outputSize);
        if (!inputBuffer || !outputBuffer) throw std::runtime_error("aclCreateDataBuffer failed");
        check(aclmdlAddDatasetBuffer(input, inputBuffer), "aclmdlAddDatasetBuffer(input)");
        check(aclmdlAddDatasetBuffer(output, outputBuffer), "aclmdlAddDatasetBuffer(output)");
    }

    const ModelConfig& config;
    aclrtRunMode mode;
    MediaProfile profile;
    uint32_t modelId{};
    bool loaded{}, inFlight{};
    aclrtStream stream{};
    aclmdlDesc* desc{};
    aclmdlDataset* input{};
    aclmdlDataset* output{};
    aclDataBuffer* inputBuffer{};
    aclDataBuffer* outputBuffer{};
    MediaBuffer inputMemory;
    void* outputMemory{};
    void* hostOutput{};
    size_t outputSize{};
    hi_vpc_pic_info target{};
    unsigned borderY{};
    YoloOutput layout{};
    Letterbox fit{};
};

Model::Model(const ModelConfig& config, const Device& device)
    : impl_(std::make_unique<Impl>(config, device)) {
    try {
        impl_->load();
    } catch (const std::exception& error) {
        throw std::runtime_error(config.path + ": " + error.what());
    }
}
Model::~Model() = default;

void Model::submit(const Vpc& vpc, const hi_vpc_pic_info& frame) {
    auto& model = *impl_;
    model.fit = letterbox(frame.picture_width, frame.picture_height,
                          model.target.picture_width, model.target.picture_height, model.profile.widthAlignment);
    vpc.prepare(frame, model.target, model.fit, model.borderY);
    check(aclmdlExecuteAsync(model.modelId, model.input, model.output, model.stream), "aclmdlExecuteAsync");
    model.inFlight = true;
    if (model.mode == ACL_HOST) {
        check(aclrtMemcpyAsync(model.hostOutput, model.outputSize, model.outputMemory, model.outputSize,
                               ACL_MEMCPY_DEVICE_TO_HOST, model.stream), "aclrtMemcpyAsync(model output)");
    }
}

std::vector<Detection> Model::collect(float confidence, float nmsThreshold) {
    auto& model = *impl_;
    check(aclrtSynchronizeStream(model.stream), "aclrtSynchronizeStream");
    model.inFlight = false;
    const auto* data = static_cast<const float*>(model.hostOutput ? model.hostOutput : model.outputMemory);
    return decodeYolo(data, model.layout, model.fit, confidence, nmsThreshold);
}

const ModelConfig& Model::config() const { return impl_->config; }

}  // namespace easyaiot::ascend
