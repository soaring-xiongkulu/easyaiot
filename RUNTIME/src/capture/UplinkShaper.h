#ifndef RUNTIME_CAPTURE_UPLINK_SHAPER_H
#define RUNTIME_CAPTURE_UPLINK_SHAPER_H

#include <mutex>
#include <string>

#include "capture/CaptureTypes.h"

namespace runtime {
namespace capture {

/**
 * 上行分层整形执行面（规范10 §10）。
 *
 * 口径：单盒上行 15Mbps = 控制面信令 5Mbps（P0，本进程不承载）+ 业务承载 10Mbps；
 * 业务承载按 P1 视频 / P2 实时抓拍 / P3 断网补传三层排队，各层"上限"是天花板、不叠加。
 *
 * - 总池：pool = min(uplink_total_kbps, 实测可用 × 0.7)；
 * - 实测可用：被动探测，一次 PUT 的实测吞吐低于限速目标 85% 视为链路拥塞，
 *   取实测吞吐作为可用带宽估值；否则按"业务承载满额"处理（避免自己压自己）；
 * - 弱网五档：≥8 / 6~8 / 4~6 / 2~4 / <2 Mbps，连续两个 60 秒窗口低于阈值才降档，
 *   每级停留 ≥60 秒，恢复逐级回退；
 * - P2 令牌桶：容量 = snapshot_burst_kbps 的 1 秒额度（单张 577KB 可在 5Mbps 内一次过），
 *   补充速率 = 容量/5（每 5 秒一个桶）；并发由上传线程串行化保证；
 * - P3 令牌桶：容量/速率 = 补传额度，且仅在 P1+P2 占用 < 业务承载 70% 时准入。
 *
 * 线程安全：采集线程读档位参数，上传线程做令牌收付，内部统一加锁。
 */
struct ShaperSnapshot {
    int tier{0};
    std::string tierName{"full"};
    int availableKbps{0};    // 60 秒滑窗实测可用上行估值
    bool congested{false};   // 最近窗口是否判为拥塞
    int poolKbps{0};         // min(uplink_total, 实测可用 × 0.7)
    int videoKbps{0};        // P1 实际视频码率（降档后）
    int snapshotBurstKbps{0};
    int snapshotMeanKbps{0};
    int backfillKbps{0};      // P3 实际发送速率（0 = 暂停）
    int backfillCapKbps{0};   // P3 策略上限（未与 upload_rate_limit 取小前）
    int uploadLimitKbps{0};   // 策略 upload_rate_limit_kbps（全量包产能上限）
    bool backfillAllowed{false};
    bool fullCaptureAllowed{true};
    bool sampleCaptureAllowed{true};
    int snapshotIntervalFactor{1};
    int snapshotHeightPx{1080};
    long long snapshotTokensBytes{0};
    long long backfillTokensBytes{0};
};

class UplinkShaper {
public:
    void updatePolicy(const CapturePolicy& policy);

    // 窗口评估 + 令牌补充；两个循环都可随时调用（幂等）
    void tick(double now);

    // 采集侧参数：降档只改档位/间隔/是否采集，不改采集网格与窗口归属
    bool fullCaptureAllowed() const;
    bool sampleCaptureAllowed() const;
    int snapshotIntervalFactor() const;
    int snapshotHeightPx(int policyHeight) const;

    // P2：返回还需等待的秒数（<=0 表示令牌足够）
    double snapshotWaitSeconds(long long bytes, double now) const;
    void consumeSnapshot(long long bytes, double now);
    void refundSnapshot(long long bytes);
    int snapshotRateBps() const;  // 单张突发速率（字节/秒）

    // P3：准入（P1+P2 占用 < 业务承载 70%、非弱网暂停档）与令牌
    bool backfillAdmitted() const;
    double backfillWaitSeconds(long long bytes, double now) const;
    void consumeBackfill(long long bytes, double now);
    void refundBackfill(long long bytes);
    int backfillRateBps() const;   // 全量包发送速率（字节/秒）

    // 一次 PUT 的实测样本；targetKbps 为本次限速目标，用于判拥塞
    void noteTransfer(long long bytes, double seconds, int targetKbps, double now);

    ShaperSnapshot snapshot(double now) const;

private:
    struct Bucket {
        double tokens{0.0};
        double capacity{0.0};
        double ratePerSec{0.0};
        double lastRefill{0.0};
        double refillLocked(double now);
        void reset(double capacityBytes, double rateBytesPerSec, double now);
    };

    void recomputeLocked(double now) const;
    void refillLocked(double now) const;
    void evaluateWindowLocked(double now) const;
    bool backfillAdmittedLocked() const;
    static int tierFor(double availableKbps);
    static const char* tierName(int tier);

    mutable std::mutex mutex_;
    mutable CapturePolicy policy_;
    bool hasPolicy_{false};

    // 令牌桶
    mutable Bucket snapshot_;
    mutable Bucket backfill_;

    // 探测窗口
    mutable double windowStart_{0.0};
    mutable long long windowBytes_{0};
    mutable double windowSeconds_{0.0};
    mutable double windowTargetWeight_{0.0};  // Σ(targetKbps × bytes)，用于算加权目标速率
    mutable bool hasWindowSample_{false};

    // 档位与可用带宽
    mutable int tier_{0};
    mutable double availableKbps_{0.0};
    mutable bool congested_{false};
    mutable int lowStreak_{0};
    mutable double lastTierChange_{0.0};
    mutable double lastTick_{0.0};

    // 由 updatePolicy / tick 推导出的派生额度（kbps）
    mutable int poolKbps_{0};
    mutable int videoKbps_{0};
    mutable int snapshotBurstUsedKbps_{0};
    mutable int snapshotMeanKbps_{0};
    mutable int backfillKbps_{0};
    mutable int backfillSendKbps_{0};  // 与 upload_rate_limit_kbps 取小后的实际速率
    mutable int backfillCapKbps_{0};
    mutable int policyHeightPx_{1080};
};

}  // namespace capture
}  // namespace runtime

#endif  // RUNTIME_CAPTURE_UPLINK_SHAPER_H
