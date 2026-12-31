#include "pipeline/SnapScheduler.h"

#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <filesystem>
#include <glog/logging.h>
#include <httplib.h>
#if __has_include(<opencv2/geometry.hpp>)
#include <opencv2/geometry.hpp>  // OpenCV5 才有；JetPack5 的 OpenCV4.5 需跳过
#endif
#include <sstream>

#include "AlgoMqttBus.h"
#include "YoloThreadPool.h"

namespace runtime {

namespace {

// 快照取帧超时（毫秒）与连续失败阈值：超过阈值后本进程内不再尝试快照，直接走 RTSP
constexpr int kSnapshotTimeoutMs = 1500;
constexpr int kMaxSnapshotFailures = 3;

struct ParsedHttpUrl {
    std::string host;
    int port{80};
    std::string path{"/"};
    std::string user;
    std::string pass;
    bool ok{false};
};

/** 解析 http://[user:pass@]host[:port]/path，仅支持 http（https 需证书，暂不支持） */
ParsedHttpUrl parseHttpUrl(const std::string& url) {
    ParsedHttpUrl out;
    const std::string prefix = "http://";
    if (url.rfind(prefix, 0) != 0) {
        return out;
    }
    std::string rest = url.substr(prefix.size());
    const size_t slash = rest.find('/');
    std::string authority = (slash == std::string::npos) ? rest : rest.substr(0, slash);
    out.path = (slash == std::string::npos) ? "/" : rest.substr(slash);
    const size_t at = authority.rfind('@');
    if (at != std::string::npos) {
        const std::string userinfo = authority.substr(0, at);
        authority = authority.substr(at + 1);
        const size_t colon = userinfo.find(':');
        out.user = userinfo.substr(0, colon);
        out.pass = (colon == std::string::npos) ? "" : userinfo.substr(colon + 1);
    }
    const size_t portPos = authority.rfind(':');
    if (portPos != std::string::npos) {
        out.host = authority.substr(0, portPos);
        out.port = std::atoi(authority.substr(portPos + 1).c_str());
        if (out.port <= 0) {
            out.port = 80;
        }
    } else {
        out.host = authority;
    }
    out.ok = !out.host.empty();
    return out;
}

bool looksNormalized(const std::vector<cv::Point>& polygon) {
    if (polygon.empty()) {
        return false;
    }
    for (const auto& p : polygon) {
        if (p.x < 0 || p.y < 0 || p.x > 10000 || p.y > 10000) {
            return false;
        }
    }
    return true;
}

std::vector<cv::Point> scalePolygon(const std::vector<cv::Point>& polygon, int width, int height) {
    if (!looksNormalized(polygon)) {
        return polygon;
    }
    std::vector<cv::Point> scaled;
    scaled.reserve(polygon.size());
    for (const auto& p : polygon) {
        scaled.emplace_back(static_cast<int>(p.x * width / 10000.0),
                            static_cast<int>(p.y * height / 10000.0));
    }
    return scaled;
}

bool pointInRegions(const Config& config, int cx, int cy, int width, int height, std::string& regionName) {
    if (config.regions.empty()) {
        regionName = "全画面";
        return true;
    }
    cv::Point2f center(static_cast<float>(cx), static_cast<float>(cy));
    for (const auto& regionPair : config.regions) {
        for (const auto& polygon : regionPair.second) {
            if (polygon.size() < 3) {
                continue;
            }
            auto scaled = scalePolygon(polygon, width, height);
            if (cv::pointPolygonTest(scaled, center, false) >= 0) {
                regionName = regionPair.first;
                return true;
            }
        }
    }
    return false;
}

bool matchCronField(const std::string& field, int value) {
    if (field == "*" || field.empty()) {
        return true;
    }
    if (field.size() >= 3 && field[0] == '*' && field[1] == '/') {
        int step = std::atoi(field.c_str() + 2);
        return step > 0 && (value % step) == 0;
    }
    int num = std::atoi(field.c_str());
    return num == value;
}

bool parseCronFields(const std::string& expr, std::string& minute, std::string& hour) {
    std::istringstream iss(expr);
    std::string rest;
    if (!(iss >> minute >> hour)) {
        return false;
    }
    // Remaining day/month/dow ignored (expect "* * *")
    return true;
}

}  // namespace

SnapScheduler::SnapScheduler(Config& config, YoloThreadPool* pool, AlarmFn alarmFn)
    : config_(config), pool_(pool), alarmFn_(std::move(alarmFn)) {}

SnapScheduler::~SnapScheduler() {
    stop();
    join();
    for (auto& cap : caps_) {
        if (cap.isOpened()) {
            cap.release();
        }
    }
}

void SnapScheduler::start() {
    if (running_.exchange(true)) {
        return;
    }
    if (config_.devices.empty()) {
        LOG(ERROR) << "[抓拍] 未配置设备";
        running_.store(false);
        return;
    }
    caps_.resize(config_.devices.size());
    snapshotFailures_.assign(config_.devices.size(), 0);
    LOG(INFO) << "[抓拍] 正在启动调度器，共 " << config_.devices.size() << " 个设备"
              << " cron=\"" << config_.cronExpression << "\""
              << " frameSkip=" << config_.frameSkip << "s";
    thread_ = std::thread(&SnapScheduler::loop, this);
}

void SnapScheduler::stop() {
    running_.store(false);
}

void SnapScheduler::join() {
    if (thread_.joinable()) {
        thread_.join();
    }
}

bool SnapScheduler::cronDue(std::time_t now, std::string& slotKey) {
    std::tm tm{};
    localtime_r(&now, &tm);
    char buf[32];
    std::snprintf(buf, sizeof(buf), "%04d%02d%02d%02d%02d",
                  tm.tm_year + 1900, tm.tm_mon + 1, tm.tm_mday, tm.tm_hour, tm.tm_min);
    slotKey = buf;
    if (slotKey == lastSlot_) {
        return false;
    }

    std::string minute;
    std::string hour;
    if (!parseCronFields(config_.cronExpression, minute, hour)) {
        return false;
    }
    if (!matchCronField(minute, tm.tm_min) || !matchCronField(hour, tm.tm_hour)) {
        return false;
    }
    return true;
}

bool SnapScheduler::ensureCapture(size_t idx) {
    if (idx >= caps_.size() || idx >= config_.devices.size()) {
        return false;
    }
    auto& cap = caps_[idx];
    if (cap.isOpened()) {
        return true;
    }
    const auto& device = config_.devices[idx];
    // 抓拍任务优先使用子码流，避免多路 1080p 主码流软解把 CPU 打满
    const std::string& openUrl = device.rtspSubUrl.empty() ? device.rtspUrl : device.rtspSubUrl;
    LOG(INFO) << "[抓拍] 正在打开视频流，设备=" << device.deviceId
              << " 码流=" << (device.rtspSubUrl.empty() ? "主码流" : "子码流")
              << " 地址=" << openUrl;
    if (!cap.open(openUrl, cv::CAP_FFMPEG)) {
        LOG(WARNING) << "[抓拍] 打开失败，设备=" << device.deviceId;
        return false;
    }
    cap.set(cv::CAP_PROP_BUFFERSIZE, 1);
    return true;
}

bool SnapScheduler::fetchSnapshot(size_t idx, cv::Mat& out) {
    if (idx >= config_.devices.size() || idx >= snapshotFailures_.size()) {
        return false;
    }
    const auto& device = config_.devices[idx];
    if (device.snapshotUrl.empty() || snapshotFailures_[idx] >= kMaxSnapshotFailures) {
        return false;
    }
    ParsedHttpUrl url = parseHttpUrl(device.snapshotUrl);
    if (!url.ok) {
        ++snapshotFailures_[idx];
        LOG(WARNING) << "[抓拍] 快照地址不支持（仅 http），设备=" << device.deviceId
                     << " 地址=" << device.snapshotUrl;
        return false;
    }
    httplib::Client cli(url.host, url.port);
    cli.set_connection_timeout(0, kSnapshotTimeoutMs * 1000);
    cli.set_read_timeout(kSnapshotTimeoutMs / 1000 + 1, 0);
    if (!url.user.empty()) {
        cli.set_basic_auth(url.user, url.pass);
    } else if (!device.snapshotUser.empty()) {
        cli.set_basic_auth(device.snapshotUser, device.snapshotPass);
    }
    auto res = cli.Get(url.path.c_str());
    if (!res || res->status != 200 || res->body.empty()) {
        if (++snapshotFailures_[idx] == 1 || snapshotFailures_[idx] == kMaxSnapshotFailures) {
            LOG(WARNING) << "[抓拍] 快照取帧失败，设备=" << device.deviceId
                         << " status=" << (res ? res->status : -1)
                         << " 连续失败=" << snapshotFailures_[idx]
                         << (snapshotFailures_[idx] >= kMaxSnapshotFailures ? "（后续改用 RTSP）" : "");
        }
        return false;
    }
    std::vector<uchar> data(res->body.begin(), res->body.end());
    cv::Mat img = cv::imdecode(data, cv::IMREAD_COLOR);
    if (img.empty()) {
        ++snapshotFailures_[idx];
        LOG(WARNING) << "[抓拍] 快照内容无法解码，设备=" << device.deviceId;
        return false;
    }
    snapshotFailures_[idx] = 0;
    out = img;
    return true;
}

std::string SnapScheduler::saveEvidenceFrame(size_t idx, const cv::Mat& frame) {
    if (frame.empty() || idx >= config_.devices.size()) {
        return "";
    }
    const auto& device = config_.devices[idx];
    try {
        std::filesystem::path dir = config_.alertImageDir.empty()
                                        ? std::filesystem::path("alerts")
                                        : std::filesystem::path(config_.alertImageDir);
        dir /= "snap";
        std::filesystem::create_directories(dir);
        auto now = std::chrono::system_clock::now();
        auto ms = std::chrono::duration_cast<std::chrono::milliseconds>(now.time_since_epoch()).count();
        std::ostringstream name;
        name << dir.string() << "/snap_" << (device.deviceId.empty() ? "device" : device.deviceId)
             << "_" << ms << ".jpg";
        cv::Mat out = frame;
        if (config_.alertImageMaxWidth > 0 && out.cols > config_.alertImageMaxWidth) {
            double scale = static_cast<double>(config_.alertImageMaxWidth) / out.cols;
            cv::resize(frame, out, cv::Size(), scale, scale);
        }
        std::vector<int> params{cv::IMWRITE_JPEG_QUALITY, config_.alertImageJpegQuality};
        if (!cv::imwrite(name.str(), out, params)) {
            LOG(WARNING) << "[抓拍] 存证落盘失败，设备=" << device.deviceId;
            return "";
        }
        return name.str();
    } catch (const std::exception& e) {
        LOG(WARNING) << "[抓拍] 存证落盘异常，设备=" << device.deviceId << " 错误=" << e.what();
        return "";
    }
}

bool SnapScheduler::grabFrame(size_t idx, cv::Mat& out) {
    // 优先 ONVIF/HTTP 快照：无需解码，避免多路 1080p 软解；失败自动回退 RTSP/子码流
    if (fetchSnapshot(idx, out)) {
        return true;
    }
    if (!ensureCapture(idx)) {
        return false;
    }
    auto& cap = caps_[idx];
    cv::Mat frame;
    if (!cap.read(frame) || frame.empty()) {
        LOG(WARNING) << "[抓拍] 读取失败，正在重开设备=" << config_.devices[idx].deviceId;
        cap.release();
        if (!ensureCapture(idx)) {
            return false;
        }
        if (!caps_[idx].read(frame) || frame.empty()) {
            return false;
        }
    }
    out = frame;
    return true;
}

void SnapScheduler::processDevice(size_t idx, const cv::Mat& frame) {
    const auto& device = config_.devices[idx];
    // 未启用 AI（enableAI=false 或模型池未就绪）时仍落盘存证：抓拍任务不能只触发不留证
    if (!pool_ || !config_.enableAI) {
        std::string path = saveEvidenceFrame(idx, frame);
        if (!path.empty()) {
            LOG(INFO) << "[抓拍] 未启用 AI，已落盘存证，设备=" << device.deviceId
                      << " 文件=" << path;
        }
        return;
    }
    int fid = frameId_.fetch_add(1, std::memory_order_relaxed);
    int inputId = static_cast<int>(idx);

    // 多模型：每帧提交全部模型，合并各模型检测结果
    const size_t modelCount = pool_->modelCount();
    for (size_t m = 0; m < modelCount; ++m) {
        pool_->submitTask(frame, static_cast<int>(m), inputId, fid);
    }
    std::vector<DetectObject> detections;
    for (size_t m = 0; m < modelCount; ++m) {
        std::vector<DetectObject> modelDets;
        if (pool_->getTargetResult(modelDets, static_cast<int>(m), inputId, fid) != 0) {
            return;
        }
        detections.insert(detections.end(), modelDets.begin(), modelDets.end());
    }

    std::vector<DetectObject> alarmDetections;
    std::string regionName = "全画面";
    const bool skipRegionGate = AlgoMqttBus::shouldPublishInferEvent();
    for (const auto& det : detections) {
        if (config_.enableAlarm && det.class_score < config_.alarmConfidenceThreshold) {
            continue;
        }
        if (!skipRegionGate) {
            int cx = (static_cast<int>(det.x1) + static_cast<int>(det.x2)) / 2;
            int cy = (static_cast<int>(det.y1) + static_cast<int>(det.y2)) / 2;
            std::string matched;
            if (!pointInRegions(config_, cx, cy, frame.cols, frame.rows, matched)) {
                continue;
            }
            regionName = matched;
        }
        alarmDetections.push_back(det);
    }

    if (!alarmDetections.empty() && alarmFn_ && config_.enableAlarm) {
        LOG(INFO) << "[抓拍] 告警，设备=" << device.deviceId
                  << " 检测数=" << alarmDetections.size()
                  << " 区域=" << regionName;
        alarmFn_(alarmDetections, regionName, device.deviceId, device.deviceName, frame);
    }
}

void SnapScheduler::loop() {
    LOG(INFO) << "[抓拍] 调度循环已启动";
    while (running_.load()) {
        std::time_t now = std::time(nullptr);
        bool fire = false;
        std::string slotKey;

        if (config_.cronExpression.empty()) {
            int interval = std::max(1, config_.frameSkip);
            if (lastIntervalFire_ == 0 || (now - lastIntervalFire_) >= interval) {
                fire = true;
                lastIntervalFire_ = now;
            }
        } else if (cronDue(now, slotKey)) {
            fire = true;
            lastSlot_ = slotKey;
            LOG(INFO) << "[抓拍] Cron 时间片触发: " << slotKey;
        }

        if (fire) {
            for (size_t i = 0; i < config_.devices.size() && running_.load(); ++i) {
                cv::Mat frame;
                if (!grabFrame(i, frame)) {
                    continue;
                }
                processDevice(i, frame);
            }
        }

        std::this_thread::sleep_for(std::chrono::milliseconds(200));
    }
    LOG(INFO) << "[抓拍] 调度循环已退出";
}

}  // namespace runtime
