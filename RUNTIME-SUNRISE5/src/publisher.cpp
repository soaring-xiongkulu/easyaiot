#include "publisher.h"
#include <hb_media_codec.h>
#include <opencv2/imgproc.hpp>
extern "C" {
#include <libavformat/avformat.h>
}
#include <chrono>
#include <cstring>
#include <iostream>
#include <thread>

using namespace std::chrono_literals;
namespace {
using Clock = std::chrono::steady_clock;

// The X5 encoder emits Annex B. Supply SPS/PPS to the FLV muxer before its header.
struct Encoder {
    media_codec_context_t context{};
    bool initialized = false, started = false;
    AVFormatContext* mux = nullptr;
    AVStream* stream = nullptr;
    AVPacket* packet = av_packet_alloc();
    cv::Size size;
    Clock::time_point first, deadline;
    int64_t last = -1;

    ~Encoder() {
        if (mux) {
            deadline = Clock::now() + 1s;
            if (mux->pb) avio_closep(&mux->pb);
            avformat_free_context(mux);
        }
        av_packet_free(&packet);
        if (started) hb_mm_mc_stop(&context);
        if (initialized) hb_mm_mc_release(&context);
    }

    void init(cv::Size dims, int fps, int kbps) {
        if (!packet) throw std::bad_alloc();
        size = dims;
        if (size.width % 2 || size.height % 2 || size.width > 4096 || size.height > 4096)
            throw std::runtime_error("unsupported encoder dimensions");
        context.encoder = true;
        context.codec_id = MEDIA_CODEC_ID_H264;
        auto& p = context.video_enc_params;
        p.width = size.width;
        p.height = size.height;
        p.pix_fmt = MC_PIXEL_FORMAT_NV12;
        p.bitstream_buf_size = (size.area()*3/2 + 1023) & ~1023;
        p.bitstream_buf_count = p.frame_buf_count = 3;
        p.gop_params.gop_preset_idx = 1;
        p.gop_params.decoding_refresh_type = 2;
        p.rc_params.mode = MC_AV_RC_MODE_H264CBR;
        check(hb_mm_mc_get_rate_control_config(&context, &p.rc_params), "VPU rate control");
        auto& rc = p.rc_params.h264_cbr_params;
        rc.intra_period = fps;
        rc.frame_rate = fps;
        rc.bit_rate = kbps;
        rc.vbv_buffer_size = kbps;
        rc.intra_qp = 30;
        rc.initial_rc_qp = 22;
        rc.min_qp_I = rc.min_qp_P = rc.min_qp_B = 8;
        rc.max_qp_I = rc.max_qp_P = rc.max_qp_B = 50;
        check(hb_mm_mc_initialize(&context), "encoder initialize");
        initialized = true;
        check(hb_mm_mc_configure(&context), "encoder configure");
        mc_av_codec_startup_params_t params{};
        check(hb_mm_mc_start(&context, &params), "encoder start");
        started = true;
    }

    std::vector<uint8_t> encode(const cv::Mat& bgr) {
        cv::Mat i420;
        cv::cvtColor(bgr, i420, cv::COLOR_BGR2YUV_I420);
        media_codec_buffer_t input{};
        input.type = MC_VIDEO_FRAME_BUFFER;
        check(hb_mm_mc_dequeue_input_buffer(&context, &input, 1000), "encoder input");
        auto& f = input.vframe_buf;
        f.width = size.width;
        f.height = size.height;
        f.pix_fmt = MC_PIXEL_FORMAT_NV12;
        f.size = size.area() * 3/2;
        int pitch = f.stride ? f.stride : size.width;
        if (!f.vir_ptr[0] || !f.vir_ptr[1] || pitch < size.width)
            throw std::runtime_error("invalid encoder input");
        cv::Mat y(f.height, f.width, CV_8UC1, f.vir_ptr[0], pitch);
        i420.rowRange(0, f.height).copyTo(y);
        auto* u = i420.data + size.area();
        auto* v = u + size.area()/4;
        for (int j = 0; j < f.height/2; ++j) {
            auto* dst = f.vir_ptr[1] + j*pitch;
            for (int i = 0; i < f.width/2; ++i) {
                dst[2*i] = *u++;
                dst[2*i+1] = *v++;
            }
        }
        check(hb_mm_mc_queue_input_buffer(&context, &input, 1000), "encoder submit");
        media_codec_buffer_t output{};
        media_codec_output_buffer_info_t info{};
        check(hb_mm_mc_dequeue_output_buffer(&context, &output, &info, 1000), "encoder output");
        auto& s = output.vstream_buf;
        std::vector<uint8_t> bytes(s.vir_ptr, s.vir_ptr + s.size);
        check(hb_mm_mc_queue_output_buffer(&context, &output, 100), "encoder release");
        return bytes;
    }

