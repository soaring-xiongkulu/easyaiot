#pragma once

#include "BoundedRing.h"
#include "Config.h"
#include "Detection.h"
#include "EventBus.h"
#include "HisiMedia.h"
#include "RtmpEncoder.h"

#include <atomic>
#include <chrono>
#include <cstdint>
#include <memory>
#include <mutex>
#include <string>
#include <thread>
#include <vector>

namespace easyaiot::hisi {

struct RuntimeMetrics {
    std::atomic<std::uint64_t> decoded{0};
    std::atomic<std::uint64_t> inferred{0};
    std::atomic<std::uint64_t> detections{0};
    std::atomic<std::uint64_t> alerts{0};
    std::atomic<std::uint64_t> encodedFrames{0};
    std::atomic<std::uint64_t> encoded{0};
    std::atomic<std::uint64_t> resultDrops{0};
    std::atomic<std::uint64_t> errors{0};
    std::atomic<double> lastInferenceMs{0};
    std::atomic<std::int64_t> lastFrameTime{0};
};

class Pipeline {
public:
    explicit Pipeline(RuntimeConfig config);
    ~Pipeline();

    void start();
    void stop();
    bool running() const noexcept { return running_.load(); }
    bool failed() const noexcept { return metrics_.errors.load() != 0; }
    std::string healthJson() const;

private:
    void inferLoop();
    void encodeLoop();
    void emitLoop();
    void heartbeatLoop();
    void controlLoop();
    std::string makeAlertJson(const FrameResult& result) const;
    static std::string nowIso();

    RuntimeConfig config_;
    EventBus eventBus_;
    RuntimeMetrics metrics_;
    std::atomic<bool> running_{false};
    std::atomic<bool> started_{false};
    std::chrono::steady_clock::time_point startedAt_{};
    std::chrono::steady_clock::time_point lastAlertAt_{};
    std::string deviceName_;
    std::atomic<std::size_t> modelBytes_{0};
    bool encoderEnabled_{false};

    std::unique_ptr<HisiMedia> media_;
    std::unique_ptr<RtmpEncoder> encoder_;
    BoundedRing<FrameResult> resultRing_;
    std::mutex overlayMutex_;
    std::shared_ptr<const std::vector<Detection>> overlayDetections_;
    std::thread inferThread_;
    std::thread encodeThread_;
    std::thread emitThread_;
    std::thread heartbeatThread_;
    std::thread controlThread_;
};

}  // namespace easyaiot::hisi
