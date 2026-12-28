#include "Demuxer.h"
#include "Config.h"

extern "C" {
#include <libavcodec/avcodec.h>
}

#include <memory>
#include <stdexcept>
#include <string>

namespace easyaiot::ascend {
namespace {

void avCheck(int result, const char* operation) {
    if (result >= 0) return;
    char message[AV_ERROR_MAX_STRING_SIZE]{};
    av_strerror(result, message, sizeof(message));
    throw std::runtime_error(std::string(operation) + ": " + message);
}

}  // namespace

Demuxer::Demuxer(const Config& config, const std::function<bool()>& stopping)
    : stopping_(stopping), timeout_(config.timeoutMs),
      live_(config.source.rfind("rtsp://", 0) == 0 || config.source.rfind("rtsps://", 0) == 0) {
    try {
        format_ = avformat_alloc_context();
        if (!format_) throw std::bad_alloc();
        format_->interrupt_callback = {interrupt, this};
        // Allow format/codec parsers to extract metadata without opening a video decoder.
        format_->codec_whitelist = av_strdup("none");
        if (!format_->codec_whitelist) throw std::bad_alloc();

        AVDictionary* options = nullptr;
        // The interrupt callback enforces deadlines. In FFmpeg 4.x the
        // RTSP "timeout" option instead enables server listen mode.
        if (live_) av_dict_set(&options, "rtsp_transport", "tcp", 0);
        deadline_ = std::chrono::steady_clock::now() + timeout_;
        const int opened = avformat_open_input(&format_, config.source.c_str(), nullptr, &options);
        av_dict_free(&options);
        avCheck(opened, "avformat_open_input");
        // RTSP already describes its tracks in SDP. Probing for dimensions without
        // a decoder can exhaust the read deadline and leave the socket at EOF.
        if (!live_) {
            deadline_ = std::chrono::steady_clock::now() + timeout_;
            avCheck(avformat_find_stream_info(format_, nullptr), "avformat_find_stream_info");
        }
        stream_ = av_find_best_stream(format_, AVMEDIA_TYPE_VIDEO, -1, -1, nullptr, 0);
        avCheck(stream_, "av_find_best_stream");
        const auto* stream = format_->streams[stream_];
        const auto codec = stream->codecpar->codec_id;
        if (codec != AV_CODEC_ID_H264 && codec != AV_CODEC_ID_HEVC) {
            throw std::runtime_error("Ascend DVPP requires an H.264 or H.265 source");
        }

        std::string filters = codec == AV_CODEC_ID_H264 ? "h264_mp4toannexb" : "hevc_mp4toannexb";
        // An RTSP session can carry parameter sets only in the SDP. Pass
        // them with keyframes so that DVPP receives headers in-band.
        if (live_) filters += ",dump_extra";
        avCheck(av_bsf_list_parse_str(filters.c_str(), &filter_), "av_bsf_list_parse_str");
        avCheck(avcodec_parameters_copy(filter_->par_in, stream->codecpar), "avcodec_parameters_copy");
        filter_->time_base_in = stream->time_base;
        avCheck(av_bsf_init(filter_), "av_bsf_init");
        packet_ = av_packet_alloc();
        annexB_ = av_packet_alloc();
        if (!packet_ || !annexB_) throw std::bad_alloc();
        if (stream->codecpar->width <= 0 || stream->codecpar->height <= 0) {
            readVideoDimensions(*stream->codecpar);
        }
    } catch (...) {
        close();
        throw;
    }
}

Demuxer::~Demuxer() { close(); }

void Demuxer::close() noexcept {
    av_packet_free(&packet_);
    av_packet_free(&annexB_);
    av_bsf_free(&filter_);
    avformat_close_input(&format_);
}

int Demuxer::interrupt(void* opaque) {
    const auto& self = *static_cast<Demuxer*>(opaque);
    return self.stopping_() || std::chrono::steady_clock::now() >= self.deadline_;
}

void Demuxer::readVideoDimensions(AVCodecParameters& parameters) {
    // Some RTSP streams only expose their dimensions in the coded headers.
    // Inspect access units without opening a software decoder.
    const std::unique_ptr<AVCodecParserContext, decltype(&av_parser_close)> parser(
        av_parser_init(parameters.codec_id), av_parser_close);
    const auto freeContext = [](AVCodecContext* context) { avcodec_free_context(&context); };
    const std::unique_ptr<AVCodecContext, decltype(freeContext)> context(
        avcodec_alloc_context3(nullptr), freeContext);
    if (!parser || !context) throw std::runtime_error("Cannot initialize the H.264/H.265 header parser");
    avCheck(avcodec_parameters_to_context(context.get(), filter_->par_out), "avcodec_parameters_to_context");
    parser->flags |= PARSER_FLAG_COMPLETE_FRAMES;
    deadline_ = std::chrono::steady_clock::now() + timeout_;
    while (const auto* packet = readPacket()) {
        uint8_t* parsed{};
        int parsedSize{};
        avCheck(av_parser_parse2(parser.get(), context.get(), &parsed, &parsedSize,
                                 packet->data, packet->size, packet->pts, packet->dts, packet->pos),
                "av_parser_parse2");
        if (parser->width <= 0 || parser->height <= 0) continue;
        if (live_ && parser->key_frame != 1 && !(packet->flags & AV_PKT_FLAG_KEY)) continue;
        parameters.width = parser->width;
        parameters.height = parser->height;
        parameters.format = parser->format;
        haveFirstPacket_ = true;
        return;
    }
    throw std::runtime_error("Cannot read video dimensions from H.264/H.265 headers");
}

const AVPacket* Demuxer::next() {
    if (haveFirstPacket_) {
        haveFirstPacket_ = false;
        return annexB_;
    }
    deadline_ = std::chrono::steady_clock::now() + timeout_;
    return readPacket();
}

const AVPacket* Demuxer::readPacket() {
    av_packet_unref(annexB_);
    while (!stopping_()) {
        if (std::chrono::steady_clock::now() >= deadline_) {
            throw std::runtime_error("No video access units within ascend.timeout_ms");
        }
        const int filtered = av_bsf_receive_packet(filter_, annexB_);
        if (filtered == 0) return annexB_;
        if (filtered == AVERROR_EOF) return nullptr;
        if (filtered != AVERROR(EAGAIN)) avCheck(filtered, "av_bsf_receive_packet");
        if (eof_) throw std::runtime_error("Unexpected incomplete Annex B filter drain");

        const int result = av_read_frame(format_, packet_);
        if (stopping_()) return nullptr;
        if (result == AVERROR_EOF && !live_) {
            avCheck(av_bsf_send_packet(filter_, nullptr), "av_bsf_send_packet(EOS)");
            eof_ = true;
        } else {
            avCheck(result, "av_read_frame");
            if (packet_->stream_index == stream_ && packet_->size > 0) {
                avCheck(av_bsf_send_packet(filter_, packet_), "av_bsf_send_packet");
            }
            av_packet_unref(packet_);
        }
    }
    return nullptr;
}

}  // namespace easyaiot::ascend
