#include "runtime.h"
#include <opencv2/imgproc.hpp>
#include <hb_media_codec.h>
#include <hb_media_error.h>
extern "C" {
#include <libavformat/avformat.h>
#include <libavcodec/bsf.h>
}
#include <chrono>
#include <cstring>

namespace {
using Clock = std::chrono::steady_clock;
struct Source {
    AVFormatContext* format = avformat_alloc_context();
    AVBSFContext* filter = nullptr;
    AVPacket* packet = av_packet_alloc();
    Clock::time_point deadline;
    ~Source() {
        av_packet_free(&packet);
        av_bsf_free(&filter);
        avformat_close_input(&format);
    }

    int open(const std::string& url) {
        if (!format || !packet) throw std::bad_alloc();
        deadline = Clock::now() + std::chrono::seconds(10);
        format->interrupt_callback = {[](void* opaque) -> int {
            return !running || Clock::now() >= static_cast<Source*>(opaque)->deadline;
        }, this};
        AVDictionary* options = nullptr;
        av_dict_set(&options, "rtsp_transport", "tcp", 0);
        av_dict_set(&options, "allowed_media_types", "video", 0);
        av_dict_set(&options, "analyzeduration", "1000000", 0);
        int rc = avformat_open_input(&format, url.c_str(), nullptr, &options);
        av_dict_free(&options);
        check(rc, "open video");
        check(avformat_find_stream_info(format, nullptr), "probe video");
        int index = av_find_best_stream(format, AVMEDIA_TYPE_VIDEO, -1, -1, nullptr, 0);
        if (index < 0) throw std::runtime_error("no video stream");
        auto* stream = format->streams[index];
        auto* codec = stream->codecpar;
        if (codec->codec_id != AV_CODEC_ID_H264 && codec->codec_id != AV_CODEC_ID_HEVC)
            throw std::runtime_error("expected H.264 or HEVC");
        if (codec->width <= 0 || codec->height <= 0 || codec->width > 4096 || codec->height > 4096)
            throw std::runtime_error("invalid video dimensions");
        const char* name = codec->codec_id == AV_CODEC_ID_H264 ? "h264_mp4toannexb" : "hevc_mp4toannexb";
        check(av_bsf_alloc(av_bsf_get_by_name(name), &filter), "allocate Annex B filter");
        check(avcodec_parameters_copy(filter->par_in, codec), "copy parameters");
        filter->time_base_in = stream->time_base;
        check(av_bsf_init(filter), "initialize Annex B filter");
        return index;
    }
};

struct Decoder {
    media_codec_context_t context{};
    bool initialized = false, started = false;

    ~Decoder() {
        if (started) hb_mm_mc_stop(&context);
        if (initialized) hb_mm_mc_release(&context);
    }

    void start(const AVCodecParameters& codec) {
        context.encoder = false;
        auto& p = context.video_dec_params;
        p.feed_mode = MC_FEEDING_MODE_FRAME_SIZE;
        p.pix_fmt = MC_PIXEL_FORMAT_NV12;
        p.bitstream_buf_size = std::max(1024 * 1024, (codec.width * codec.height * 3/2 + 1023) & ~1023);
        p.bitstream_buf_count = 4;
        p.frame_buf_count = 6;
        if (codec.codec_id == AV_CODEC_ID_H264) {
            context.codec_id = MEDIA_CODEC_ID_H264;
            p.h264_dec_config.bandwidth_Opt = true;
            p.h264_dec_config.reorder_enable = true;
        } else {
            context.codec_id = MEDIA_CODEC_ID_H265;
            p.h265_dec_config.bandwidth_Opt = true;
            p.h265_dec_config.reorder_enable = true;
        }
        check(hb_mm_mc_initialize(&context), "VPU initialize");
        initialized = true;
        check(hb_mm_mc_configure(&context), "VPU configure");
        mc_av_codec_startup_params_t startup{};
        check(hb_mm_mc_start(&context, &startup), "VPU start");
        started = true;
    }

