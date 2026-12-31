#ifndef RUNTIME_CAPTURE_SQLITE_SPOOL_H
#define RUNTIME_CAPTURE_SQLITE_SPOOL_H

#include <mutex>
#include <string>
#include <vector>

struct sqlite3;

namespace runtime {
namespace capture {

struct FrameRow {
    std::string deviceId;
    long long slotTs{0};
    std::string path;
    long long bytes{0};
    double actualTs{0};
    int fetchMs{0};
    std::string sha256;
};

struct PackageRow {
    long long id{0};
    std::string kind;
    int nodeId{0};
    std::string deviceId;
    std::string objectKey;
    std::string manifestKey;
    long long windowStart{0};
    long long windowEnd{0};
    std::string localPath;
    std::string manifestPath;
    long long bytes{0};
    int expected{0};
    int actual{0};
    std::string status;
    int attempts{0};
    std::string lastError;
    double nextAttemptAt{0};
    long long uploadMs{-1};
};

/**
 * 盒子本地缓冲（SQLite WAL）：
 * - snap_frame 只保存“待打包”的短期帧索引，打包完成即删；
 * - snap_package 是唯一的持久化上传队列，断网/重启后按行重试（包级续传）。
 * 表结构与 Python 版 SENTINEL/snap_capture/store.py 完全一致，便于双载体互换。
 */
class SqliteSpool {
public:
    ~SqliteSpool();

    bool open(const std::string& dbPath);

    bool recordFrame(const FrameRow& frame);
    std::vector<FrameRow> framesBetween(const std::string& deviceId, long long startTs, long long endTs);
    bool frameSpan(const std::string& deviceId, long long& firstTs, long long& lastTs);
    void deleteFramesBetween(const std::string& deviceId, long long startTs, long long endTs);
    int pruneFrames(long long beforeTs);

    bool enqueue(const PackageRow& package);
    bool hasPackage(const std::string& objectKey);
    bool nextUpload(PackageRow& out);
    bool hasPendingHighPriority();
    void markStatus(long long id, const std::string& status, const std::string& error,
                    double retryAtSeconds, long long uploadMs);
    double markFailed(long long id, const std::string& error);
    std::vector<PackageRow> failCandidates();
    void reviveFailed(long long id);
    int resetUploading();
    std::vector<PackageRow> expiredPackages(long long cutoffTs, const std::string& kind);
    bool oldestPending(const std::string& kind, PackageRow& out);
    long long queuedBytes();
    long long recentUploadMs();

    std::string stateGet(const std::string& key);
    void stateSet(const std::string& key, const std::string& value);

private:
    bool exec(const char* sql);
    void initSchema();

    sqlite3* db_{nullptr};
    std::mutex mutex_;
};

}  // namespace capture
}  // namespace runtime

#endif  // RUNTIME_CAPTURE_SQLITE_SPOOL_H