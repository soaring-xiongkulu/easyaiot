#pragma once

#include "Config.h"
#include "Detection.h"

#include <atomic>
#include <cstdint>
#include <mutex>
#include <string>
#include <thread>
#include <vector>

struct AVFormatContext;
struct AVPacket;

namespace easyaiot::hisi {

// MPP media pipeline: FFmpeg RTSP demux -> VDEC -> VPSS (ch0 output, ch1 AI 640x640)
// -> VENC H264. Runs demux on its own thread; frame acquisition is explicit so the
// inference and encoding loops stay decoupled.
class HisiMedia {
public:
    explicit HisiMedia(const RuntimeConfig& config);
    ~HisiMedia();

    HisiMedia(const HisiMedia&) = delete;
    HisiMedia& operator=(const HisiMedia&) = delete;

    void validateHardware() const;
    void start();
    void stop();
    bool running() const { return running_.load(); }

    // Copies the 640x640 NV12 frame produced by VPSS ch1 (letterboxed, gray bars).
    bool acquireInferFrame(std::vector<std::uint8_t>& nv12, int timeoutMs = 50);

    // Gets VPSS ch0 output frame, draws boxes (in output pixel coordinates) when enabled,
    // and sends it to VENC.
    bool encodeFrame(const std::vector<Detection>& outputDetections, bool draw, int timeoutMs = 50);

    // Reads one encoded H264 access unit (Annex-B) from VENC.
    bool nextVencPacket(std::vector<std::uint8_t>& packet, int timeoutMs = 0);

    void requestIdr();
    void sourceSize(int& width, int& height) const;

    std::string decoderName() const;
    std::string encoderName() const;
    bool vencEnabled() const { return vencCreated_; }

private:
    void initSystemAndVb(int maxWidth, int maxHeight);
    void initVdec(int maxWidth, int maxHeight, bool h265, int fps);
    void initVpss(int maxWidth, int maxHeight, int outputWidth, int outputHeight);
    void initVenc(int outputWidth, int outputHeight, int fps);
    void deinitMpp();

    bool openDemux(bool updateSourceSize);
    void closeDemux();
    void demuxLoop();
    void reconnect();

    void drawOverlay(const void* frameInfo, const std::vector<Detection>& detections) const;

    const RuntimeConfig& config_;
    std::atomic<bool> running_{false};
    std::atomic<bool> stopRequested_{false};
    std::atomic<int> sourceWidth_{0};
    std::atomic<int> sourceHeight_{0};

    // MPP state
    bool sysInited_ = false;
    bool vdecCreated_ = false;
    bool vpssCreated_ = false;
    bool vencCreated_ = false;
    int maxWidth_ = 1920;
    int maxHeight_ = 1080;
    int outputWidth_ = 1280;
    int outputHeight_ = 720;
    int fps_ = 25;

    // Demux state (owned by demux thread after start())
    AVFormatContext* format_ = nullptr;
    int videoStreamIndex_ = -1;
    std::thread demuxThread_;
    mutable std::mutex demuxMutex_;
};

}  // namespace easyaiot::hisi