    void push(const uint8_t* data, int size, bool end = false) {
        media_codec_buffer_t input{};
        input.type = MC_VIDEO_STREAM_BUFFER;
        check(hb_mm_mc_dequeue_input_buffer(&context, &input, 1000), "VPU input");
        auto& s = input.vstream_buf;
        if (size < 0 || unsigned(size) > s.size) throw std::runtime_error("VPU packet too large");
        if (size) std::memcpy(s.vir_ptr, data, size);
        s.size = size;
        s.stream_end = end;
        check(hb_mm_mc_queue_input_buffer(&context, &input, 1000), "VPU submit");
    }

    bool pop(int timeout, const FrameHandler& onFrame) {
        media_codec_buffer_t output{};
        media_codec_output_buffer_info_t info{};
        int rc = hb_mm_mc_dequeue_output_buffer(&context, &output, &info, timeout);
        if (rc == HB_MEDIA_ERR_WAIT_TIMEOUT) return false;
        check(rc, "VPU output");
        struct ReturnFrame {
            media_codec_context_t* ctx;
            media_codec_buffer_t* buffer;
            ~ReturnFrame() { hb_mm_mc_queue_output_buffer(ctx, buffer, 100); }
        } guard{&context, &output};
        if (output.type != MC_VIDEO_FRAME_BUFFER) return false;
        auto& f = output.vframe_buf;
        // The codec also returns empty buffers during initialization and EOS.
        if (!f.size) return false;
        if (!f.vir_ptr[0] || !f.vir_ptr[1] || f.width <= 0 || f.height <= 0 ||
            f.width % 2 || f.height % 2 || f.stride < f.width || f.pix_fmt != MC_PIXEL_FORMAT_NV12)
            throw std::runtime_error("unexpected VPU NV12 frame");
        cv::Mat y(f.height, f.width, CV_8UC1, f.vir_ptr[0], f.stride);
        cv::Mat uv(f.height/2, f.width/2, CV_8UC2, f.vir_ptr[1], f.stride);
        cv::Mat bgr;
        cv::cvtColorTwoPlane(y, uv, bgr, cv::COLOR_YUV2BGR_NV12);
        onFrame(bgr);
        return true;
    }
};
}

void decode(const std::string& url, Metrics& metrics, const FrameHandler& onFrame) {
    Source source;
    int index = source.open(url);
    Decoder decoder;
    auto* codec = source.format->streams[index]->codecpar;
    decoder.start(*codec);
    metrics.connected = true;
    // RTSP SDP may carry the parameter sets separately from the first keyframe.
    auto* params = source.filter->par_out;
    bool needHeader = params->extradata_size > 0;
    auto* pkt = source.packet;
    auto lastOutput = Clock::now();
    while (running) {
        source.deadline = Clock::now() + std::chrono::seconds(5);
        int rc = av_read_frame(source.format, pkt);
        if (rc == AVERROR_EOF) break;
        check(rc, "read video");
        if (pkt->stream_index != index) {
            av_packet_unref(pkt);
            continue;
        }
        ++metrics.packets;
        check(av_bsf_send_packet(source.filter, pkt), "submit compressed packet");
        while ((rc = av_bsf_receive_packet(source.filter, pkt)) == 0) {
            if (needHeader) {
                decoder.push(params->extradata, params->extradata_size);
                needHeader = false;
            }
            decoder.push(pkt->data, pkt->size);
            av_packet_unref(pkt);
            if (decoder.pop(3, onFrame)) lastOutput = Clock::now();
            if (Clock::now() - lastOutput > std::chrono::seconds(10))
                throw std::runtime_error("VPU stalled");
        }
        if (rc != AVERROR(EAGAIN) && rc != AVERROR_EOF) check(rc, "Annex B packet");
    }
    if (running) {
        decoder.push(nullptr, 0, true);
        while (running && decoder.pop(200, onFrame)) {}
    }
}
