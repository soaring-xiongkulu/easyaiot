#ifndef RUNTIME_CAPTURE_CAPTURE_TYPES_H
#define RUNTIME_CAPTURE_CAPTURE_TYPES_H

#include <ctime>
#include <string>
#include <vector>

namespace runtime {
namespace capture {

// 三类帧
extern const char* const kKindFull;
extern const char* const kKindEvent;
extern const char* const kKindSample;

// 对象空间（桶/前缀）
extern const char* const kSpaceFull;
extern const char* const kSpaceEvent;
extern const char* const kSpaceSample;

int tierHeight(const std::string& tier);
long long tierBytes(const std::string& tier);

std::string isoLocal(std::time_t ts);
std::string dateDir(std::time_t ts);
std::string hhmm(std::time_t ts);
std::string frameMemberName(std::time_t slotTs);

std::string objectKeyForPackage(int nodeId, const std::string& deviceId, std::time_t windowEnd);
std::string manifestKeyFor(const std::string& objectKey);
std::string objectKeyForImage(const std::string& space, int nodeId, const std::string& deviceId,
                              std::time_t ts, int seq = -1);

struct CameraSpec {
    std::string deviceId;
    std::string deviceName;
    std::string rtspMain;
    std::string rtspSub;
    bool onvif{false};

    std::string rtspUrl(const std::string& want) const;
};

struct FullPolicy {
    bool enabled{true};
    int captureIntervalSec{10};
    int uploadIntervalSec{600};
    int retentionDays{3};
    std::string stream{"main"};  // main | sub（非 ONVIF 无 snapshot）
    std::string resolutionTier{"1080p"};
};

struct EventPolicy {
    bool enabled{true};
    int captureIntervalSec{5};
    int retentionDays{4};
    std::string stream{"main"};
    int slotSecond{-1};  // <0 → node_id % 60
};

struct SamplePolicy {
    bool enabled{true};
    int sampleIntervalSec{300};
    int retentionDays{5};
    std::string stream{"main"};
};

struct CapturePolicy {
    int version{0};
    int nodeId{0};
    int slotIndex{-1};   // <0 → node_id % slotCount
    int slotCount{100};
    int jitterSec{1};
    int rateLimitKbps{700};
    // 业务承载 10Mbps 的分层整形额度（P1 视频 / P2 抓拍突发 / P3 断网补传），
    // 各上限是天花板、不叠加；总池 = min(uplinkTotalKbps, 实测可用 × 0.7)。
    int uplinkTotalKbps{10000};
    int videoRateLimitKbps{5000};
    int snapshotBurstKbps{5000};
    int backfillRateLimitKbps{3000};
    int maxPackageMb{52};
    int diskQuotaGb{20};
    std::string overflowPolicy{"drop_oldest"};
    FullPolicy full;
    EventPolicy event;
    SamplePolicy sample;
    std::vector<CameraSpec> cameras;

    int slot() const;
    double uploadStartOffsetSec() const;
    int eventSlotSecond() const;
    int tierHeightPx() const;
    long long packageLimitBytes() const;
    int expectedFramesPerWindow() const;
    long long estimatedPackageBytes() const;
};

// 校验失败返回非空字符串（错误信息）；ok 时返回空串
std::string validatePolicy(const CapturePolicy& policy);

}  // namespace capture
}  // namespace runtime

#endif  // RUNTIME_CAPTURE_CAPTURE_TYPES_H