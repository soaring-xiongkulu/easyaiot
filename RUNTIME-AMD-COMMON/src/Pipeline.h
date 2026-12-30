#pragma once

#include "BoundedRing.h"
#include "Config.h"
#include "EventBus.h"
#include "OnnxEngine.h"
#include "RtmpEncoder.h"
#include "VaapiDecoder.h"

#include <atomic>
#include <chrono>
#include <cstdint>
#include <memory>
#include <mutex>
#include <string>
#include <thread>
#include <vector>

namespace easyaiot::amd {

struct FrameResult {
    std::uint64_t sequence{0};
    std::vector<Detection> detections;
    int lane{0};
    double inferenceMs{0};
};

struct RuntimeMetrics {
    std::atomic<std::uint64_t> decoded{0};
    std::atomic<std::uint64_t> dispatched{0};
    std::atomic<std::uint64_t> inferred{0};
    std::atomic<std::uint64_t> detections{0};
    std::atomic<std::uint64_t> alerts{0};
    std::atomic<std::uint64_t> decodeDrops{0};
    std::atomic<std::uint64_t> inferDrops{0};
    std::atomic<std::uint64_t> resultDrops{0};
    std::atomic<std::uint64_t> encodeDrops{0};
    std::atomic<std::uint64_t> encoded{0};
    std::atomic<std::uint64_t> errors{0};
    std::atomic<double> lastInferenceMs{0};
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
    struct Lane {
        int id{0};
        std::unique_ptr<BoundedRing<DecodedFrame>> queue;
        std::vector<std::unique_ptr<OnnxSession>> sessions;
        std::thread worker;
    };

    void validateHardware();
    void decodeLoop();
    void dispatchLoop();
    void inferLoop(Lane& lane);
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
    std::string gpuName_;
    std::string gfxArch_;
    std::size_t deviceMemoryBytes_{0};
    std::size_t modelBytes_{0};
    std::size_t preallocatedIoBytes_{0};
    bool encoderEnabled_{false};

    std::vector<std::unique_ptr<OnnxModel>> models_;
    std::unique_ptr<RtmpEncoder> encoder_;
    BoundedRing<DecodedFrame> decodeRing_;
    BoundedRing<DecodedFrame> encodeRing_;
    BoundedRing<FrameResult> resultRing_;
    std::vector<std::unique_ptr<Lane>> lanes_;
    std::mutex gpuMutex_;
    std::mutex overlayMutex_;
    std::shared_ptr<const std::vector<Detection>> overlayDetections_;
    std::thread decodeThread_;
    std::thread dispatchThread_;
    std::thread encodeThread_;
    std::thread emitThread_;
    std::thread heartbeatThread_;
    std::thread controlThread_;
};

}  // namespace easyaiot::amd