    void send(const std::string& url, const std::vector<uint8_t>& bytes, int fps) {
        bool key = false;
        size_t header = 0;
        for (size_t i = 2; i + 1 < bytes.size(); ++i) {
            if (bytes[i] != 1 || bytes[i-1] || bytes[i-2]) continue;
            int type = bytes[i+1] & 31;
            if (type == 1 || type == 5) {
                key = type == 5;
                header = i - (i >= 3 && !bytes[i-3] ? 3 : 2);
                break;
            }
        }
        deadline = Clock::now() + 3s;
        if (!mux) {
            if (!key || !header) throw std::runtime_error("missing H264 keyframe or SPS/PPS");
            check(avformat_alloc_output_context2(&mux, nullptr, "flv", url.c_str()), "FLV mux");
            mux->interrupt_callback = {[](void* opaque) -> int {
                return !running || Clock::now() >= static_cast<Encoder*>(opaque)->deadline;
            }, this};
            stream = avformat_new_stream(mux, nullptr);
            if (!stream) throw std::bad_alloc();
            stream->time_base = {1, 1000};
            stream->avg_frame_rate = {fps, 1};
            auto& codec = *stream->codecpar;
            codec.codec_type = AVMEDIA_TYPE_VIDEO;
            codec.codec_id = AV_CODEC_ID_H264;
            codec.width = size.width;
            codec.height = size.height;
            codec.extradata = static_cast<uint8_t*>(av_mallocz(header + AV_INPUT_BUFFER_PADDING_SIZE));
            if (!codec.extradata) throw std::bad_alloc();
            std::memcpy(codec.extradata, bytes.data(), header);
            codec.extradata_size = header;
            check(avio_open2(&mux->pb, url.c_str(), AVIO_FLAG_WRITE, &mux->interrupt_callback, nullptr), "RTMP connect");
            check(avformat_write_header(mux, nullptr), "FLV header");
            first = Clock::now();
        }
        check(av_new_packet(packet, bytes.size()), "FLV packet");
        std::memcpy(packet->data, bytes.data(), bytes.size());
        packet->stream_index = stream->index;
        auto ms = std::chrono::duration_cast<std::chrono::milliseconds>(Clock::now() - first).count();
        last = std::max(last+1, static_cast<int64_t>(ms));
        packet->pts = packet->dts = av_rescale_q(last, {1, 1000}, stream->time_base);
        if (key) packet->flags |= AV_PKT_FLAG_KEY;
        int rc = av_write_frame(mux, packet);
        av_packet_unref(packet);
        check(rc, "RTMP publish");
    }
};
}

Publisher::Publisher(const std::string& url, int fps, int kbps, bool start)
    : url(url), fps(fps), kbps(kbps) {
    if (!url.empty() && url.rfind("rtmp://", 0) && url.rfind("rtmps://", 0))
        throw std::runtime_error("expected RTMP/RTMPS output");
    if (!toggle(start)) throw std::runtime_error("missing rtmp_url");
}

bool Publisher::toggle(bool start) {
    if (start && url.empty()) return false;
    enabled = start;
    if (!start) streaming = false;
    changed.notify_all();
    return true;
}

void Publisher::submit(const cv::Mat& frame, const Json::Value& detections) {
    if (!enabled) return;
    std::lock_guard lock(mutex);
    latest = frame;
    boxes = detections;
    changed.notify_one();
}

void Publisher::run() {
    std::unique_ptr<Encoder> encoder;
    while (running) {
        cv::Mat frame;
        Json::Value objects;
        {
            std::unique_lock lock(mutex);
            changed.wait_for(lock, 500ms, [&] { return !running || !latest.empty() || (!enabled && encoder); });
            if (enabled && latest.empty()) {
                if (encoder && Clock::now() > encoder->deadline) {
                    streaming = false;
                    lock.unlock();
                    encoder.reset();
                }
                continue;
            }
            if (!enabled) {
                latest.release();
                lock.unlock();
                streaming = false;
                encoder.reset();
                continue;
            }
            frame = std::move(latest);
            objects.swap(boxes);
        }
        try {
            cv::Mat draw = frame.clone();
            for (const auto& item : objects) {
                const auto& b = item["bbox"];
                cv::Point a(b[0].asInt(), b[1].asInt()), z(b[2].asInt(), b[3].asInt());
                cv::rectangle(draw, a, z, {20, 220, 40}, 2);
                cv::putText(draw, item["class_name"].asString(), {a.x, std::max(14, a.y - 5)},
                            cv::FONT_HERSHEY_SIMPLEX, .5, {20, 220, 40}, 1, cv::LINE_AA);
            }
            if (!encoder || encoder->size != frame.size()) {
                encoder.reset();
                encoder = std::make_unique<Encoder>();
                encoder->init(frame.size(), fps, kbps);
            }
            encoder->send(url, encoder->encode(draw), fps);
            streaming = enabled.load();
            ++sent;
        } catch (const std::exception& e) {
            std::cerr << e.what() << std::endl;
            streaming = false;
            ++errors;
            encoder.reset();
            for (int i = 0; i < 30 && running && enabled; ++i) std::this_thread::sleep_for(100ms);
        }
    }
}
