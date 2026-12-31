#include "capture/SqliteSpool.h"

#include <glog/logging.h>
#include <sqlite3.h>

#include <chrono>
#include <cmath>
#include <cstdio>
#include <ctime>

namespace runtime {
namespace capture {
namespace {

double nowSeconds() {
    return std::chrono::duration<double>(
               std::chrono::system_clock::now().time_since_epoch()).count();
}

std::string isoNow() {
    std::time_t now = std::time(nullptr);
    std::tm tm{};
    localtime_r(&now, &tm);
    char buf[40];
    std::snprintf(buf, sizeof(buf), "%04d-%02d-%02dT%02d:%02d:%02d",
                  tm.tm_year + 1900, tm.tm_mon + 1, tm.tm_mday,
                  tm.tm_hour, tm.tm_min, tm.tm_sec);
    return std::string(buf);
}

const char* text(sqlite3_stmt* stmt, int index) {
    const unsigned char* value = sqlite3_column_text(stmt, index);
    return value ? reinterpret_cast<const char*>(value) : "";
}

PackageRow readPackage(sqlite3_stmt* stmt) {
    PackageRow row;
    row.id = sqlite3_column_int64(stmt, 0);
    row.kind = text(stmt, 1);
    row.nodeId = sqlite3_column_int(stmt, 2);
    row.deviceId = text(stmt, 3);
    row.objectKey = text(stmt, 4);
    row.manifestKey = text(stmt, 5);
    row.windowStart = sqlite3_column_int64(stmt, 6);
    row.windowEnd = sqlite3_column_int64(stmt, 7);
    row.localPath = text(stmt, 8);
    row.manifestPath = text(stmt, 9);
    row.bytes = sqlite3_column_int64(stmt, 10);
    row.expected = sqlite3_column_int(stmt, 11);
    row.actual = sqlite3_column_int(stmt, 12);
    row.status = text(stmt, 13);
    row.attempts = sqlite3_column_int(stmt, 14);
    row.lastError = text(stmt, 15);
    row.nextAttemptAt = sqlite3_column_double(stmt, 16);
    row.uploadMs = sqlite3_column_type(stmt, 17) == SQLITE_NULL ? -1 : sqlite3_column_int64(stmt, 17);
    return row;
}

const char* kPackageColumns =
    "id, kind, node_id, device_id, object_key, manifest_key, window_start, window_end, "
    "local_path, manifest_path, bytes, expected, actual, status, attempts, last_error, "
    "next_attempt_at, upload_ms";

class Stmt {
public:
    Stmt(sqlite3* db, const char* sql) : db_(db) {
        if (sqlite3_prepare_v2(db, sql, -1, &stmt_, nullptr) != SQLITE_OK) {
            LOG(WARNING) << "[抓拍] SQL 准备失败: " << sqlite3_errmsg(db);
        }
    }
    Stmt(sqlite3* db, const std::string& sql) : Stmt(db, sql.c_str()) {}
    ~Stmt() {
        if (stmt_) {
            sqlite3_finalize(stmt_);
        }
    }
    sqlite3_stmt* get() const { return stmt_; }
    explicit operator bool() const { return stmt_ != nullptr; }
    void reset() {
        if (stmt_) {
            sqlite3_reset(stmt_);
            sqlite3_clear_bindings(stmt_);
        }
    }

private:
    sqlite3* db_{nullptr};
    sqlite3_stmt* stmt_{nullptr};
};

}  // namespace

SqliteSpool::~SqliteSpool() {
    std::lock_guard<std::mutex> guard(mutex_);
    if (db_) {
        sqlite3_close(db_);
        db_ = nullptr;
    }
}

bool SqliteSpool::exec(const char* sql) {
    char* error = nullptr;
    if (sqlite3_exec(db_, sql, nullptr, nullptr, &error) != SQLITE_OK) {
        LOG(WARNING) << "[抓拍] SQL 执行失败: " << (error ? error : "");
        if (error) {
            sqlite3_free(error);
        }
        return false;
    }
    return true;
}

bool SqliteSpool::open(const std::string& dbPath) {
    std::lock_guard<std::mutex> guard(mutex_);
    if (db_) {
        sqlite3_close(db_);
        db_ = nullptr;
    }
    if (sqlite3_open(dbPath.c_str(), &db_) != SQLITE_OK) {
        LOG(ERROR) << "[抓拍] 打开 SQLite 失败: " << dbPath;
        db_ = nullptr;
        return false;
    }
    sqlite3_busy_timeout(db_, 5000);
    exec("PRAGMA journal_mode=WAL");
    exec("PRAGMA synchronous=NORMAL");
    initSchema();
    return true;
}

void SqliteSpool::initSchema() {
    exec("CREATE TABLE IF NOT EXISTS snap_frame("
         "device_id TEXT NOT NULL, slot_ts INTEGER NOT NULL, path TEXT NOT NULL,"
         "bytes INTEGER NOT NULL, actual_ts REAL, fetch_ms INTEGER, sha256 TEXT,"
         "created_at REAL NOT NULL, PRIMARY KEY(device_id, slot_ts))");
    exec("CREATE INDEX IF NOT EXISTS idx_snap_frame_slot ON snap_frame(slot_ts)");
    exec("CREATE TABLE IF NOT EXISTS snap_package("
         "id INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT NOT NULL, node_id INTEGER NOT NULL,"
         "device_id TEXT NOT NULL, object_key TEXT NOT NULL UNIQUE, manifest_key TEXT,"
         "window_start INTEGER, window_end INTEGER, local_path TEXT NOT NULL,"
         "manifest_path TEXT, bytes INTEGER NOT NULL DEFAULT 0,"
         "expected INTEGER NOT NULL DEFAULT 0, actual INTEGER NOT NULL DEFAULT 0,"
         "status TEXT NOT NULL DEFAULT 'pending', attempts INTEGER NOT NULL DEFAULT 0,"
         "last_error TEXT, next_attempt_at REAL NOT NULL DEFAULT 0, upload_ms INTEGER,"
         "created_at TEXT NOT NULL, updated_at TEXT NOT NULL)");
    exec("CREATE INDEX IF NOT EXISTS idx_snap_pkg_queue "
         "ON snap_package(status, next_attempt_at, window_end)");
    exec("CREATE TABLE IF NOT EXISTS agent_state(key TEXT PRIMARY KEY, value TEXT)");
}

bool SqliteSpool::recordFrame(const FrameRow& frame) {
    std::lock_guard<std::mutex> guard(mutex_);
    if (!db_) {
        return false;
    }
    Stmt stmt(db_,
              "INSERT INTO snap_frame(device_id, slot_ts, path, bytes, actual_ts, fetch_ms, "
              "sha256, created_at) VALUES(?,?,?,?,?,?,?,?)");
    if (!stmt) {
        return false;
    }
    sqlite3_bind_text(stmt.get(), 1, frame.deviceId.c_str(), -1, SQLITE_TRANSIENT);
    sqlite3_bind_int64(stmt.get(), 2, frame.slotTs);
    sqlite3_bind_text(stmt.get(), 3, frame.path.c_str(), -1, SQLITE_TRANSIENT);
    sqlite3_bind_int64(stmt.get(), 4, frame.bytes);
    sqlite3_bind_double(stmt.get(), 5, frame.actualTs);
    sqlite3_bind_int(stmt.get(), 6, frame.fetchMs);
    sqlite3_bind_text(stmt.get(), 7, frame.sha256.c_str(), -1, SQLITE_TRANSIENT);
    sqlite3_bind_double(stmt.get(), 8, nowSeconds());
    return sqlite3_step(stmt.get()) == SQLITE_DONE;
}

std::vector<FrameRow> SqliteSpool::framesBetween(const std::string& deviceId, long long startTs,
                                                 long long endTs) {
    std::lock_guard<std::mutex> guard(mutex_);
    std::vector<FrameRow> rows;
    if (!db_) {
        return rows;
    }
    Stmt stmt(db_,
              "SELECT device_id, slot_ts, path, bytes, actual_ts, fetch_ms, sha256 "
              "FROM snap_frame WHERE device_id=? AND slot_ts>=? AND slot_ts<? ORDER BY slot_ts");
    if (!stmt) {
        return rows;
    }
    sqlite3_bind_text(stmt.get(), 1, deviceId.c_str(), -1, SQLITE_TRANSIENT);
    sqlite3_bind_int64(stmt.get(), 2, startTs);
    sqlite3_bind_int64(stmt.get(), 3, endTs);
    while (sqlite3_step(stmt.get()) == SQLITE_ROW) {
        FrameRow row;
        row.deviceId = text(stmt.get(), 0);
        row.slotTs = sqlite3_column_int64(stmt.get(), 1);
        row.path = text(stmt.get(), 2);
        row.bytes = sqlite3_column_int64(stmt.get(), 3);
        row.actualTs = sqlite3_column_double(stmt.get(), 4);
        row.fetchMs = sqlite3_column_int(stmt.get(), 5);
        row.sha256 = text(stmt.get(), 6);
        rows.push_back(row);
    }
    return rows;
}

bool SqliteSpool::frameSpan(const std::string& deviceId, long long& firstTs, long long& lastTs) {
    std::lock_guard<std::mutex> guard(mutex_);
    if (!db_) {
        return false;
    }
    Stmt stmt(db_, "SELECT MIN(slot_ts), MAX(slot_ts) FROM snap_frame WHERE device_id=?");
    if (!stmt) {
        return false;
    }
    sqlite3_bind_text(stmt.get(), 1, deviceId.c_str(), -1, SQLITE_TRANSIENT);
    if (sqlite3_step(stmt.get()) != SQLITE_ROW || sqlite3_column_type(stmt.get(), 0) == SQLITE_NULL) {
        return false;
    }
    firstTs = sqlite3_column_int64(stmt.get(), 0);
    lastTs = sqlite3_column_int64(stmt.get(), 1);
    return true;
}

void SqliteSpool::deleteFramesBetween(const std::string& deviceId, long long startTs, long long endTs) {
    std::lock_guard<std::mutex> guard(mutex_);
    if (!db_) {
        return;
    }
    Stmt stmt(db_, "DELETE FROM snap_frame WHERE device_id=? AND slot_ts>=? AND slot_ts<?");
    if (!stmt) {
        return;
    }
    sqlite3_bind_text(stmt.get(), 1, deviceId.c_str(), -1, SQLITE_TRANSIENT);
    sqlite3_bind_int64(stmt.get(), 2, startTs);
    sqlite3_bind_int64(stmt.get(), 3, endTs);
    sqlite3_step(stmt.get());
}

int SqliteSpool::pruneFrames(long long beforeTs) {
    std::lock_guard<std::mutex> guard(mutex_);
    if (!db_) {
        return 0;
    }
    Stmt stmt(db_, "DELETE FROM snap_frame WHERE slot_ts < ?");
    if (!stmt) {
        return 0;
    }
    sqlite3_bind_int64(stmt.get(), 1, beforeTs);
    if (sqlite3_step(stmt.get()) != SQLITE_DONE) {
        return 0;
    }
    return sqlite3_changes(db_);
}

bool SqliteSpool::enqueue(const PackageRow& package) {
    std::lock_guard<std::mutex> guard(mutex_);
    if (!db_) {
        return false;
    }
    Stmt stmt(db_,
              "INSERT INTO snap_package(kind, node_id, device_id, object_key, manifest_key, "
              "window_start, window_end, local_path, manifest_path, bytes, expected, actual, "
              "status, created_at, updated_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,'pending',?,?)");
    if (!stmt) {
        return false;
    }
    const std::string now = isoNow();
    sqlite3_bind_text(stmt.get(), 1, package.kind.c_str(), -1, SQLITE_TRANSIENT);
    sqlite3_bind_int(stmt.get(), 2, package.nodeId);
    sqlite3_bind_text(stmt.get(), 3, package.deviceId.c_str(), -1, SQLITE_TRANSIENT);
    sqlite3_bind_text(stmt.get(), 4, package.objectKey.c_str(), -1, SQLITE_TRANSIENT);
    sqlite3_bind_text(stmt.get(), 5, package.manifestKey.c_str(), -1, SQLITE_TRANSIENT);
    sqlite3_bind_int64(stmt.get(), 6, package.windowStart);
    sqlite3_bind_int64(stmt.get(), 7, package.windowEnd);
    sqlite3_bind_text(stmt.get(), 8, package.localPath.c_str(), -1, SQLITE_TRANSIENT);
    sqlite3_bind_text(stmt.get(), 9, package.manifestPath.c_str(), -1, SQLITE_TRANSIENT);
    sqlite3_bind_int64(stmt.get(), 10, package.bytes);
    sqlite3_bind_int(stmt.get(), 11, package.expected);
    sqlite3_bind_int(stmt.get(), 12, package.actual);
    sqlite3_bind_text(stmt.get(), 13, now.c_str(), -1, SQLITE_TRANSIENT);
    sqlite3_bind_text(stmt.get(), 14, now.c_str(), -1, SQLITE_TRANSIENT);
    int rc = sqlite3_step(stmt.get());
    if (rc == SQLITE_CONSTRAINT) {
        return false;
    }
    return rc == SQLITE_DONE;
}

bool SqliteSpool::hasPackage(const std::string& objectKey) {
    std::lock_guard<std::mutex> guard(mutex_);
    if (!db_) {
        return false;
    }
    Stmt stmt(db_, "SELECT 1 FROM snap_package WHERE object_key=?");
    if (!stmt) {
        return false;
    }
    sqlite3_bind_text(stmt.get(), 1, objectKey.c_str(), -1, SQLITE_TRANSIENT);
    return sqlite3_step(stmt.get()) == SQLITE_ROW;
}

bool SqliteSpool::nextUpload(PackageRow& out) {
    std::lock_guard<std::mutex> guard(mutex_);
    if (!db_) {
        return false;
    }
    // 事件/抽样抢占；同类按窗口“最新优先”（证据价值随新鲜度衰减）
    Stmt stmt(db_,
              std::string("SELECT ") + kPackageColumns +
              " FROM snap_package WHERE status='pending' AND next_attempt_at<=? "
              "ORDER BY CASE kind WHEN 'event' THEN 0 WHEN 'sample' THEN 1 ELSE 2 END, "
              "window_end DESC, id DESC LIMIT 1");
    if (!stmt) {
        return false;
    }
    sqlite3_bind_double(stmt.get(), 1, nowSeconds());
    if (sqlite3_step(stmt.get()) != SQLITE_ROW) {
        return false;
    }
    out = readPackage(stmt.get());
    return true;
}

bool SqliteSpool::hasPendingHighPriority() {
    std::lock_guard<std::mutex> guard(mutex_);
    if (!db_) {
        return false;
    }
    Stmt stmt(db_,
              "SELECT COUNT(*) FROM snap_package WHERE status IN ('pending','uploading') "
              "AND kind IN ('event','sample')");
    if (!stmt) {
        return false;
    }
    return sqlite3_step(stmt.get()) == SQLITE_ROW && sqlite3_column_int64(stmt.get(), 0) > 0;
}

void SqliteSpool::markStatus(long long id, const std::string& status, const std::string& error,
                             double retryAtSeconds, long long uploadMs) {
    std::lock_guard<std::mutex> guard(mutex_);
    if (!db_) {
        return;
    }
    Stmt stmt(db_,
              "UPDATE snap_package SET status=?, last_error=?, next_attempt_at=?, upload_ms=?, "
              "updated_at=? WHERE id=?");
    if (!stmt) {
        return;
    }
    sqlite3_bind_text(stmt.get(), 1, status.c_str(), -1, SQLITE_TRANSIENT);
    if (error.empty()) {
        sqlite3_bind_null(stmt.get(), 2);
    } else {
        sqlite3_bind_text(stmt.get(), 2, error.c_str(), -1, SQLITE_TRANSIENT);
    }
    sqlite3_bind_double(stmt.get(), 3, retryAtSeconds);
    if (uploadMs < 0) {
        sqlite3_bind_null(stmt.get(), 4);
    } else {
        sqlite3_bind_int64(stmt.get(), 4, uploadMs);
    }
    const std::string now = isoNow();
    sqlite3_bind_text(stmt.get(), 5, now.c_str(), -1, SQLITE_TRANSIENT);
    sqlite3_bind_int64(stmt.get(), 6, id);
    sqlite3_step(stmt.get());
}

double SqliteSpool::markFailed(long long id, const std::string& error) {
    std::lock_guard<std::mutex> guard(mutex_);
    if (!db_) {
        return nowSeconds() + 30;
    }
    Stmt query(db_, "SELECT attempts FROM snap_package WHERE id=?");
    if (!query) {
        return nowSeconds() + 30;
    }
    sqlite3_bind_int64(query.get(), 1, id);
    int attempts = 1;
    if (sqlite3_step(query.get()) == SQLITE_ROW) {
        attempts = sqlite3_column_int(query.get(), 0) + 1;
    }
    int exponent = attempts > 8 ? 8 : (attempts < 1 ? 1 : attempts);
    double delay = std::pow(2.0, exponent);
    if (delay > 300.0) {
        delay = 300.0;
    }
    double retryAt = nowSeconds() + delay;
    Stmt stmt(db_,
              "UPDATE snap_package SET status='failed', attempts=attempts+1, last_error=?, "
              "next_attempt_at=?, updated_at=? WHERE id=?");
    if (!stmt) {
        return retryAt;
    }
    sqlite3_bind_text(stmt.get(), 1, error.c_str(), -1, SQLITE_TRANSIENT);
    sqlite3_bind_double(stmt.get(), 2, retryAt);
    const std::string now = isoNow();
    sqlite3_bind_text(stmt.get(), 3, now.c_str(), -1, SQLITE_TRANSIENT);
    sqlite3_bind_int64(stmt.get(), 4, id);
    sqlite3_step(stmt.get());
    return retryAt;
}

std::vector<PackageRow> SqliteSpool::failCandidates() {
    std::lock_guard<std::mutex> guard(mutex_);
    std::vector<PackageRow> rows;
    if (!db_) {
        return rows;
    }
    Stmt stmt(db_,
              std::string("SELECT ") + kPackageColumns +
              " FROM snap_package WHERE status='failed' AND next_attempt_at<=? "
              "ORDER BY window_end DESC LIMIT 20");
    if (!stmt) {
        return rows;
    }
    sqlite3_bind_double(stmt.get(), 1, nowSeconds());
    while (sqlite3_step(stmt.get()) == SQLITE_ROW) {
        rows.push_back(readPackage(stmt.get()));
    }
    return rows;
}

void SqliteSpool::reviveFailed(long long id) {
    std::lock_guard<std::mutex> guard(mutex_);
    if (!db_) {
        return;
    }
    Stmt stmt(db_, "UPDATE snap_package SET status='pending', updated_at=? WHERE id=?");
    if (!stmt) {
        return;
    }
    const std::string now = isoNow();
    sqlite3_bind_text(stmt.get(), 1, now.c_str(), -1, SQLITE_TRANSIENT);
    sqlite3_bind_int64(stmt.get(), 2, id);
    sqlite3_step(stmt.get());
}

int SqliteSpool::resetUploading() {
    // 进程异常退出会把行留在 uploading，而 nextUpload 只取 pending：
    // 这些行既不会被重试也不会被过期清理，会永久计入补传积压，启动时统一恢复为 pending。
    std::lock_guard<std::mutex> guard(mutex_);
    if (!db_) {
        return 0;
    }
    Stmt stmt(db_,
              "UPDATE snap_package SET status='pending', next_attempt_at=0, updated_at=? "
              "WHERE status='uploading'");
    if (!stmt) {
        return 0;
    }
    const std::string now = isoNow();
    sqlite3_bind_text(stmt.get(), 1, now.c_str(), -1, SQLITE_TRANSIENT);
    if (sqlite3_step(stmt.get()) != SQLITE_DONE) {
        return 0;
    }
    return sqlite3_changes(db_);
}

std::vector<PackageRow> SqliteSpool::expiredPackages(long long cutoffTs, const std::string& kind) {
    std::lock_guard<std::mutex> guard(mutex_);
    std::vector<PackageRow> rows;
    if (!db_) {
        return rows;
    }
    Stmt stmt(db_,
              std::string("SELECT ") + kPackageColumns +
              " FROM snap_package WHERE status IN ('pending','failed') AND window_end IS NOT NULL "
              "AND window_end < ? AND kind=?");
    if (!stmt) {
        return rows;
    }
    sqlite3_bind_int64(stmt.get(), 1, cutoffTs);
    sqlite3_bind_text(stmt.get(), 2, kind.c_str(), -1, SQLITE_TRANSIENT);
    while (sqlite3_step(stmt.get()) == SQLITE_ROW) {
        rows.push_back(readPackage(stmt.get()));
    }
    return rows;
}

bool SqliteSpool::oldestPending(const std::string& kind, PackageRow& out) {
    std::lock_guard<std::mutex> guard(mutex_);
    if (!db_) {
        return false;
    }
    Stmt stmt(db_,
              std::string("SELECT ") + kPackageColumns +
              " FROM snap_package WHERE status IN ('pending','failed') AND kind=? "
              "ORDER BY window_end ASC, id ASC LIMIT 1");
    if (!stmt) {
        return false;
    }
    sqlite3_bind_text(stmt.get(), 1, kind.c_str(), -1, SQLITE_TRANSIENT);
    if (sqlite3_step(stmt.get()) != SQLITE_ROW) {
        return false;
    }
    out = readPackage(stmt.get());
    return true;
}

long long SqliteSpool::queuedBytes() {
    std::lock_guard<std::mutex> guard(mutex_);
    if (!db_) {
        return 0;
    }
    Stmt stmt(db_,
              "SELECT COALESCE(SUM(bytes),0) FROM snap_package "
              "WHERE status IN ('pending','uploading','failed')");
    if (!stmt) {
        return 0;
    }
    return sqlite3_step(stmt.get()) == SQLITE_ROW ? sqlite3_column_int64(stmt.get(), 0) : 0;
}

long long SqliteSpool::recentUploadMs() {
    std::lock_guard<std::mutex> guard(mutex_);
    if (!db_) {
        return -1;
    }
    Stmt stmt(db_,
              "SELECT upload_ms FROM snap_package WHERE status='sent' AND upload_ms IS NOT NULL "
              "ORDER BY id DESC LIMIT 1");
    if (!stmt) {
        return -1;
    }
    if (sqlite3_step(stmt.get()) != SQLITE_ROW) {
        return -1;
    }
    return sqlite3_column_int64(stmt.get(), 0);
}

std::string SqliteSpool::stateGet(const std::string& key) {
    std::lock_guard<std::mutex> guard(mutex_);
    if (!db_) {
        return std::string();
    }
    Stmt stmt(db_, "SELECT value FROM agent_state WHERE key=?");
    if (!stmt) {
        return std::string();
    }
    sqlite3_bind_text(stmt.get(), 1, key.c_str(), -1, SQLITE_TRANSIENT);
    if (sqlite3_step(stmt.get()) != SQLITE_ROW) {
        return std::string();
    }
    return std::string(text(stmt.get(), 0));
}

void SqliteSpool::stateSet(const std::string& key, const std::string& value) {
    std::lock_guard<std::mutex> guard(mutex_);
    if (!db_) {
        return;
    }
    Stmt stmt(db_,
              "INSERT INTO agent_state(key, value) VALUES(?,?) "
              "ON CONFLICT(key) DO UPDATE SET value=excluded.value");
    if (!stmt) {
        return;
    }
    sqlite3_bind_text(stmt.get(), 1, key.c_str(), -1, SQLITE_TRANSIENT);
    sqlite3_bind_text(stmt.get(), 2, value.c_str(), -1, SQLITE_TRANSIENT);
    sqlite3_step(stmt.get());
}

}  // namespace capture
}  // namespace runtime