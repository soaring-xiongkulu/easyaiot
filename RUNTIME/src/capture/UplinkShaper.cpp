#include "capture/UplinkShaper.h"

#include <algorithm>
#include <cmath>

namespace runtime {
namespace capture {
namespace {

// 探测与降档节奏（规范10 §10.1/§10.2）
constexpr double kWindowSec = 60.0;          // 60 秒滑窗
constexpr double kMinTierDwellSec = 60.0;    // 每级停留 ≥60 秒
constexpr double kCongestionRatio = 0.85;    // 实测不足目标的 85% 视为拥塞
constexpr double kPoolRatio = 0.7;           // 总池 = 业务承载 × 70%
constexpr int kSnapshotBucketSeconds = 5;    // P2 每 5 秒一个桶
constexpr int kMinKbps = 64;                 // 额度地板，避免额度为 0 时彻底停发

// 五档：0 满速 ≥8Mbps；1 6~8；2 4~6；3 2~4；4 <2Mbps
constexpr int kTierCount = 5;
constexpr int kTierVideoKbps[kTierCount] = {4000, 4000, 2500, 1500, 1000};
constexpr double kTierLowerKbps[kTierCount] = {8000.0, 6000.0, 4000.0, 2000.0, 0.0};

double kbpsToBytes(double kbps) { return kbps * 1000.0 / 8.0; }

int kbpsToBps(int kbps) { return static_cast<int>(kbpsToBytes(static_cast<double>(kbps))); }

}  // namespace

double UplinkShaper::Bucket::refillLocked(double now) {
    if (capacity <= 0.0) {
        tokens = 0.0;
        lastRefill = now;
        return 0.0;
    }
    if (lastRefill <= 0.0) {
        tokens = capacity;
        lastRefill = now;
        return tokens;
    }
    const double elapsed = std::max(0.0, now - lastRefill);
    tokens = std::min(capacity, tokens + ratePerSec * elapsed);
    lastRefill = now;
    return tokens;
}

void UplinkShaper::Bucket::reset(double capacityBytes, double rateBytesPerSec, double now) {
    capacity = std::max(0.0, capacityBytes);
    ratePerSec = std::max(0.0, rateBytesPerSec);
    tokens = std::min(tokens <= 0.0 && lastRefill <= 0.0 ? capacity : tokens, capacity);
    if (lastRefill <= 0.0) {
        tokens = capacity;
        lastRefill = now;
    }
}

int UplinkShaper::tierFor(double availableKbps) {
    for (int tier = 0; tier < kTierCount; ++tier) {
        if (availableKbps >= kTierLowerKbps[tier]) {
            return tier;
        }
    }
    return kTierCount - 1;
}

const char* UplinkShaper::tierName(int tier) {
    switch (tier) {
        case 0:
            return "full";      // ≥8Mbps
        case 1:
            return "high";      // 6~8Mbps
        case 2:
            return "normal";    // 4~6Mbps
        case 3:
            return "weak";      // 2~4Mbps
        default:
            return "critical";  // <2Mbps
    }
}

void UplinkShaper::updatePolicy(const CapturePolicy& policy) {
    std::lock_guard<std::mutex> guard(mutex_);
    policy_ = policy;
    hasPolicy_ = true;
    recomputeLocked(lastTick_ > 0.0 ? lastTick_ : 0.0);
}

void UplinkShaper::tick(double now) {
    std::lock_guard<std::mutex> guard(mutex_);
    lastTick_ = now;
    if (windowStart_ <= 0.0) {
        windowStart_ = now;
    }
    evaluateWindowLocked(now);
    refillLocked(now);
}

void UplinkShaper::evaluateWindowLocked(double now) const {
    if (!hasWindowSample_ || now - windowStart_ < kWindowSec) {
        return;
    }
    const double achieved = windowSeconds_ > 0.05
                                ? static_cast<double>(windowBytes_) * 8.0 / 1000.0 / windowSeconds_
                                : 0.0;
    const double target = windowBytes_ > 0
                              ? static_cast<double>(windowTargetWeight_) / static_cast<double>(windowBytes_)
                              : 0.0;
    const bool congested = target > 0.0 && achieved < kCongestionRatio * target;
    congested_ = congested;
    if (achieved <= 0.0) {
        availableKbps_ = static_cast<double>(policy_.uplinkTotalKbps) / kPoolRatio;
    } else if (congested) {
        // 拖尾：链路跑不到目标速率，取实测吞吐作为可用带宽估值
        availableKbps_ = achieved;
    } else {
        // 无拥塞：链路至少能跑满业务承载，按满额处理（否则会自己压自己）
        availableKbps_ =
            std::max(static_cast<double>(policy_.uplinkTotalKbps) / kPoolRatio, achieved);
    }

    const int desired = tierFor(availableKbps_);
    if (desired > tier_) {
        if (++lowStreak_ >= 2 && now - lastTierChange_ >= kMinTierDwellSec) {
            ++tier_;
            lastTierChange_ = now;
            lowStreak_ = 0;
        }
    } else if (desired < tier_) {
        if (now - lastTierChange_ >= kMinTierDwellSec) {
            --tier_;  // 逐级回退，每级至少停留一个窗口
            lastTierChange_ = now;
        }
        lowStreak_ = 0;
    } else {
        lowStreak_ = 0;
    }

    windowStart_ = now;
    windowBytes_ = 0;
    windowSeconds_ = 0.0;
    windowTargetWeight_ = 0.0;
    hasWindowSample_ = false;
    recomputeLocked(now);
}

void UplinkShaper::recomputeLocked(double now) const {
    const int uplink = policy_.uplinkTotalKbps > 0 ? policy_.uplinkTotalKbps : 10000;
    policyHeightPx_ = policy_.tierHeightPx();
    const double available =
        availableKbps_ > 0.0 ? availableKbps_ : static_cast<double>(uplink) / kPoolRatio;
    poolKbps_ = static_cast<int>(
        std::min(static_cast<double>(uplink), available * kPoolRatio));

    const int videoCap = policy_.videoRateLimitKbps > 0 ? policy_.videoRateLimitKbps : 5000;
    videoKbps_ = std::min(kTierVideoKbps[std::min(tier_, kTierCount - 1)], videoCap);

    const int remaining = std::max(0, poolKbps_ - videoKbps_);
    const int burstPolicy = policy_.snapshotBurstKbps > 0 ? policy_.snapshotBurstKbps : 5000;
    snapshotBurstUsedKbps_ =
        std::max(kMinKbps, std::min(burstPolicy, std::max(poolKbps_, kMinKbps)));
    // P2 均值 = 突发额度 / 5（每 5 秒一个桶），受"视频预留后剩余额度"约束，
    // 但保留 64kbps 地板：<2Mbps 时事件帧仍要能慢慢传出去。
    snapshotMeanKbps_ = std::min(burstPolicy / kSnapshotBucketSeconds, remaining);
    snapshotMeanKbps_ = std::max(kMinKbps, std::min(snapshotMeanKbps_, snapshotBurstUsedKbps_));

    const int backfillCap = policy_.backfillRateLimitKbps > 0 ? policy_.backfillRateLimitKbps : 3000;
    backfillCapKbps_ = backfillCap;
    int tierBackfill = 0;
    if (tier_ == 0) {
        tierBackfill = backfillCap;
    } else if (tier_ == 1) {
        tierBackfill = std::min(backfillCap, 1000);  // 6~8Mbps：补传降至 1Mbps
    }
    const int spare = std::max(0, remaining - snapshotMeanKbps_);
    backfillKbps_ = std::min(tierBackfill, spare);

    // 全量包实际发送速率：不放大既有 upload_rate_limit_kbps 产能（用户口径：本轮不动 700kbps）
    const int uploadLimit = policy_.rateLimitKbps > 0 ? policy_.rateLimitKbps : 700;
    backfillSendKbps_ = std::min(backfillKbps_ > 0 ? backfillKbps_ : 0, uploadLimit);

    snapshot_.reset(kbpsToBytes(snapshotBurstUsedKbps_), kbpsToBytes(snapshotMeanKbps_), now);
    backfill_.reset(kbpsToBytes(backfillSendKbps_), kbpsToBytes(backfillSendKbps_), now);
}

void UplinkShaper::refillLocked(double now) const {
    snapshot_.refillLocked(now);
    backfill_.refillLocked(now);
}

bool UplinkShaper::fullCaptureAllowed() const {
    std::lock_guard<std::mutex> guard(mutex_);
    return tier_ < 4;  // <2Mbps 只保留事件帧
}

bool UplinkShaper::sampleCaptureAllowed() const {
    std::lock_guard<std::mutex> guard(mutex_);
    return tier_ < 4;
}

int UplinkShaper::snapshotIntervalFactor() const {
    std::lock_guard<std::mutex> guard(mutex_);
    return tier_ >= 3 ? 2 : 1;  // 2~4Mbps：10 秒一张（相对策略网格翻倍）
}

int UplinkShaper::snapshotHeightPx(int policyHeight) const {
    std::lock_guard<std::mutex> guard(mutex_);
    if (tier_ >= 3) {
        return std::min(policyHeight > 0 ? policyHeight : 1080, 720);
    }
    return policyHeight > 0 ? policyHeight : 1080;
}

double UplinkShaper::snapshotWaitSeconds(long long bytes, double now) const {
    std::lock_guard<std::mutex> guard(mutex_);
    if (snapshot_.capacity <= 0.0) {
        return 3600.0;
    }
    snapshot_.refillLocked(now);
    const double required =
        std::min(static_cast<double>(std::max<long long>(0, bytes)), snapshot_.capacity);
    const double need = required - snapshot_.tokens;
    if (need <= 0.0) {
        return 0.0;
    }
    if (snapshot_.ratePerSec <= 0.0) {
        return 3600.0;
    }
    return need / snapshot_.ratePerSec;
}

void UplinkShaper::consumeSnapshot(long long bytes, double now) {
    std::lock_guard<std::mutex> guard(mutex_);
    snapshot_.refillLocked(now);
    snapshot_.tokens = std::min(snapshot_.tokens, snapshot_.capacity) -
                       static_cast<double>(std::max<long long>(0, bytes));
    if (snapshot_.tokens < 0.0) {
        snapshot_.tokens = 0.0;
    }
}

int UplinkShaper::snapshotRateBps() const {
    std::lock_guard<std::mutex> guard(mutex_);
    return kbpsToBps(snapshotBurstUsedKbps_);
}

bool UplinkShaper::backfillAdmitted() const {
    std::lock_guard<std::mutex> guard(mutex_);
    return backfillAdmittedLocked();
}

bool UplinkShaper::backfillAdmittedLocked() const {
    if (tier_ > 1) {
        return false;  // 4Mbps 以下暂停补传
    }
    if (backfillSendKbps_ <= 0) {
        return false;
    }
    const int uplink = policy_.uplinkTotalKbps > 0 ? policy_.uplinkTotalKbps : 10000;
    const int business70 = static_cast<int>(static_cast<double>(uplink) * kPoolRatio);
    return videoKbps_ + snapshotMeanKbps_ < business70;
}

double UplinkShaper::backfillWaitSeconds(long long bytes, double now) const {
    std::lock_guard<std::mutex> guard(mutex_);
    if (backfill_.capacity <= 0.0) {
        return 3600.0;
    }
    backfill_.refillLocked(now);
    const double required =
        std::min(static_cast<double>(std::max<long long>(0, bytes)), backfill_.capacity);
    const double need = required - backfill_.tokens;
    if (need <= 0.0) {
        return 0.0;
    }
    if (backfill_.ratePerSec <= 0.0) {
        return 3600.0;
    }
    return need / backfill_.ratePerSec;
}

void UplinkShaper::consumeBackfill(long long bytes, double now) {
    std::lock_guard<std::mutex> guard(mutex_);
    backfill_.refillLocked(now);
    backfill_.tokens = std::min(backfill_.tokens, backfill_.capacity) -
                       static_cast<double>(std::max<long long>(0, bytes));
    if (backfill_.tokens < 0.0) {
        backfill_.tokens = 0.0;
    }
}

void UplinkShaper::refundBackfill(long long bytes) {
    std::lock_guard<std::mutex> guard(mutex_);
    backfill_.tokens = std::min(backfill_.capacity,
                                backfill_.tokens + static_cast<double>(std::max<long long>(0, bytes)));
}

void UplinkShaper::refundSnapshot(long long bytes) {
    std::lock_guard<std::mutex> guard(mutex_);
    snapshot_.tokens = std::min(snapshot_.capacity,
                                snapshot_.tokens + static_cast<double>(std::max<long long>(0, bytes)));
}

int UplinkShaper::backfillRateBps() const {
    std::lock_guard<std::mutex> guard(mutex_);
    return kbpsToBps(backfillSendKbps_);
}

void UplinkShaper::noteTransfer(long long bytes, double seconds, int targetKbps, double now) {
    if (bytes <= 0 || seconds <= 0.05) {
        return;  // 样本太短，测速不可靠
    }
    std::lock_guard<std::mutex> guard(mutex_);
    if (windowStart_ <= 0.0) {
        windowStart_ = now;
    }
    if (hasWindowSample_ && now - windowStart_ >= kWindowSec) {
        evaluateWindowLocked(now);
    }
    windowBytes_ += bytes;
    windowSeconds_ += seconds;
    if (targetKbps > 0) {
        windowTargetWeight_ += static_cast<double>(targetKbps) * static_cast<double>(bytes);
    }
    hasWindowSample_ = true;
}

ShaperSnapshot UplinkShaper::snapshot(double now) const {
    std::lock_guard<std::mutex> guard(mutex_);
    refillLocked(now);
    ShaperSnapshot state;
    state.tier = tier_;
    state.tierName = tierName(tier_);
    state.availableKbps = static_cast<int>(availableKbps_);
    state.congested = congested_;
    state.poolKbps = poolKbps_;
    state.videoKbps = videoKbps_;
    state.snapshotBurstKbps = snapshotBurstUsedKbps_;
    state.snapshotMeanKbps = snapshotMeanKbps_;
    state.backfillKbps = backfillSendKbps_;
    state.backfillCapKbps = backfillCapKbps_;
    state.uploadLimitKbps = policy_.rateLimitKbps;
    state.backfillAllowed = backfillAdmittedLocked();
    state.fullCaptureAllowed = tier_ < 4;
    state.sampleCaptureAllowed = tier_ < 4;
    state.snapshotIntervalFactor = tier_ >= 3 ? 2 : 1;
    state.snapshotHeightPx = tier_ >= 3 ? std::min(policyHeightPx_, 720) : policyHeightPx_;
    state.snapshotTokensBytes = static_cast<long long>(snapshot_.tokens);
    state.backfillTokensBytes = static_cast<long long>(backfill_.tokens);
    return state;
}

}  // namespace capture
}  // namespace runtime
