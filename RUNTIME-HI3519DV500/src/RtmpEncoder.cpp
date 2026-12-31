#include "RtmpEncoder.h"

extern "C" {
#include <libavcodec/avcodec.h>
#include <libavformat/avformat.h>
#include <libavutil/avutil.h>
}

#include <algorithm>
#include <cstring>
#include <iostream>
#include <stdexcept>
#include <utility>

namespace easyaiot::hisi {
namespace {

struct Nalu {
    const std::uint8_t* data;
    std::size_t size;
};

std::vector<Nalu> splitAnnexB(const std::vector<std::uint8_t>& data) {
    std::vector<Nalu> nals;
    const std::uint8_t* bytes = data.data();
    const std::size_t size = data.size();
    auto findStart = [&](std::size_t from, std::size_t& prefixLen) -> std::size_t {
        for (std::size_t pos = from; pos + 3 <= size; ++pos) {
            if (bytes[pos] == 0 && bytes[pos + 1] == 0) {
                if (bytes[pos + 2] == 1) {
                    prefixLen = 3;
                    return pos;
                }
                if (pos + 4 <= size && bytes[pos + 2] == 0 && bytes[pos + 3] == 1) {
                    prefixLen = 4;
                    return pos;
                }
            }
        }
        return size;
    };

    std::size_t prefixLen = 0;
    std::size_t start = findStart(0, prefixLen);
    while (start < size) {
        const std::size_t nalStart = start + prefixLen;
        std::size_t nextPrefixLen = 0;
        const std::size_t next = findStart(nalStart, nextPrefixLen);
        std::size_t nalEnd = next;
        while (nalEnd > nalStart && bytes[nalEnd - 1] == 0) --nalEnd;
        if (nalEnd > nalStart) {
            nals.push_back({bytes + nalStart, nalEnd - nalStart});
        }
        start = next;
        prefixLen = nextPrefixLen;
    }
    return nals;
}

void appendBe32(std::vector<std::uint8_t>& output, std::uint32_t value) {
    output.push_back(static_cast<std::uint8_t>((value >> 24) & 0xff));
    output.push_back(static_cast<std::uint8_t>((value >> 16) & 0xff));
    output.push_back(static_cast<std::uint8_t>((value >> 8) & 0xff));
    output.push_back(static_cast<std::uint8_t>(value & 0xff));
}
}  // namespace

RtmpEncoder::RtmpEncoder(const RuntimeConfig& config) : config_(config) {
    ptsStepMs_ = std::max(1, 1000 / std::max(1, config_.fps));
}

RtmpEncoder::~RtmpEncoder() { close(); }

void RtmpEncoder::validateHardware() const {}

void RtmpEncoder::closeOutput() {
    if (format_) {
        if (format_->pb && headerWritten_) {
            av_write_trailer(format_);
        }
        if (format_->pb) avio_closep(&format_->pb);
        avformat_free_context(format_);
        format_ = nullptr;
    }
    stream_ = nullptr;
    headerWritten_ = false;
}

void RtmpEncoder::close() { closeOutput(); }

bool RtmpEncoder::openOutput() {
    closeOutput();
    if (sps_.empty() || pps_.empty()) return false;
    if (avformat_alloc_output_context2(&format_, nullptr, "flv", config_.rtmpUrl.c_str()) < 0 ||
        !format_) {
        std::cerr << "[HISI RTMP] cannot allocate output context for " << config_.rtmpUrl << '\n';
        return false;
    }
    stream_ = avformat_new_stream(format_, nullptr);
    if (!stream_) {
        closeOutput();
        return false;
    }
    stream_->time_base.num = 1;
    stream_->time_base.den = 1000;
    AVCodecParameters* codecpar = stream_->codecpar;
    codecpar->codec_type = AVMEDIA_TYPE_VIDEO;
    codecpar->codec_id = AV_CODEC_ID_H264;
    codecpar->width = config_.outputWidth;
    codecpar->height = config_.outputHeight;
    codecpar->format = AV_PIX_FMT_YUV420P;
    codecpar->bit_rate = static_cast<std::int64_t>(config_.bitrateKbps) * 1000;
    codecpar->codec_tag = 0;

    std::vector<std::uint8_t> extradata;
    extradata.push_back(1);
    extradata.push_back(sps_.size() > 1 ? sps_[1] : 0x42);
    extradata.push_back(sps_.size() > 2 ? sps_[2] : 0x00);
    extradata.push_back(sps_.size() > 3 ? sps_[3] : 0x1e);
    extradata.push_back(0xff);
    extradata.push_back(0xe1);
    extradata.push_back(static_cast<std::uint8_t>((sps_.size() >> 8) & 0xff));
    extradata.push_back(static_cast<std::uint8_t>(sps_.size() & 0xff));
    extradata.insert(extradata.end(), sps_.begin(), sps_.end());
    extradata.push_back(1);
    extradata.push_back(static_cast<std::uint8_t>((pps_.size() >> 8) & 0xff));
    extradata.push_back(static_cast<std::uint8_t>(pps_.size() & 0xff));
    extradata.insert(extradata.end(), pps_.begin(), pps_.end());
    codecpar->extradata = static_cast<std::uint8_t*>(
        av_mallocz(extradata.size() + AV_INPUT_BUFFER_PADDING_SIZE));
    if (!codecpar->extradata) {
        closeOutput();
        return false;
    }
    std::memcpy(codecpar->extradata, extradata.data(), extradata.size());
    codecpar->extradata_size = static_cast<int>(extradata.size());

    AVDictionary* options = nullptr;
    av_dict_set(&options, "rtmp_live", "live", 0);
    const int openRet = avio_open2(&format_->pb, config_.rtmpUrl.c_str(), AVIO_FLAG_WRITE,
                                   nullptr, &options);
    av_dict_free(&options);
    if (openRet < 0) {
        char error[256] = {0};
        av_strerror(openRet, error, sizeof(error));
        std::cerr << "[HISI RTMP] open failed " << config_.rtmpUrl << ": " << error << '\n';
        closeOutput();
        return false;
    }
    const int headerRet = avformat_write_header(format_, nullptr);
    if (headerRet < 0) {
        char error[256] = {0};
        av_strerror(headerRet, error, sizeof(error));
        std::cerr << "[HISI RTMP] write_header failed: " << error << '\n';
        closeOutput();
        return false;
    }
    headerWritten_ = true;
    std::cerr << "[HISI RTMP] connected " << config_.rtmpUrl << '\n';
    return true;
}

bool RtmpEncoder::push(const std::vector<std::uint8_t>& annexB) {
    const auto nals = splitAnnexB(annexB);
    if (nals.empty()) return false;

    bool gotSps = false;
    bool gotPps = false;
    for (const auto& nal : nals) {
        if (nal.size < 2) continue;
        const int type = nal.data[0] & 0x1f;
        if (type == 7) {
            sps_.assign(nal.data, nal.data + nal.size);
            gotSps = true;
        } else if (type == 8) {
            pps_.assign(nal.data, nal.data + nal.size);
            gotPps = true;
        }
    }

    if (!headerWritten_) {
        if (sps_.empty() || pps_.empty()) return false;
        if (!openOutput()) return false;
    }

    std::vector<std::uint8_t> avcc;
    bool keyframe = false;
    for (const auto& nal : nals) {
        if (nal.size < 2) continue;
        const int type = nal.data[0] & 0x1f;
        if (type == 7 || type == 8 || type == 9) continue;  // SPS/PPS/AUD handled separately
        if (type == 5) keyframe = true;
        appendBe32(avcc, static_cast<std::uint32_t>(nal.size));
        avcc.insert(avcc.end(), nal.data, nal.data + nal.size);
    }
    if (avcc.empty()) return gotSps || gotPps;

    AVPacket* packet = av_packet_alloc();
    if (!packet) return false;
    if (av_new_packet(packet, static_cast<int>(avcc.size())) < 0) {
        av_packet_free(&packet);
        return false;
    }
    std::memcpy(packet->data, avcc.data(), avcc.size());
    packet->stream_index = 0;
    packet->pts = frameIndex_ * ptsStepMs_;
    packet->dts = packet->pts;
    packet->duration = ptsStepMs_;
    if (keyframe) packet->flags |= AV_PKT_FLAG_KEY;
    const int ret = av_interleaved_write_frame(format_, packet);
    av_packet_free(&packet);
    if (ret < 0) {
        char error[256] = {0};
        av_strerror(ret, error, sizeof(error));
        std::cerr << "[HISI RTMP] write failed: " << error << '\n';
        closeOutput();
        return false;
    }
    ++frameIndex_;
    return true;
}

}  // namespace easyaiot::hisi
