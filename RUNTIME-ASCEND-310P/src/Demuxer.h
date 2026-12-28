#pragma once

#include <chrono>
#include <functional>

extern "C" {
#if __has_include(<libavcodec/bsf.h>)
#include <libavcodec/bsf.h>
#endif
#include <libavformat/avformat.h>
}

namespace easyaiot::ascend {

struct Config;

class Demuxer {
public:
    Demuxer(const Config& config, const std::function<bool()>& stopping);
    ~Demuxer();
    Demuxer(const Demuxer&) = delete;
    Demuxer& operator=(const Demuxer&) = delete;

    const AVPacket* next();
    const AVCodecParameters& parameters() const { return *format_->streams[stream_]->codecpar; }
    bool live() const { return live_; }

private:
    static int interrupt(void* opaque);
    void readVideoDimensions(AVCodecParameters& parameters);
    const AVPacket* readPacket();
    void close() noexcept;

    const std::function<bool()>& stopping_;
    std::chrono::milliseconds timeout_;
    std::chrono::steady_clock::time_point deadline_{};
    AVFormatContext* format_{};
    AVBSFContext* filter_{};
    AVPacket* packet_{};
    AVPacket* annexB_{};
    int stream_{-1};
    bool haveFirstPacket_{};
    bool eof_{};
    bool live_{};
};

}  // namespace easyaiot::ascend
