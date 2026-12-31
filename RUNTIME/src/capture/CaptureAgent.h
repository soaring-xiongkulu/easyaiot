#ifndef RUNTIME_CAPTURE_CAPTURE_AGENT_H
#define RUNTIME_CAPTURE_CAPTURE_AGENT_H

#include <atomic>
#include <map>
#include <mutex>
#include <string>
#include <thread>
#include <vector>

#include "Config.h"
#include "capture/CaptureTypes.h"
#include "capture/PolicyClient.h"
#include "capture/SqliteSpool.h"
#include "capture/UplinkShaper.h"

namespace runtime {
namespace capture {

/**
 * 非 ONVIF 设备的抓拍采集器（RUNTIME task_type=capture）。
 *
 * 取帧：ffmpeg 单帧（-frames:v 1）拉 RTSP，按画质档位缩放后编码 JPEG；
 * 打包：单路一包 zip -0 + manifest.json；
 * 上传：包级 SQLite 队列 + 上行分层整形（P2 抓拍突发桶 / P3 补传准入与令牌）+ 指数退避，
 *       事件/抽样抢道并可抢占全量包；弱网五档只改发送侧参数与采集档位；
 * 策略：控制面版本号热加载，失败沿用本地缓存。
 */
class CaptureAgent {
public:
    explicit CaptureAgent(const Config& config);
    ~CaptureAgent();

    void start();
    void stop();
    void join();
    bool isRunning() const { return running_.load(); }

private:
    void policyLoop();
    void captureLoop();
    void packLoop();
    void sendLoop();

    void refreshPolicy();
    void refreshEvents();
    void applyPolicy(const CapturePolicy& policy);
    CapturePolicy policy() const;
    void loadCachedPolicy();
    void saveCachedPolicy(const CapturePolicy& policy) const;

    bool captureFrame(const CameraSpec& camera, const std::string& stream, int heightPx,
                      const std::string& outPath, std::string& error);
    std::string framePath(const std::string& kind, const std::string& deviceId, std::time_t ts) const;

    void tryCaptureFull(const CapturePolicy& policy, const CameraSpec& camera, size_t index, double now);
    void tryCaptureSample(const CapturePolicy& policy, const CameraSpec& camera, double now);
    void tryCaptureEvent(const CapturePolicy& policy, const CameraSpec& camera, double now);
    void recordCapture(const std::string& kind, const CameraSpec& camera, long long slotTs,
                       const std::string& path, const std::string& error, int fetchMs);

    void packClosedWindows(const CapturePolicy& policy);
    void packOne(const CapturePolicy& policy, const CameraSpec& camera,
                 long long windowStart, long long windowEnd);
    bool writeManifest(const CapturePolicy& policy, const CameraSpec& camera,
                       const std::vector<FrameRow>& frames, long long windowStart, long long windowEnd,
                       long long packageBytes, const std::string& packageSha256,
                       const std::string& manifestPath) const;

    void sendOnce(const CapturePolicy& policy);
    enum class UploadOutcome { kSent, kFailed, kDropped, kPreempted };
    UploadOutcome uploadRow(const PackageRow& row, long bytesPerSecond);
    void housekeep(const CapturePolicy& policy);

    std::string statusJson() const;
    // 每 10 秒把 statusJson 落到 state/status.json，供节点 Agent 心跳上报云端
    void dumpStatusFile() const;

    std::string apiBase_;
    std::string token_;
    std::string root_;
    std::string ffmpegBin_;
    int nodeId_{0};
    int policyPollSec_{60};
    int eventPollSec_{5};
    int tickMs_{500};

    mutable SqliteSpool spool_;
    PolicyClient client_;
    UplinkShaper shaper_;
    mutable std::mutex policyMutex_;
    CapturePolicy policy_;
    bool hasPolicy_{false};
    std::string policyError_;

    std::atomic<bool> running_{false};
    std::thread policyThread_;
    std::thread captureThread_;
    std::thread packThread_;
    std::thread sendThread_;

    mutable std::mutex stateMutex_;
    std::map<std::string, long long> lastFullSlot_;
    std::map<std::string, long long> lastSamplePeriod_;
    std::map<std::string, double> eventDeadline_;
    std::map<std::string, double> eventLastCapture_;
    std::string lastError_;
    double lastCaptureTs_{0};
    double lastPolicyTs_{0};
    long long capturesOk_{0};
    long long capturesFailed_{0};
    long long uploadsOk_{0};
    long long uploadsFailed_{0};
    long long dropped_{0};
    long long expired_{0};
    double lastPreemptTs_{0};  // 上次抢占全量包的时间（限制抢占频率）
};

}  // namespace capture
}  // namespace runtime

#endif  // RUNTIME_CAPTURE_CAPTURE_AGENT_H