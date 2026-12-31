#include "capture/CaptureAgent.h"

#include <glog/logging.h>
#include <json/json.h>
#include <sys/stat.h>
#include <sys/types.h>
#include <sys/wait.h>
#include <unistd.h>

#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <functional>
#include <memory>
#include <sstream>

#include "capture/Sha256.h"
#include "capture/ZipStore.h"

namespace runtime {
namespace capture {
namespace {

double nowSeconds() {
    return std::chrono::duration<double>(
               std::chrono::system_clock::now().time_since_epoch()).count();
}

void ensureDir(const std::string& path) {
    if (path.empty()) {
        return;
    }
    std::string current;
    for (size_t i = 0; i < path.size(); ++i) {
        current.push_back(path[i]);
        if (path[i] == '/' || i + 1 == path.size()) {
            if (current != "/" && !current.empty()) {
                ::mkdir(current.c_str(), 0755);
            }
        }
    }
}

bool fileExists(const std::string& path) {
    struct stat info;
    return ::stat(path.c_str(), &info) == 0 && S_ISREG(info.st_mode);
}

long long fileSize(const std::string& path) {
    struct stat info;
    if (::stat(path.c_str(), &info) != 0) {
        return 0;
    }
    return static_cast<long long>(info.st_size);
}

void removeFile(const std::string& path) {
    if (!path.empty()) {
        ::remove(path.c_str());
    }
}

bool isJpeg(const std::string& path) {
    FILE* fp = std::fopen(path.c_str(), "rb");
    if (!fp) {
        return false;
    }
    unsigned char magic[2] = {0, 0};
    size_t read = std::fread(magic, 1, 2, fp);
    std::fclose(fp);
    return read == 2 && magic[0] == 0xFF && magic[1] == 0xD8;
}

int runProcess(const std::vector<std::string>& argv) {
    if (argv.empty()) {
        return -1;
    }
    pid_t pid = ::fork();
    if (pid < 0) {
        return -1;
    }
    if (pid == 0) {
        std::vector<char*> args;
        args.reserve(argv.size() + 1);
        for (const auto& item : argv) {
            args.push_back(const_cast<char*>(item.c_str()));
        }
        args.push_back(nullptr);
        ::execvp(args[0], args.data());
        ::_exit(127);
    }
    int status = 0;
    if (::waitpid(pid, &status, 0) < 0) {
        return -1;
    }
    if (WIFEXITED(status)) {
        return WEXITSTATUS(status);
    }
    return -1;
}

std::string directoryOf(const std::string& path) {
    size_t pos = path.find_last_of('/');
    return pos == std::string::npos ? std::string() : path.substr(0, pos);
}

double jitterFor(long long windowEnd, int jitterSec) {
    if (jitterSec <= 0) {
        return 0.0;
    }
    unsigned long long hashed = static_cast<unsigned long long>(windowEnd) * 2654435761ULL;
    double fraction = static_cast<double>(hashed % 1000ULL) / 1000.0;
    return fraction * static_cast<double>(jitterSec);
}

const char* contentTypeFor(const std::string& path) {
    if (path.size() > 4 && path.compare(path.size() - 4, 4, ".zip") == 0) {
        return "application/zip";
    }
    if (path.size() > 5 && path.compare(path.size() - 5, 5, ".json") == 0) {
        return "application/json";
    }
    return "image/jpeg";
}

bool writeTextFile(const std::string& path, const std::string& content) {
    const std::string tmp = path + ".tmp";
    {
        std::ofstream out(tmp, std::ios::binary | std::ios::trunc);
        if (!out) {
            return false;
        }
        out.write(content.data(), static_cast<std::streamsize>(content.size()));
        if (!out) {
            return false;
        }
    }
    return std::rename(tmp.c_str(), path.c_str()) == 0;
}

Json::Value policyToJson(const CapturePolicy& policy) {
    Json::Value root(Json::objectValue);
    root["policy_version"] = policy.version;
    root["node_id"] = policy.nodeId;
    root["slot_index"] = policy.slotIndex;
    root["slot_count"] = policy.slotCount;
    root["upload_jitter_sec"] = policy.jitterSec;
    root["upload_rate_limit_kbps"] = policy.rateLimitKbps;
    root["uplink_total_kbps"] = policy.uplinkTotalKbps;
    root["video_rate_limit_kbps"] = policy.videoRateLimitKbps;
    root["snapshot_burst_kbps"] = policy.snapshotBurstKbps;
    root["backfill_rate_limit_kbps"] = policy.backfillRateLimitKbps;
    root["max_package_mb"] = policy.maxPackageMb;
    root["disk_quota_gb"] = policy.diskQuotaGb;
    root["overflow_policy"] = policy.overflowPolicy;

    Json::Value full(Json::objectValue);
    full["enabled"] = policy.full.enabled;
    full["capture_interval_sec"] = policy.full.captureIntervalSec;
    full["upload_interval_sec"] = policy.full.uploadIntervalSec;
    full["retention_days"] = policy.full.retentionDays;
    full["stream"] = policy.full.stream;
    full["resolution_tier"] = policy.full.resolutionTier;
    root["full"] = full;

    Json::Value event(Json::objectValue);
    event["enabled"] = policy.event.enabled;
    event["capture_interval_sec"] = policy.event.captureIntervalSec;
    event["retention_days"] = policy.event.retentionDays;
    event["stream"] = policy.event.stream;
    event["slot_second"] = policy.event.slotSecond;
    root["event"] = event;

    Json::Value sample(Json::objectValue);
    sample["enabled"] = policy.sample.enabled;
    sample["sample_interval_sec"] = policy.sample.sampleIntervalSec;
    sample["retention_days"] = policy.sample.retentionDays;
    sample["stream"] = policy.sample.stream;
    root["sample"] = sample;

    Json::Value cameras(Json::arrayValue);
    for (const auto& camera : policy.cameras) {
        Json::Value item(Json::objectValue);
        item["device_id"] = camera.deviceId;
        item["device_name"] = camera.deviceName;
        item["onvif"] = camera.onvif;
        item["rtsp_main"] = camera.rtspMain;
        item["rtsp_sub"] = camera.rtspSub;
        cameras.append(item);
    }
    root["cameras"] = cameras;
    return root;
}

}  // namespace

CaptureAgent::CaptureAgent(const Config& config)
    : apiBase_(config.captureApiBase.empty() ? "http://127.0.0.1:6000/video" : config.captureApiBase),
      token_(config.captureToken),
      root_(config.captureRoot.empty() ? "/var/lib/easyaiot/snap-capture" : config.captureRoot),
      ffmpegBin_(config.captureFfmpegBin.empty() ? "ffmpeg" : config.captureFfmpegBin),
      policyPollSec_(config.capturePolicyPollSec > 0 ? config.capturePolicyPollSec : 60),
      eventPollSec_(config.captureEventPollSec > 0 ? config.captureEventPollSec : 5),
      tickMs_(config.captureTickMs > 0 ? config.captureTickMs : 500),
      client_(apiBase_, 0, token_) {
    nodeId_ = std::atoi(config.computeNodeId.c_str());
    if (nodeId_ <= 0) {
        const char* env = std::getenv("COMPUTE_NODE_ID");
        if (!env) {
            env = std::getenv("NODE_ID");
        }
        nodeId_ = env ? std::atoi(env) : 0;
    }
    client_ = PolicyClient(apiBase_, nodeId_, token_);
    ensureDir(root_ + "/frames");
    ensureDir(root_ + "/queue");
    ensureDir(root_ + "/state");
    if (!spool_.open(root_ + "/state/snap-capture.db")) {
        LOG(ERROR) << "[抓拍] 本地缓冲打开失败，采集不可用: " << root_ << "/state/snap-capture.db";
    }
    loadCachedPolicy();
}

void CaptureAgent::saveCachedPolicy(const CapturePolicy& policy) const {
    const std::string path = root_ + "/state/policy.json";
    Json::StreamWriterBuilder builder;
    builder["indentation"] = "  ";
    if (!writeTextFile(path, Json::writeString(builder, policyToJson(policy)))) {
        LOG(WARNING) << "[抓拍] 策略缓存写入失败: " << path;
    }
}

void CaptureAgent::loadCachedPolicy() {
    const std::string path = root_ + "/state/policy.json";
    std::ifstream input(path, std::ios::binary);
    if (!input) {
        LOG(WARNING) << "[抓拍] 本地无策略缓存，等待云端下发: " << path;
        return;
    }
    std::stringstream buffer;
    buffer << input.rdbuf();
    const std::string content = buffer.str();
    Json::CharReaderBuilder builder;
    Json::Value root;
    std::string errs;
    std::unique_ptr<Json::CharReader> reader(builder.newCharReader());
    if (!reader->parse(content.data(), content.data() + content.size(), &root, &errs)) {
        LOG(WARNING) << "[抓拍] 策略缓存解析失败: " << errs;
        return;
    }
    CapturePolicy cached;
    std::string error;
    if (!PolicyClient::parsePolicyJson(root, cached, error)) {
        LOG(WARNING) << "[抓拍] 策略缓存不可用: " << error;
        return;
    }
    if (cached.nodeId > 0 && cached.nodeId != nodeId_) {
        LOG(WARNING) << "[抓拍] 策略缓存节点不一致，忽略缓存";
        return;
    }
    LOG(INFO) << "[抓拍] 已加载本地策略缓存 version=" << cached.version;
    applyPolicy(cached);
}

CaptureAgent::~CaptureAgent() {
    stop();
    join();
}

void CaptureAgent::start() {
    if (running_.exchange(true)) {
        return;
    }
    if (nodeId_ <= 0) {
        LOG(ERROR) << "[抓拍] 缺少节点编号（compute_node_id / COMPUTE_NODE_ID），采集不启动";
        running_.store(false);
        return;
    }
    LOG(INFO) << "[抓拍] capture-agent 启动 node=" << nodeId_ << " root=" << root_
              << " api=" << apiBase_;
    // 上次进程被杀时残留的 uploading 行恢复为 pending，否则永久卡在补传积压里
    const int resumed = spool_.resetUploading();
    if (resumed > 0) {
        LOG(INFO) << "[抓拍] 恢复上次中断的上传任务 " << resumed << " 个";
    }
    policyThread_ = std::thread(&CaptureAgent::policyLoop, this);
    captureThread_ = std::thread(&CaptureAgent::captureLoop, this);
    packThread_ = std::thread(&CaptureAgent::packLoop, this);
    sendThread_ = std::thread(&CaptureAgent::sendLoop, this);
}

void CaptureAgent::stop() {
    running_.store(false);
}

void CaptureAgent::join() {
    for (auto* thread : {&policyThread_, &captureThread_, &packThread_, &sendThread_}) {
        if (thread->joinable()) {
            thread->join();
        }
    }
}

CapturePolicy CaptureAgent::policy() const {
    std::lock_guard<std::mutex> guard(policyMutex_);
    return policy_;
}

void CaptureAgent::applyPolicy(const CapturePolicy& policy) {
    {
        std::lock_guard<std::mutex> guard(policyMutex_);
        policy_ = policy;
        hasPolicy_ = true;
    }
    lastPolicyTs_ = nowSeconds();
    policyError_.clear();
    saveCachedPolicy(policy);
    shaper_.updatePolicy(policy);
    LOG(INFO) << "[抓拍] 策略已更新 version=" << policy.version
              << " cameras=" << policy.cameras.size()
              << " tier=" << policy.full.resolutionTier
              << " interval=" << policy.full.captureIntervalSec << "s"
              << " uplink=" << policy.uplinkTotalKbps << "kbps";
}

void CaptureAgent::policyLoop() {
    while (running_.load()) {
        refreshPolicy();
        refreshEvents();
        for (int i = 0; i < policyPollSec_ * 10 && running_.load(); ++i) {
            std::this_thread::sleep_for(std::chrono::milliseconds(100));
        }
    }
}

void CaptureAgent::refreshPolicy() {
    CapturePolicy fetched;
    std::string error;
    if (!client_.fetchPolicy(fetched, error)) {
        policyError_ = error;
        LOG(WARNING) << "[抓拍] 拉取策略失败，沿用缓存: " << error;
        return;
    }
    CapturePolicy current = policy();
    if (hasPolicy_ && fetched.version == current.version) {
        lastPolicyTs_ = nowSeconds();
        return;
    }
    applyPolicy(fetched);
}

void CaptureAgent::refreshEvents() {
    CapturePolicy current = policy();
    if (!hasPolicy_ || !current.event.enabled) {
        return;
    }
    std::vector<std::string> deviceIds;
    std::string error;
    if (!client_.fetchActiveEvents(deviceIds, error)) {
        LOG(INFO) << "[抓拍] 事件窗口轮询失败: " << error;
        return;
    }
    const double now = nowSeconds();
    std::lock_guard<std::mutex> guard(stateMutex_);
    for (const auto& deviceId : deviceIds) {
        eventDeadline_[deviceId] = now + current.event.captureIntervalSec * 1.5;
    }
}

void CaptureAgent::captureLoop() {
    const int captureEventPollTicks = 1;
    double lastStatusDump = 0.0;
    while (running_.load()) {
        CapturePolicy current = policy();
        if (!hasPolicy_) {
            std::this_thread::sleep_for(std::chrono::milliseconds(500));
            continue;
        }
        const double now = nowSeconds();
        // 带宽整形状态落盘（10 秒一次）：放在采集线程，避免全量包长上传期间状态停更
        if (now - lastStatusDump > 10.0) {
            dumpStatusFile();
            lastStatusDump = now;
        }
        size_t index = 0;
        for (const auto& camera : current.cameras) {
            if (camera.onvif) {
                continue;  // ONVIF 由 SENTINEL 的 Python capture-agent 负责
            }
            tryCaptureFull(current, camera, index, now);
            tryCaptureSample(current, camera, now);
            tryCaptureEvent(current, camera, now);
            ++index;
        }
        (void)captureEventPollTicks;
        std::this_thread::sleep_for(std::chrono::milliseconds(tickMs_));
    }
}

std::string CaptureAgent::framePath(const std::string& kind, const std::string& deviceId,
                                    std::time_t ts) const {
    const std::string dir = root_ + "/frames/" + kind + "/" + deviceId + "/" + dateDir(ts);
    ensureDir(dir);
    std::tm tm{};
    localtime_r(&ts, &tm);
    char stamp[24];
    std::snprintf(stamp, sizeof(stamp), "%04d%02d%02d%02d%02d%02d",
                  tm.tm_year + 1900, tm.tm_mon + 1, tm.tm_mday,
                  tm.tm_hour, tm.tm_min, tm.tm_sec);
    return dir + "/" + stamp + ".jpg";
}

bool CaptureAgent::captureFrame(const CameraSpec& camera, const std::string& stream, int heightPx,
                                const std::string& outPath, std::string& error) {
    const std::string url = camera.rtspUrl(stream);
    if (url.empty()) {
        error = "设备未配置 RTSP 地址";
        return false;
    }
    ensureDir(directoryOf(outPath));
    char filterExpr[96];
    std::snprintf(filterExpr, sizeof(filterExpr),
                  "scale=-2:%d:force_original_aspect_ratio=decrease", heightPx);
    std::vector<std::string> argv = {
        ffmpegBin_, "-nostdin", "-loglevel", "error", "-y",
        "-rtsp_transport", "tcp", "-i", url,
        "-frames:v", "1", "-vf", filterExpr, "-q:v", "3", outPath,
    };
    int code = runProcess(argv);
    if (code != 0) {
        error = "ffmpeg 取帧失败 code=" + std::to_string(code);
        removeFile(outPath);
        return false;
    }
    if (!fileExists(outPath) || fileSize(outPath) <= 0 || !isJpeg(outPath)) {
        error = "取帧结果不是有效 JPEG";
        removeFile(outPath);
        return false;
    }
    return true;
}

void CaptureAgent::recordCapture(const std::string& kind, const CameraSpec& camera,
                                 long long slotTs, const std::string& path,
                                 const std::string& error, int fetchMs) {
    std::lock_guard<std::mutex> guard(stateMutex_);
    if (!error.empty()) {
        ++capturesFailed_;
        LOG(WARNING) << "[抓拍] 采集失败 kind=" << kind << " device=" << camera.deviceId
                     << " 原因=" << error;
        return;
    }
    ++capturesOk_;
    lastCaptureTs_ = nowSeconds();
    FrameRow frame;
    frame.deviceId = camera.deviceId;
    frame.slotTs = slotTs;
    frame.path = path;
    frame.bytes = fileSize(path);
    frame.actualTs = nowSeconds();
    frame.fetchMs = fetchMs;
    frame.sha256 = sha256File(path);
    spool_.recordFrame(frame);
}

void CaptureAgent::tryCaptureFull(const CapturePolicy& current, const CameraSpec& camera,
                                  size_t index, double now) {
    if (!current.full.enabled) {
        return;
    }
    // 弱网档位：<2Mbps 只保留事件帧；2~4Mbps 降到 720p 且采集间隔翻倍
    if (!shaper_.fullCaptureAllowed()) {
        return;
    }
    const long long interval = static_cast<long long>(current.full.captureIntervalSec) *
                               shaper_.snapshotIntervalFactor();
    const long long slotTs = static_cast<long long>(now / interval) * interval;
    const double dueAt = static_cast<double>(slotTs) + static_cast<double>(index) * 0.25;
    if (now < dueAt) {
        return;
    }
    {
        std::lock_guard<std::mutex> guard(stateMutex_);
        auto it = lastFullSlot_.find(camera.deviceId);
        if (it != lastFullSlot_.end() && it->second >= slotTs) {
            return;
        }
        lastFullSlot_[camera.deviceId] = slotTs;
    }
    const std::time_t planned = static_cast<std::time_t>(slotTs);
    const std::string path = framePath(kKindFull, camera.deviceId, planned);
    const double started = nowSeconds();
    std::string error;
    if (!captureFrame(camera, current.full.stream, shaper_.snapshotHeightPx(current.tierHeightPx()),
                      path, error)) {
        recordCapture(kKindFull, camera, slotTs, path, error, 0);
        return;
    }
    recordCapture(kKindFull, camera, slotTs, path, std::string(),
                  static_cast<int>((nowSeconds() - started) * 1000.0));
}

void CaptureAgent::tryCaptureSample(const CapturePolicy& current, const CameraSpec& camera, double now) {
    if (!current.sample.enabled) {
        return;
    }
    if (!shaper_.sampleCaptureAllowed()) {
        return;  // <2Mbps 只保留事件帧
    }
    const long long period = current.sample.sampleIntervalSec;
    const long long periodStart = static_cast<long long>(now / period) * period;
    const double t0 = static_cast<double>(period) / static_cast<double>(std::max(1, current.slotCount));
    const double dueAt = static_cast<double>(periodStart) + current.slot() * t0;
    if (now < dueAt) {
        return;
    }
    {
        std::lock_guard<std::mutex> guard(stateMutex_);
        auto it = lastSamplePeriod_.find(camera.deviceId);
        if (it != lastSamplePeriod_.end() && it->second >= periodStart) {
            return;
        }
        lastSamplePeriod_[camera.deviceId] = periodStart;
    }
    const std::time_t ts = static_cast<std::time_t>(now);
    const std::string path = framePath(kKindSample, camera.deviceId, ts);
    const double started = nowSeconds();
    std::string error;
    if (!captureFrame(camera, current.sample.stream, 1080, path, error)) {
        recordCapture(kKindSample, camera, static_cast<long long>(ts), path, error, 0);
        return;
    }
    recordCapture(kKindSample, camera, static_cast<long long>(ts), path, std::string(),
                  static_cast<int>((nowSeconds() - started) * 1000.0));
    PackageRow row;
    row.kind = kKindSample;
    row.nodeId = nodeId_;
    row.deviceId = camera.deviceId;
    row.objectKey = objectKeyForImage(kSpaceSample, nodeId_, camera.deviceId, ts);
    row.localPath = path;
    row.windowStart = static_cast<long long>(ts);
    row.windowEnd = static_cast<long long>(ts);
    row.bytes = fileSize(path);
    spool_.enqueue(row);
}

void CaptureAgent::tryCaptureEvent(const CapturePolicy& current, const CameraSpec& camera, double now) {
    if (!current.event.enabled) {
        return;
    }
    double deadline = 0.0;
    {
        std::lock_guard<std::mutex> guard(stateMutex_);
        auto it = eventDeadline_.find(camera.deviceId);
        if (it == eventDeadline_.end()) {
            return;
        }
        deadline = it->second;
        if (now > deadline) {
            eventDeadline_.erase(it);
            return;
        }
        auto last = eventLastCapture_.find(camera.deviceId);
        if (last != eventLastCapture_.end() &&
            now - last->second < current.event.captureIntervalSec) {
            return;
        }
        eventLastCapture_[camera.deviceId] = now;
    }
    // 事件帧固定 1080p 主码流（已确认），不随全量帧档位变化
    const std::time_t ts = static_cast<std::time_t>(now);
    const std::string path = framePath(kKindEvent, camera.deviceId, ts);
    const double started = nowSeconds();
    std::string error;
    if (!captureFrame(camera, current.event.stream, 1080, path, error)) {
        recordCapture(kKindEvent, camera, static_cast<long long>(ts), path, error, 0);
        return;
    }
    recordCapture(kKindEvent, camera, static_cast<long long>(ts), path, std::string(),
                  static_cast<int>((nowSeconds() - started) * 1000.0));
    PackageRow row;
    row.kind = kKindEvent;
    row.nodeId = nodeId_;
    row.deviceId = camera.deviceId;
    row.objectKey = objectKeyForImage(kSpaceEvent, nodeId_, camera.deviceId, ts,
                                      static_cast<int>(ts % 1000));
    row.localPath = path;
    row.windowStart = static_cast<long long>(ts);
    row.windowEnd = static_cast<long long>(ts);
    row.bytes = fileSize(path);
    spool_.enqueue(row);
}

void CaptureAgent::packLoop() {
    while (running_.load()) {
        CapturePolicy current = policy();
        if (hasPolicy_) {
            packClosedWindows(current);
        }
        std::this_thread::sleep_for(std::chrono::seconds(2));
    }
}

void CaptureAgent::packClosedWindows(const CapturePolicy& current) {
    if (!current.full.enabled) {
        return;
    }
    const long long t1 = current.full.uploadIntervalSec;
    const long long now = static_cast<long long>(nowSeconds());
    const long long windowEnd = (now / t1) * t1;
    for (const auto& camera : current.cameras) {
        if (camera.onvif) {
            continue;
        }
        long long firstTs = 0;
        long long lastTs = 0;
        if (!spool_.frameSpan(camera.deviceId, firstTs, lastTs)) {
            continue;
        }
        long long cursorEnd = (firstTs / t1) * t1 + t1;
        const long long rollbackLimit = windowEnd - t1 * 144;
        if (cursorEnd < rollbackLimit) {
            spool_.pruneFrames(rollbackLimit);
            cursorEnd = rollbackLimit;
        }
        while (cursorEnd <= windowEnd && running_.load()) {
            packOne(current, camera, cursorEnd - t1, cursorEnd);
            cursorEnd += t1;
        }
        spool_.pruneFrames(windowEnd - t1 * 24);
    }
}

void CaptureAgent::packOne(const CapturePolicy& current, const CameraSpec& camera,
                           long long windowStart, long long windowEnd) {
    const std::string objectKey =
        objectKeyForPackage(nodeId_, camera.deviceId, static_cast<std::time_t>(windowEnd));
    if (spool_.hasPackage(objectKey)) {
        spool_.deleteFramesBetween(camera.deviceId, windowStart, windowEnd);
        return;
    }
    std::vector<FrameRow> frames = spool_.framesBetween(camera.deviceId, windowStart, windowEnd);
    if (frames.empty()) {
        return;
    }
    ensureDir(root_ + "/queue");
    const std::string zipPath = root_ + "/queue/" + hhmm(windowEnd) + "_" + camera.deviceId + ".zip";
    const std::string tmpPath = zipPath + ".tmp";
    ZipStoreWriter writer;
    if (!writer.open(tmpPath)) {
        LOG(WARNING) << "[抓拍] 无法创建 zip: " << tmpPath;
        return;
    }
    size_t added = 0;
    std::vector<FrameRow> accepted;
    for (const auto& frame : frames) {
        if (!fileExists(frame.path)) {
            continue;
        }
        if (!writer.addFile(frameMemberName(static_cast<std::time_t>(frame.slotTs)), frame.path)) {
            LOG(WARNING) << "[抓拍] 写入 zip 成员失败: " << frame.path;
            continue;
        }
        accepted.push_back(frame);
        ++added;
    }
    if (added == 0) {
        writer.abort();
        spool_.deleteFramesBetween(camera.deviceId, windowStart, windowEnd);
        return;
    }
    if (!writer.finish(zipPath)) {
        LOG(WARNING) << "[抓拍] zip 落盘失败: " << zipPath;
        return;
    }
    const long long packageBytes = fileSize(zipPath);
    if (current.packageLimitBytes() > 0 && packageBytes > current.packageLimitBytes()) {
        LOG(WARNING) << "[抓拍] 单包超出上限 bytes=" << packageBytes
                     << " limit=" << current.packageLimitBytes() << "（策略校验应已拦截）";
    }
    const std::string manifestPath = zipPath.substr(0, zipPath.size() - 4) + ".manifest.json";
    if (!writeManifest(current, camera, accepted, windowStart, windowEnd, packageBytes,
                       sha256File(zipPath), manifestPath)) {
        LOG(WARNING) << "[抓拍] manifest 写入失败: " << manifestPath;
        return;
    }
    PackageRow row;
    row.kind = kKindFull;
    row.nodeId = nodeId_;
    row.deviceId = camera.deviceId;
    row.objectKey = objectKey;
    row.manifestKey = manifestKeyFor(objectKey);
    row.windowStart = windowStart;
    row.windowEnd = windowEnd;
    row.localPath = zipPath;
    row.manifestPath = manifestPath;
    row.bytes = packageBytes;
    row.expected = current.expectedFramesPerWindow();
    row.actual = static_cast<int>(accepted.size());
    if (spool_.enqueue(row)) {
        spool_.deleteFramesBetween(camera.deviceId, windowStart, windowEnd);
        LOG(INFO) << "[抓拍] 已打包 device=" << camera.deviceId
                  << " window=[" << isoLocal(windowStart) << "," << isoLocal(windowEnd) << ")"
                  << " 帧=" << accepted.size() << "/" << row.expected
                  << " 体积=" << packageBytes / 1024 << "KB";
    }
}

bool CaptureAgent::writeManifest(const CapturePolicy& current, const CameraSpec& camera,
                                 const std::vector<FrameRow>& frames, long long windowStart,
                                 long long windowEnd, long long packageBytes,
                                 const std::string& packageSha256,
                                 const std::string& manifestPath) const {
    Json::Value root(Json::objectValue);
    root["schema"] = "snap_package.v1";
    root["node_id"] = nodeId_;
    root["device_id"] = camera.deviceId;
    root["space_code"] = kSpaceFull;
    root["window_start"] = isoLocal(static_cast<std::time_t>(windowStart));
    root["window_end"] = isoLocal(static_cast<std::time_t>(windowEnd));
    root["capture_interval_sec"] = current.full.captureIntervalSec;
    root["resolution_tier"] = current.full.resolutionTier;
    const int expected = current.expectedFramesPerWindow();
    root["expected"] = expected;
    root["actual"] = static_cast<int>(frames.size());
    root["package_bytes"] = static_cast<Json::Int64>(packageBytes);
    root["sha256"] = packageSha256;

    Json::Value entries(Json::arrayValue);
    for (const auto& frame : frames) {
        Json::Value item(Json::objectValue);
        item["name"] = frameMemberName(static_cast<std::time_t>(frame.slotTs));
        item["slot_ts"] = isoLocal(static_cast<std::time_t>(frame.slotTs));
        item["actual_ts"] = isoLocal(static_cast<std::time_t>(frame.actualTs));
        item["fetch_ms"] = frame.fetchMs;
        item["bytes"] = static_cast<Json::Int64>(frame.bytes);
        item["sha256"] = frame.sha256;
        item["missing"] = false;
        entries.append(item);
    }
    root["entries"] = entries;

    Json::Value missing(Json::arrayValue);
    size_t cursor = 0;
    for (long long slot = windowStart; slot < windowEnd;
         slot += current.full.captureIntervalSec) {
        while (cursor < frames.size() && frames[cursor].slotTs < slot) {
            ++cursor;
        }
        if (cursor >= frames.size() || frames[cursor].slotTs != slot) {
            missing.append(isoLocal(static_cast<std::time_t>(slot)));
        }
    }
    root["missing_slots"] = missing;

    Json::StreamWriterBuilder builder;
    builder["indentation"] = "  ";
    return writeTextFile(manifestPath, Json::writeString(builder, root));
}

void CaptureAgent::sendLoop() {
    double lastHousekeep = 0.0;
    while (running_.load()) {
        CapturePolicy current = policy();
        if (!hasPolicy_) {
            std::this_thread::sleep_for(std::chrono::milliseconds(500));
            continue;
        }
        const double now = nowSeconds();
        if (now - lastHousekeep > 60.0) {
            housekeep(current);
            lastHousekeep = now;
        }
        sendOnce(current);
        std::this_thread::sleep_for(std::chrono::seconds(1));
    }
}

void CaptureAgent::sendOnce(const CapturePolicy& current) {
    const double now = nowSeconds();
    shaper_.tick(now);
    for (const auto& failed : spool_.failCandidates()) {
        spool_.reviveFailed(failed.id);
    }
    PackageRow row;
    if (!spool_.nextUpload(row)) {
        return;
    }
    const long long bytes = row.bytes > 0 ? row.bytes : fileSize(row.localPath);
    if (row.kind == kKindFull) {
        const double startAt = static_cast<double>(row.windowEnd) +
                               current.uploadStartOffsetSec() +
                               jitterFor(row.windowEnd, current.jitterSec);
        if (now < startAt) {
            std::this_thread::sleep_for(std::chrono::milliseconds(
                static_cast<int>(std::min(2000.0, (startAt - now) * 1000.0))));
            return;
        }
        if (spool_.hasPendingHighPriority()) {
            return;  // 事件/抽样抢道，全量包让行
        }
        if (!shaper_.backfillAdmitted()) {
            // P3 准入：弱网暂停档，或 P1+P2 占用已达业务承载 70%
            LOG_FIRST_N(INFO, 3) << "[抓拍] 补传暂停（档位/占用不满足准入）key=" << row.objectKey;
            return;
        }
        const double wait = shaper_.backfillWaitSeconds(bytes, now);
        if (wait > 2.0) {
            return;  // 令牌不足，下一轮再试，避免阻塞事件帧
        }
        if (wait > 0.0) {
            std::this_thread::sleep_for(std::chrono::milliseconds(
                std::max(1, static_cast<int>(wait * 1000.0))));
        }
        shaper_.consumeBackfill(bytes, nowSeconds());
        const UploadOutcome outcome = uploadRow(row, shaper_.backfillRateBps());
        if (outcome == UploadOutcome::kFailed) {
            shaper_.refundBackfill(bytes);
        } else if (outcome == UploadOutcome::kPreempted) {
            shaper_.refundBackfill(bytes);
            spool_.markStatus(row.id, "pending", "被事件帧抢占，稍后重试", nowSeconds() + 2.0, -1);
        }
        return;
    }
    // P2 事件/抽样：单张突发桶 + 本线程串行（禁止多张并传）
    const double wait = shaper_.snapshotWaitSeconds(bytes, now);
    if (wait > 2.0) {
        return;
    }
    if (wait > 0.0) {
        std::this_thread::sleep_for(std::chrono::milliseconds(
            std::max(1, static_cast<int>(wait * 1000.0))));
    }
    shaper_.consumeSnapshot(bytes, nowSeconds());
    const UploadOutcome outcome = uploadRow(row, shaper_.snapshotRateBps());
    if (outcome == UploadOutcome::kFailed || outcome == UploadOutcome::kPreempted) {
        shaper_.refundSnapshot(bytes);
    }
}

CaptureAgent::UploadOutcome CaptureAgent::uploadRow(const PackageRow& row, long bytesPerSecond) {
    std::vector<std::string> files{row.localPath};
    std::vector<TicketObject> objects;
    objects.push_back({row.objectKey, fileSize(row.localPath), contentTypeFor(row.objectKey)});
    if (!row.manifestKey.empty() && !row.manifestPath.empty()) {
        files.push_back(row.manifestPath);
        objects.push_back({row.manifestKey, fileSize(row.manifestPath), "application/json"});
    }
    for (const auto& path : files) {
        if (!fileExists(path)) {
            spool_.markStatus(row.id, "dropped", "本地文件缺失", 0, -1);
            ++dropped_;
            LOG(WARNING) << "[抓拍] 本地文件缺失，丢弃包 key=" << row.objectKey;
            return UploadOutcome::kDropped;
        }
    }
    spool_.markStatus(row.id, "uploading", std::string(), 0, -1);
    const double started = nowSeconds();
    std::string error;
    std::map<std::string, std::string> urls;
    if (!client_.requestTicket(row.kind, row.deviceId, objects, urls, error)) {
        spool_.markFailed(row.id, error);
        ++uploadsFailed_;
        lastError_ = error;
        LOG(WARNING) << "[抓拍] 申请上传凭证失败 key=" << row.objectKey << ": " << error;
        return UploadOutcome::kFailed;
    }
    const int targetKbps = static_cast<int>(bytesPerSecond * 8 / 1000);
    for (size_t i = 0; i < files.size(); ++i) {
        auto it = urls.find(objects[i].objectKey);
        if (it == urls.end()) {
            spool_.markFailed(row.id, "凭证缺少对象 " + objects[i].objectKey);
            ++uploadsFailed_;
            return UploadOutcome::kFailed;
        }
        // 全量包（P3）可被事件帧抢占：最多每 60 秒让道一次，避免反复中断
        double preemptCheckedAt = 0.0;
        std::function<bool()> shouldAbort;
        if (row.kind == kKindFull) {
            shouldAbort = [this, &preemptCheckedAt]() {
                const double checkAt = nowSeconds();
                if (checkAt - preemptCheckedAt < 1.0) {
                    return false;
                }
                preemptCheckedAt = checkAt;
                if (checkAt - lastPreemptTs_ < 60.0) {
                    return false;
                }
                if (!spool_.hasPendingHighPriority()) {
                    return false;
                }
                lastPreemptTs_ = checkAt;
                return true;
            };
        }
        const double putStarted = nowSeconds();
        const long long putBytes = fileSize(files[i]);
        bool aborted = false;
        if (!client_.putFile(it->second, files[i], bytesPerSecond, error,
                             shouldAbort ? &shouldAbort : nullptr, &aborted)) {
            if (aborted) {
                LOG(INFO) << "[抓拍] 全量包被事件帧抢占 key=" << row.objectKey;
                return UploadOutcome::kPreempted;
            }
            spool_.markFailed(row.id, error);
            ++uploadsFailed_;
            lastError_ = error;
            LOG(WARNING) << "[抓拍] 上传失败 key=" << objects[i].objectKey << ": " << error;
            return UploadOutcome::kFailed;
        }
        shaper_.noteTransfer(putBytes, nowSeconds() - putStarted, targetKbps, nowSeconds());
    }
    Json::Value payload(Json::objectValue);
    payload["kind"] = row.kind;
    payload["device_id"] = row.deviceId;
    payload["object_key"] = row.objectKey;
    payload["manifest_key"] = row.manifestKey;
    payload["window_start"] = static_cast<Json::Int64>(row.windowStart);
    payload["window_end"] = static_cast<Json::Int64>(row.windowEnd);
    payload["bytes"] = static_cast<Json::Int64>(row.bytes);
    payload["expected"] = row.expected;
    payload["actual"] = row.actual;
    payload["captured_at"] = isoLocal(static_cast<std::time_t>(row.windowEnd));
    if (!client_.complete(payload, error)) {
        spool_.markFailed(row.id, error);
        ++uploadsFailed_;
        lastError_ = error;
        LOG(WARNING) << "[抓拍] 上报完成失败 key=" << row.objectKey << ": " << error;
        return UploadOutcome::kFailed;
    }
    const long long uploadMs = static_cast<long long>((nowSeconds() - started) * 1000.0);
    spool_.markStatus(row.id, "sent", std::string(), 0, uploadMs);
    ++uploadsOk_;
    removeFile(row.localPath);
    removeFile(row.manifestPath);
    LOG(INFO) << "[抓拍] 上传完成 kind=" << row.kind << " device=" << row.deviceId
              << " key=" << row.objectKey << " 体积=" << row.bytes / 1024
              << "KB 耗时=" << uploadMs << "ms";
    return UploadOutcome::kSent;
}

void CaptureAgent::housekeep(const CapturePolicy& current) {
    const double now = nowSeconds();
    struct Retention {
        std::string kind;
        int days;
    };
    std::vector<Retention> retentions = {
        {kKindFull, current.full.retentionDays},
        {kKindEvent, current.event.retentionDays},
        {kKindSample, current.sample.retentionDays},
    };
    for (const auto& item : retentions) {
        const long long cutoff = static_cast<long long>(now - item.days * 86400);
        for (const auto& row : spool_.expiredPackages(cutoff, item.kind)) {
            spool_.markStatus(row.id, "expired", "超出保留天数", 0, -1);
            removeFile(row.localPath);
            removeFile(row.manifestPath);
            ++expired_;
        }
    }
    const long long quota = static_cast<long long>(current.diskQuotaGb) * 1024LL * 1024LL * 1024LL;
    while (spool_.queuedBytes() > quota) {
        PackageRow oldest;
        if (!spool_.oldestPending(kKindFull, oldest)) {
            break;
        }
        spool_.markStatus(oldest.id, "dropped", "本地配额超限 drop_oldest", 0, -1);
        removeFile(oldest.localPath);
        removeFile(oldest.manifestPath);
        ++dropped_;
        LOG(WARNING) << "[抓拍] 本地缓冲超配额，丢弃最旧包 key=" << oldest.objectKey;
    }
}

void CaptureAgent::dumpStatusFile() const {
    // 带宽整形状态快照：节点 Agent（SENTINEL 心跳）只读消费，上报云端做带宽负载监控
    const std::string path = root_ + "/state/status.json";
    if (!writeTextFile(path, statusJson())) {
        LOG(WARNING) << "[抓拍] 状态快照写入失败: " << path;
    }
}

std::string CaptureAgent::statusJson() const {
    CapturePolicy current = policy();
    Json::Value root(Json::objectValue);
    root["node_id"] = nodeId_;
    root["root"] = root_;
    root["api_base"] = apiBase_;
    root["running"] = running_.load();
    root["policy_version"] = hasPolicy_ ? current.version : 0;
    root["policy_error"] = policyError_;
    root["last_capture_ts"] = lastCaptureTs_;
    root["last_error"] = lastError_;
    root["captures_ok"] = static_cast<Json::Int64>(capturesOk_);
    root["captures_failed"] = static_cast<Json::Int64>(capturesFailed_);
    root["uploads_ok"] = static_cast<Json::Int64>(uploadsOk_);
    root["uploads_failed"] = static_cast<Json::Int64>(uploadsFailed_);
    root["dropped"] = static_cast<Json::Int64>(dropped_);
    root["expired"] = static_cast<Json::Int64>(expired_);
    root["queued_bytes"] = static_cast<Json::Int64>(spool_.queuedBytes());
    root["recent_upload_ms"] = static_cast<Json::Int64>(spool_.recentUploadMs());
    root["slot"] = current.slot();
    root["upload_start_offset_sec"] = current.uploadStartOffsetSec();
    const ShaperSnapshot shaper = shaper_.snapshot(nowSeconds());
    Json::Value bandwidth(Json::objectValue);
    bandwidth["tier"] = shaper.tier;
    bandwidth["tier_name"] = shaper.tierName;
    bandwidth["available_kbps"] = shaper.availableKbps;
    bandwidth["congested"] = shaper.congested;
    bandwidth["pool_kbps"] = shaper.poolKbps;
    bandwidth["video_kbps"] = shaper.videoKbps;
    bandwidth["snapshot_burst_kbps"] = shaper.snapshotBurstKbps;
    bandwidth["snapshot_mean_kbps"] = shaper.snapshotMeanKbps;
    bandwidth["backfill_kbps"] = shaper.backfillKbps;
    bandwidth["backfill_cap_kbps"] = shaper.backfillCapKbps;
    bandwidth["upload_limit_kbps"] = shaper.uploadLimitKbps;
    bandwidth["backfill_allowed"] = shaper.backfillAllowed;
    bandwidth["full_capture_allowed"] = shaper.fullCaptureAllowed;
    bandwidth["sample_capture_allowed"] = shaper.sampleCaptureAllowed;
    bandwidth["snapshot_interval_factor"] = shaper.snapshotIntervalFactor;
    bandwidth["snapshot_height_px"] = shaper.snapshotHeightPx;
    bandwidth["snapshot_tokens_bytes"] = static_cast<Json::Int64>(shaper.snapshotTokensBytes);
    bandwidth["backfill_tokens_bytes"] = static_cast<Json::Int64>(shaper.backfillTokensBytes);
    root["bandwidth"] = bandwidth;
    Json::StreamWriterBuilder builder;
    builder["indentation"] = "";
    return Json::writeString(builder, root);
}

}  // namespace capture
}  // namespace runtime
