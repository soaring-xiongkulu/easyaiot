#include "capture/PolicyClient.h"

#include <curl/curl.h>
#include <glog/logging.h>

#include <cstdio>
#include <ctime>
#include <memory>
#include <mutex>
#include <unistd.h>

namespace runtime {
namespace capture {
namespace {

std::once_flag g_curlInit;

struct MemoryBuffer {
    std::string data;
};

size_t writeCallback(char* ptr, size_t size, size_t nmemb, void* userdata) {
    auto* buffer = static_cast<MemoryBuffer*>(userdata);
    buffer->data.append(ptr, size * nmemb);
    return size * nmemb;
}

struct UploadContext {
    FILE* fp{nullptr};
    const std::function<bool()>* shouldAbort{nullptr};
    bool aborted{false};
    int calls{0};
};

size_t readCallback(char* buffer, size_t size, size_t nitems, void* userdata) {
    auto* ctx = static_cast<UploadContext*>(userdata);
    size_t want = size * nitems;
    if (!ctx->fp || want == 0) {
        return 0;
    }
    // 注意：必须调用函数对象（(*ptr)()）才能拿到"是否让道"的判定；
    // 直接写 *ptr 只是把 std::function 转成 bool（判空），会让每个全量包在首个读回调即中止。
    if (ctx->shouldAbort && (*ctx->shouldAbort)()) {
        // 被更高优先级队列抢占：必须用 CURL_READFUNC_ABORT 立即中断传输。
        // 返回 0 会被 curl 当作文件结束（EOF），它会发 0 字节 body 后一直等服务器响应，
        // 导致整个全量包挂到超时才失败，同时阻塞后续抽样帧上传。
        LOG(INFO) << "[抓拍] 上传回调命中抢占，立即中止传输";
        ctx->aborted = true;
        return CURL_READFUNC_ABORT;
    }
    if (ctx->calls++ == 0) {
        LOG(INFO) << "[抓拍] 上传首次读取 want=" << want;
    }
    size_t read = std::fread(buffer, 1, want, ctx->fp);
    if (read == 0) {
        return 0;
    }
    return read;
}

void applyCommonHeaders(struct curl_slist** headers, const std::string& token, int nodeId) {
    *headers = curl_slist_append(*headers, "Content-Type: application/json");
    std::string nodeHeader = "X-Node-Id: " + std::to_string(nodeId);
    *headers = curl_slist_append(*headers, nodeHeader.c_str());
    if (!token.empty()) {
        std::string authHeader = "X-Agent-Token: " + token;
        *headers = curl_slist_append(*headers, authHeader.c_str());
        std::string mediaHeader = "X-Media-Internal-Token: " + token;
        *headers = curl_slist_append(*headers, mediaHeader.c_str());
    }
}

CameraSpec parseCamera(const Json::Value& raw) {
    CameraSpec camera;
    camera.deviceId = raw.get("device_id", raw.get("deviceId", "")).asString();
    camera.deviceName = raw.get("device_name", raw.get("deviceName", "")).asString();
    camera.rtspMain = raw.get("rtsp_main", raw.get("rtspMain", raw.get("rtsp_url", ""))).asString();
    camera.rtspSub = raw.get("rtsp_sub", raw.get("rtspSub", "")).asString();
    camera.onvif = raw.get("onvif", false).asBool();
    return camera;
}

}  // namespace

PolicyClient::PolicyClient(std::string baseUrl, int nodeId, std::string token)
    : baseUrl_(std::move(baseUrl)), nodeId_(nodeId), token_(std::move(token)) {
    std::call_once(g_curlInit, []() { curl_global_init(CURL_GLOBAL_DEFAULT); });
    while (!baseUrl_.empty() && baseUrl_.back() == '/') {
        baseUrl_.pop_back();
    }
}

bool PolicyClient::unwrap(const std::string& body, int httpStatus, const std::string& path,
                          Json::Value& data, std::string& error) const {
    Json::CharReaderBuilder builder;
    Json::Value root;
    std::string errs;
    std::unique_ptr<Json::CharReader> reader(builder.newCharReader());
    if (!reader->parse(body.data(), body.data() + body.size(), &root, &errs)) {
        error = path + " 响应非 JSON: " + errs;
        return false;
    }
    int code = root.get("code", 1).asInt();
    if (httpStatus < 200 || httpStatus >= 300 || code != 0) {
        error = path + " 被拒绝: http=" + std::to_string(httpStatus) + " msg=" +
                root.get("msg", "").asString();
        return false;
    }
    data = root.get("data", Json::Value(Json::objectValue));
    return true;
}

bool PolicyClient::getJson(const std::string& path, Json::Value& data, std::string& error) {
    CURL* curl = curl_easy_init();
    if (!curl) {
        error = "curl 初始化失败";
        return false;
    }
    MemoryBuffer buffer;
    struct curl_slist* headers = nullptr;
    applyCommonHeaders(&headers, token_, nodeId_);
    const std::string url = baseUrl_ + path;
    curl_easy_setopt(curl, CURLOPT_URL, url.c_str());
    curl_easy_setopt(curl, CURLOPT_HTTPHEADER, headers);
    curl_easy_setopt(curl, CURLOPT_WRITEFUNCTION, writeCallback);
    curl_easy_setopt(curl, CURLOPT_WRITEDATA, &buffer);
    curl_easy_setopt(curl, CURLOPT_TIMEOUT, 15L);
    curl_easy_setopt(curl, CURLOPT_CONNECTTIMEOUT, 5L);
    CURLcode rc = curl_easy_perform(curl);
    long status = 0;
    curl_easy_getinfo(curl, CURLINFO_RESPONSE_CODE, &status);
    curl_slist_free_all(headers);
    curl_easy_cleanup(curl);
    if (rc != CURLE_OK) {
        error = path + " 请求失败: " + curl_easy_strerror(rc);
        return false;
    }
    return unwrap(buffer.data, static_cast<int>(status), path, data, error);
}

bool PolicyClient::postJson(const std::string& path, const Json::Value& payload, Json::Value& data,
                            std::string& error) {
    CURL* curl = curl_easy_init();
    if (!curl) {
        error = "curl 初始化失败";
        return false;
    }
    Json::StreamWriterBuilder builder;
    builder["indentation"] = "";
    const std::string body = Json::writeString(builder, payload);
    MemoryBuffer buffer;
    struct curl_slist* headers = nullptr;
    applyCommonHeaders(&headers, token_, nodeId_);
    const std::string url = baseUrl_ + path;
    curl_easy_setopt(curl, CURLOPT_URL, url.c_str());
    curl_easy_setopt(curl, CURLOPT_POST, 1L);
    curl_easy_setopt(curl, CURLOPT_POSTFIELDS, body.c_str());
    curl_easy_setopt(curl, CURLOPT_POSTFIELDSIZE, static_cast<long>(body.size()));
    curl_easy_setopt(curl, CURLOPT_HTTPHEADER, headers);
    curl_easy_setopt(curl, CURLOPT_WRITEFUNCTION, writeCallback);
    curl_easy_setopt(curl, CURLOPT_WRITEDATA, &buffer);
    curl_easy_setopt(curl, CURLOPT_TIMEOUT, 20L);
    curl_easy_setopt(curl, CURLOPT_CONNECTTIMEOUT, 5L);
    CURLcode rc = curl_easy_perform(curl);
    long status = 0;
    curl_easy_getinfo(curl, CURLINFO_RESPONSE_CODE, &status);
    curl_slist_free_all(headers);
    curl_easy_cleanup(curl);
    if (rc != CURLE_OK) {
        error = path + " 请求失败: " + curl_easy_strerror(rc);
        return false;
    }
    return unwrap(buffer.data, static_cast<int>(status), path, data, error);
}

bool PolicyClient::fetchPolicy(CapturePolicy& out, std::string& error) {
    Json::Value data;
    if (!getJson("/snap/capture-policy?node_id=" + std::to_string(nodeId_), data, error)) {
        return false;
    }
    return parsePolicyJson(data, out, error);
}

bool PolicyClient::parsePolicyJson(const Json::Value& data, CapturePolicy& out, std::string& error) {
    CapturePolicy policy;
    policy.version = data.get("policy_version", data.get("version", 0)).asInt();
    policy.nodeId = data.get("node_id", 0).asInt();
    policy.slotIndex = data.get("slot_index", -1).isNull() ? -1 : data.get("slot_index", -1).asInt();
    policy.slotCount = data.get("slot_count", 100).asInt();
    policy.jitterSec = data.get("upload_jitter_sec", 1).asInt();
    policy.rateLimitKbps = data.get("upload_rate_limit_kbps", 700).asInt();
    policy.uplinkTotalKbps = data.get("uplink_total_kbps", 10000).asInt();
    policy.videoRateLimitKbps = data.get("video_rate_limit_kbps", 5000).asInt();
    policy.snapshotBurstKbps = data.get("snapshot_burst_kbps", 5000).asInt();
    policy.backfillRateLimitKbps = data.get("backfill_rate_limit_kbps", 3000).asInt();
    policy.maxPackageMb = data.get("max_package_mb", 52).asInt();
    policy.diskQuotaGb = data.get("disk_quota_gb", 20).asInt();
    policy.overflowPolicy = data.get("overflow_policy", "drop_oldest").asString();

    const Json::Value full = data.get("full", Json::Value(Json::objectValue));
    policy.full.enabled = full.get("enabled", true).asBool();
    policy.full.captureIntervalSec = full.get("capture_interval_sec", 10).asInt();
    policy.full.uploadIntervalSec = full.get("upload_interval_sec", 600).asInt();
    policy.full.retentionDays = full.get("retention_days", 3).asInt();
    policy.full.stream = full.get("stream", "main").asString();
    policy.full.resolutionTier = full.get("resolution_tier", "1080p").asString();

    const Json::Value event = data.get("event", Json::Value(Json::objectValue));
    policy.event.enabled = event.get("enabled", true).asBool();
    policy.event.captureIntervalSec = event.get("capture_interval_sec", 5).asInt();
    policy.event.retentionDays = event.get("retention_days", 4).asInt();
    policy.event.stream = event.get("stream", "main").asString();
    policy.event.slotSecond = event.get("slot_second", -1).isNull() ? -1
                                                                   : event.get("slot_second", -1).asInt();

    const Json::Value sample = data.get("sample", Json::Value(Json::objectValue));
    policy.sample.enabled = sample.get("enabled", true).asBool();
    policy.sample.sampleIntervalSec = sample.get("sample_interval_sec", 300).asInt();
    policy.sample.retentionDays = sample.get("retention_days", 5).asInt();
    policy.sample.stream = sample.get("stream", "main").asString();

    const Json::Value cameras = data.get("cameras", Json::Value(Json::arrayValue));
    for (const auto& item : cameras) {
        if (!item.isObject()) {
            continue;
        }
        CameraSpec camera = parseCamera(item);
        if (!camera.deviceId.empty()) {
            policy.cameras.push_back(camera);
        }
    }
    std::string invalid = validatePolicy(policy);
    if (!invalid.empty()) {
        error = "策略非法: " + invalid;
        return false;
    }
    out = policy;
    return true;
}

bool PolicyClient::fetchActiveEvents(std::vector<std::string>& deviceIds, std::string& error) {
    Json::Value data;
    if (!getJson("/snap/event/active?node_id=" + std::to_string(nodeId_), data, error)) {
        return false;
    }
    deviceIds.clear();
    for (const auto& item : data.get("events", Json::Value(Json::arrayValue))) {
        if (!item.isObject()) {
            continue;
        }
        std::string deviceId = item.get("device_id", item.get("deviceId", "")).asString();
        if (!deviceId.empty()) {
            deviceIds.push_back(deviceId);
        }
    }
    return true;
}

bool PolicyClient::requestTicket(const std::string& kind, const std::string& deviceId,
                                 const std::vector<TicketObject>& objects,
                                 std::map<std::string, std::string>& urls, std::string& error) {
    Json::Value payload(Json::objectValue);
    payload["node_id"] = nodeId_;
    payload["kind"] = kind;
    payload["device_id"] = deviceId;
    Json::Value list(Json::arrayValue);
    for (const auto& object : objects) {
        Json::Value item(Json::objectValue);
        item["object_key"] = object.objectKey;
        item["bytes"] = static_cast<Json::Int64>(object.bytes);
        item["content_type"] = object.contentType;
        list.append(item);
    }
    payload["objects"] = list;
    Json::Value data;
    if (!postJson("/snap/upload-ticket", payload, data, error)) {
        return false;
    }
    const Json::Value jsonUrls = data.get("urls", Json::Value(Json::objectValue));
    urls.clear();
    for (const auto& key : jsonUrls.getMemberNames()) {
        urls[key] = jsonUrls[key].asString();
    }
    return true;
}

bool PolicyClient::complete(const Json::Value& payload, std::string& error) {
    Json::Value body = payload;
    body["node_id"] = nodeId_;
    Json::Value data;
    return postJson("/snap/upload-complete", body, data, error);
}

bool PolicyClient::putFile(const std::string& uploadUrl, const std::string& path,
                           long bytesPerSecond, std::string& error,
                           const std::function<bool()>* shouldAbort, bool* aborted) {
    if (aborted) {
        *aborted = false;
    }
    CURL* curl = curl_easy_init();
    if (!curl) {
        error = "curl 初始化失败";
        return false;
    }
    FILE* fp = std::fopen(path.c_str(), "rb");
    if (!fp) {
        curl_easy_cleanup(curl);
        error = "本地文件不可读: " + path;
        return false;
    }
    std::fseek(fp, 0, SEEK_END);
    long long size = std::ftell(fp);
    std::fseek(fp, 0, SEEK_SET);
    LOG(INFO) << "[抓拍] 开始上传 " << path << " size=" << size
              << " rate=" << bytesPerSecond << "B/s";
    const double startedAt = static_cast<double>(time(nullptr));
    UploadContext ctx;
    ctx.fp = fp;
    ctx.shouldAbort = shouldAbort;
    MemoryBuffer buffer;
    curl_easy_setopt(curl, CURLOPT_URL, uploadUrl.c_str());
    curl_easy_setopt(curl, CURLOPT_UPLOAD, 1L);
    curl_easy_setopt(curl, CURLOPT_READFUNCTION, readCallback);
    curl_easy_setopt(curl, CURLOPT_READDATA, &ctx);
    curl_easy_setopt(curl, CURLOPT_INFILESIZE_LARGE, static_cast<curl_off_t>(size));
    curl_easy_setopt(curl, CURLOPT_WRITEFUNCTION, writeCallback);
    curl_easy_setopt(curl, CURLOPT_WRITEDATA, &buffer);
    curl_easy_setopt(curl, CURLOPT_TIMEOUT, 900L);
    curl_easy_setopt(curl, CURLOPT_CONNECTTIMEOUT, 10L);
    // 多线程进程内调用 libcurl：禁用 alarm 信号超时，避免与其它线程的信号处理互相干扰
    curl_easy_setopt(curl, CURLOPT_NOSIGNAL, 1L);
    // 预签名 PUT 不需要 100-continue：关闭后直接发 body，规避等待握手响应导致的停发
    struct curl_slist* putHeaders = nullptr;
    putHeaders = curl_slist_append(putHeaders, "Expect:");
    curl_easy_setopt(curl, CURLOPT_HTTPHEADER, putHeaders);
    // 限速交给 curl 内部发送速率控制（按整形器给出的队列速率），禁止在 read 回调里 sleep
    if (bytesPerSecond > 0) {
        curl_easy_setopt(curl, CURLOPT_MAX_SEND_SPEED_LARGE,
                         static_cast<curl_off_t>(bytesPerSecond));
    }
    // 兜底：60 秒内平均低于 1KB/s 视为链路停摆，主动中止让上层退避重试（避免整包无限挂起）
    curl_easy_setopt(curl, CURLOPT_LOW_SPEED_LIMIT, 1024L);
    curl_easy_setopt(curl, CURLOPT_LOW_SPEED_TIME, 60L);
    CURLcode rc = curl_easy_perform(curl);
    long status = 0;
    curl_easy_getinfo(curl, CURLINFO_RESPONSE_CODE, &status);
    curl_slist_free_all(putHeaders);
    std::fclose(fp);
    curl_easy_cleanup(curl);
    LOG(INFO) << "[抓拍] 上传结束 http=" << status << " rc=" << static_cast<int>(rc)
              << " 耗时=" << (static_cast<double>(time(nullptr)) - startedAt) << "s";
    if (ctx.aborted) {
        if (aborted) {
            *aborted = true;
        }
        error = "被更高优先级队列抢占";
        return false;
    }
    if (rc != CURLE_OK) {
        error = "上传失败: " + std::string(curl_easy_strerror(rc));
        return false;
    }
    if (status < 200 || status >= 300) {
        error = "上传被拒绝: http=" + std::to_string(status) + " body=" + buffer.data.substr(0, 200);
        return false;
    }
    return true;
}

}  // namespace capture
}  // namespace runtime