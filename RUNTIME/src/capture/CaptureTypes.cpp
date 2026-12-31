#include "capture/CaptureTypes.h"

#include <cstdio>

namespace runtime {
namespace capture {

const char* const kKindFull = "full";
const char* const kKindEvent = "event";
const char* const kKindSample = "sample";

const char* const kSpaceFull = "snap-full";
const char* const kSpaceEvent = "snap-event";
const char* const kSpaceSample = "snap-sample";

int tierHeight(const std::string& tier) {
    if (tier == "720p") {
        return 720;
    }
    if (tier == "640p") {
        return 640;
    }
    return 1080;
}

long long tierBytes(const std::string& tier) {
    if (tier == "720p") {
        return 90LL * 1024;
    }
    if (tier == "640p") {
        return 60LL * 1024;
    }
    return 250LL * 1024;
}

std::string isoLocal(std::time_t ts) {
    std::tm tm{};
    localtime_r(&ts, &tm);
    char buf[40];
    int offsetMin = static_cast<int>(tm.tm_gmtoff / 60);
    char sign = offsetMin >= 0 ? '+' : '-';
    int absMin = offsetMin >= 0 ? offsetMin : -offsetMin;
    std::snprintf(buf, sizeof(buf), "%04d-%02d-%02dT%02d:%02d:%02d%c%02d%02d",
                  tm.tm_year + 1900, tm.tm_mon + 1, tm.tm_mday,
                  tm.tm_hour, tm.tm_min, tm.tm_sec,
                  sign, absMin / 60, absMin % 60);
    return std::string(buf);
}

std::string dateDir(std::time_t ts) {
    std::tm tm{};
    localtime_r(&ts, &tm);
    char buf[16];
    std::snprintf(buf, sizeof(buf), "%04d%02d%02d", tm.tm_year + 1900, tm.tm_mon + 1, tm.tm_mday);
    return std::string(buf);
}

std::string hhmm(std::time_t ts) {
    std::tm tm{};
    localtime_r(&ts, &tm);
    char buf[8];
    std::snprintf(buf, sizeof(buf), "%02d%02d", tm.tm_hour, tm.tm_min);
    return std::string(buf);
}

std::string frameMemberName(std::time_t slotTs) {
    std::tm tm{};
    localtime_r(&slotTs, &tm);
    char buf[24];
    std::snprintf(buf, sizeof(buf), "%04d%02d%02d%02d%02d%02d.jpg",
                  tm.tm_year + 1900, tm.tm_mon + 1, tm.tm_mday,
                  tm.tm_hour, tm.tm_min, tm.tm_sec);
    return std::string(buf);
}

std::string objectKeyForPackage(int nodeId, const std::string& deviceId, std::time_t windowEnd) {
    return std::string(kSpaceFull) + "/box" + std::to_string(nodeId) + "/" + deviceId + "/" +
           dateDir(windowEnd) + "/" + hhmm(windowEnd) + ".zip";
}

std::string manifestKeyFor(const std::string& objectKey) {
    if (objectKey.size() > 4 && objectKey.compare(objectKey.size() - 4, 4, ".zip") == 0) {
        return objectKey.substr(0, objectKey.size() - 4) + ".manifest.json";
    }
    return objectKey + ".manifest.json";
}

std::string objectKeyForImage(const std::string& space, int nodeId, const std::string& deviceId,
                              std::time_t ts, int seq) {
    std::tm tm{};
    localtime_r(&ts, &tm);
    char stamp[24];
    std::snprintf(stamp, sizeof(stamp), "%04d%02d%02d%02d%02d%02d",
                  tm.tm_year + 1900, tm.tm_mon + 1, tm.tm_mday,
                  tm.tm_hour, tm.tm_min, tm.tm_sec);
    std::string key = space + "/box" + std::to_string(nodeId) + "/" + deviceId + "/" +
                      dateDir(ts) + "/" + stamp;
    if (seq >= 0) {
        char suffix[8];
        std::snprintf(suffix, sizeof(suffix), "_%03d", seq);
        key += suffix;
    }
    return key + ".jpg";
}

std::string CameraSpec::rtspUrl(const std::string& want) const {
    if (want == "sub" && !rtspSub.empty()) {
        return rtspSub;
    }
    return rtspMain.empty() ? rtspSub : rtspMain;
}

int CapturePolicy::slot() const {
    if (slotCount <= 0) {
        return 0;
    }
    if (slotIndex >= 0) {
        return slotIndex % slotCount;
    }
    return nodeId > 0 ? (nodeId % slotCount) : 0;
}

double CapturePolicy::uploadStartOffsetSec() const {
    if (slotCount <= 0) {
        return 0.0;
    }
    return static_cast<double>(slot()) * static_cast<double>(full.uploadIntervalSec) /
           static_cast<double>(slotCount);
}

int CapturePolicy::eventSlotSecond() const {
    if (event.slotSecond >= 0) {
        return event.slotSecond % 60;
    }
    return nodeId > 0 ? (nodeId % 60) : 0;
}

int CapturePolicy::tierHeightPx() const {
    return tierHeight(full.resolutionTier);
}

long long CapturePolicy::packageLimitBytes() const {
    return static_cast<long long>(maxPackageMb) * 1024LL * 1024LL;
}

int CapturePolicy::expectedFramesPerWindow() const {
    if (full.captureIntervalSec <= 0) {
        return 0;
    }
    return full.uploadIntervalSec / full.captureIntervalSec;
}

long long CapturePolicy::estimatedPackageBytes() const {
    return static_cast<long long>(expectedFramesPerWindow()) * tierBytes(full.resolutionTier);
}

std::string validatePolicy(const CapturePolicy& policy) {
    const auto& full = policy.full;
    if (full.resolutionTier != "1080p" && full.resolutionTier != "720p" && full.resolutionTier != "640p") {
        return "resolution_tier 非法: " + full.resolutionTier;
    }
    if (full.captureIntervalSec < 1 || full.captureIntervalSec > 60) {
        return "capture_interval_sec 需在 1~60";
    }
    if (full.uploadIntervalSec < 60 || full.uploadIntervalSec > 3600 ||
        86400 % full.uploadIntervalSec != 0) {
        return "upload_interval_sec 需在 60~3600 且整除 86400";
    }
    if (full.uploadIntervalSec % full.captureIntervalSec != 0) {
        return "upload_interval_sec 必须是 capture_interval_sec 的整数倍";
    }
    if (policy.rateLimitKbps < 256 || policy.rateLimitKbps > 1024) {
        return "upload_rate_limit_kbps 需在 256~1024";
    }
    if (policy.uplinkTotalKbps < 2000 || policy.uplinkTotalKbps > 20000) {
        return "uplink_total_kbps 需在 2000~20000";
    }
    if (policy.videoRateLimitKbps < 512 || policy.videoRateLimitKbps > 20000) {
        return "video_rate_limit_kbps 需在 512~20000";
    }
    if (policy.snapshotBurstKbps < 256 || policy.snapshotBurstKbps > 20000) {
        return "snapshot_burst_kbps 需在 256~20000";
    }
    if (policy.backfillRateLimitKbps < 256 || policy.backfillRateLimitKbps > 20000) {
        return "backfill_rate_limit_kbps 需在 256~20000";
    }
    // 各队列上限是天花板，不得大于业务承载总池
    if (policy.videoRateLimitKbps > policy.uplinkTotalKbps) {
        return "video_rate_limit_kbps 不得超过 uplink_total_kbps";
    }
    if (policy.snapshotBurstKbps > policy.uplinkTotalKbps) {
        return "snapshot_burst_kbps 不得超过 uplink_total_kbps";
    }
    if (policy.backfillRateLimitKbps > policy.uplinkTotalKbps) {
        return "backfill_rate_limit_kbps 不得超过 uplink_total_kbps";
    }
    if (policy.maxPackageMb < 8 || policy.maxPackageMb > 52) {
        return "max_package_mb 需在 8~52";
    }
    if (policy.slotCount < 60 || policy.slotCount > 600) {
        return "slot_count 需在 60~600";
    }
    if (policy.jitterSec < 0 || policy.jitterSec > 5) {
        return "upload_jitter_sec 需在 0~5";
    }
    if (policy.diskQuotaGb < 5 || policy.diskQuotaGb > 80) {
        return "disk_quota_gb 需在 5~80";
    }
    if (policy.event.captureIntervalSec < 1 || policy.event.captureIntervalSec > 60) {
        return "event.capture_interval_sec 需在 1~60";
    }
    if (policy.sample.sampleIntervalSec < 60 || policy.sample.sampleIntervalSec > 3600) {
        return "sample.sample_interval_sec 需在 60~3600";
    }
    return std::string();
}

}  // namespace capture
}  // namespace runtime