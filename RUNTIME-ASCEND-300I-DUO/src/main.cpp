#include "RuntimeTarget.h"
#include "Config.h"
#include "Demuxer.h"
#include "Hardware.h"

#include <curl/curl.h>
#include <httplib.h>
#include <json/json.h>

#include <algorithm>
#include <array>
#include <atomic>
#include <chrono>
#include <condition_variable>
#include <csignal>
#include <cstring>
#include <ctime>
#include <iomanip>
#include <iostream>
#include <mutex>
#include <optional>
#include <sstream>
#include <stdexcept>
#include <string_view>
#include <thread>
#include <unistd.h>

#ifndef RUNTIME_VERSION_STR
#define RUNTIME_VERSION_STR "unknown"
#endif

namespace easyaiot::ascend {
namespace {

using Clock = std::chrono::steady_clock;
volatile std::sig_atomic_t signalStop = 0;
void onSignal(int) { signalStop = 1; }

uint64_t steadyMs() {
    return std::chrono::duration_cast<std::chrono::milliseconds>(Clock::now().time_since_epoch()).count();
}

std::string json(const Json::Value& value) {
    Json::StreamWriterBuilder writer;
    writer["indentation"] = "";
    return Json::writeString(writer, value);
}

std::string utcNow() {
    const auto now = std::chrono::system_clock::to_time_t(std::chrono::system_clock::now());
    std::tm time{};
    gmtime_r(&now, &time);
    std::ostringstream iso;
    iso << std::put_time(&time, "%Y-%m-%dT%H:%M:%SZ");
    return iso.str();
}

struct Status {
    std::atomic<bool> stop{false};
    std::atomic<uint64_t> decoded{0}, decodeErrors{0}, inferred{0}, lastDecoded{0}, inferenceUs{0};
    std::atomic<uint64_t> eventDrops{0}, eventErrors{0};
    std::mutex mutex;
    std::string latest{"{\"frame\":0,\"detections\":[]}"};

    Json::Value metrics() const {
        Json::Value value;
        value["decoded_frames"] = Json::UInt64(decoded.load());
        value["decode_errors"] = Json::UInt64(decodeErrors.load());
        value["inferred_frames"] = Json::UInt64(inferred.load());
        value["inference_us_total"] = Json::UInt64(inferenceUs.load());
        value["event_drops"] = Json::UInt64(eventDrops.load());
        value["event_errors"] = Json::UInt64(eventErrors.load());
        return value;
    }
};

class Control {
public:
    Control(const Config& config, Status& status, const std::string& soc, int deviceId,
            int deviceCount, const std::string& decodeEndpoint) {
        const auto timeout = static_cast<uint64_t>(config.timeoutMs);
        server_.new_task_queue = [] { return new httplib::ThreadPool(2, 16); };
        server_.set_read_timeout(2);
        server_.set_write_timeout(2);
        server_.set_keep_alive_max_count(1);
        server_.set_payload_max_length(4096);
        server_.Get("/health", [&status, soc, deviceId, deviceCount, decodeEndpoint, timeout](const auto&, auto& res) {
            const auto last = status.lastDecoded.load();
            const bool ready = !status.stop.load() && status.inferred.load() && steadyMs() - last <= timeout;
            Json::Value value;
            value["ok"] = ready;
            value["status"] = ready ? "ok" : "unavailable";
            value["runtime_target"] = std::string(kRuntimeTarget);
            value["soc"] = soc;
            value["device_id"] = deviceId;
            value["device_count"] = deviceCount;
            value["decode_ep"] = decodeEndpoint;
            value["preprocess_ep"] = "cann-dvpp-vpc-aipp";
            value["infer_ep"] = "cann-ascendcl";
            res.status = ready ? 200 : 503;
            res.set_content(json(value), "application/json");
        });
        server_.Get("/metrics", [&status](const auto&, auto& res) {
            res.set_content(json(status.metrics()), "application/json");
        });
        server_.Get("/detections", [&status](const auto&, auto& res) {
            std::lock_guard lock(status.mutex);
            res.set_content(status.latest, "application/json");
        });
        server_.set_pre_routing_handler(
            [&status](const httplib::Request& request, httplib::Response& response) {
                if (request.method == "POST" && request.path == "/stop") {
                    status.stop.store(true);
                    response.set_content("{\"ok\":true}", "application/json");
                    return httplib::Server::HandlerResponse::Handled;
                }
                return httplib::Server::HandlerResponse::Unhandled;
            });
        if (!server_.bind_to_port("127.0.0.1", config.controlPort)) {
            throw std::runtime_error("Cannot bind control port " + std::to_string(config.controlPort));
        }
        worker_ = std::thread([this, &status] {
            if (!server_.listen_after_bind()) status.stop.store(true);
        });
        while (!server_.is_running() && !status.stop.load()) std::this_thread::yield();
    }

    ~Control() {
        server_.stop();
        worker_.join();
    }

private:
    httplib::Server server_;
    std::thread worker_;
};

class Reporter {
public:
    Reporter(const Config& config, Status& status) : config_(config), status_(status) {
        if (config_.alertHook.empty() && config_.heartbeatUrl.empty()) return;
        if (!config_.alertHook.empty()) {
            Json::CharReaderBuilder builder;
            const std::unique_ptr<Json::CharReader> reader(builder.newCharReader());
            Json::Value labels;
            const auto& source = config_.alertClassNames;
            if (!reader->parse(source.data(), source.data() + source.size(), &labels, nullptr) ||
                !labels.isArray()) throw std::runtime_error("alarm.alert_class_names must be a JSON array");
            for (const auto& label : labels) {
                if (!label.isString()) throw std::runtime_error("Alarm class names must be strings");
                alertClasses_.push_back(label.asString());
            }
        }
        if (curl_global_init(CURL_GLOBAL_DEFAULT) != CURLE_OK) throw std::runtime_error("curl_global_init failed");
        try {
            worker_ = std::thread([this] { run(); });
        } catch (...) {
            curl_global_cleanup();
            throw;
        }
    }

    ~Reporter() {
        if (!worker_.joinable()) return;
        {
            std::lock_guard lock(mutex_);
            closing_ = true;
        }
        cv_.notify_one();
        worker_.join();
        curl_global_cleanup();
    }

    void frame(const Json::Value& frame) {
        if (!worker_.joinable()) return;
        const auto now = Clock::now();
        const bool heartbeat = !config_.heartbeatUrl.empty() && now >= nextHeartbeat_;
        Json::Value alarmDetections(Json::arrayValue);
        if (!config_.alertHook.empty() && now >= nextAlert_) {
            for (const auto& item : frame["detections"]) {
                if (alertClasses_.empty() ||
                    std::find(alertClasses_.begin(), alertClasses_.end(), item["class_name"].asString()) !=
                        alertClasses_.end()) {
                    alarmDetections.append(item);
                }
            }
        }
        if (!heartbeat && alarmDetections.empty()) return;
        std::lock_guard lock(mutex_);
        if (heartbeat) {
            nextHeartbeat_ = now + std::chrono::seconds(config_.heartbeatSec);
            heartbeatPending_ = true;
        }
        if (!alarmDetections.empty()) {
            nextAlert_ = now + std::chrono::seconds(config_.cooldownSec);
            if (alert_) ++status_.eventDrops;
            alert_ = frame;
            (*alert_)["detections"] = std::move(alarmDetections);
        }
        cv_.notify_one();
    }

private:
    struct Response {
        std::array<char, 4096> bytes{};
        size_t used{};
        bool truncated{};
    };

    static size_t capture(char* data, size_t size, size_t count, void* opaque) {
        auto& response = *static_cast<Response*>(opaque);
        const auto length = size * count;
        const auto copied = std::min(length, response.bytes.size() - response.used);
        std::memcpy(response.bytes.data() + response.used, data, copied);
        response.used += copied;
        response.truncated |= copied != length;
        return length;
    }

    static bool accepted(const Response& response) {
        if (response.truncated || response.used == 0) return true;
        Json::Value value;
        Json::CharReaderBuilder builder;
        const std::unique_ptr<Json::CharReader> reader(builder.newCharReader());
        if (!reader->parse(response.bytes.data(), response.bytes.data() + response.used, &value, nullptr) ||
            !value.isObject() || !value["code"].isInt()) return true;
        const int code = value["code"].asInt();
        return code == 0 || (code >= 200 && code < 300);
    }

    bool post(const std::string& url, const Json::Value& value, const char* messageType) {
        const std::string body = json(value);
        std::unique_ptr<CURL, decltype(&curl_easy_cleanup)> client(curl_easy_init(), curl_easy_cleanup);
        std::unique_ptr<curl_slist, decltype(&curl_slist_free_all)> headers(
            curl_slist_append(nullptr, "Content-Type: application/json"), curl_slist_free_all);
        if (!client || !headers) return false;
        curl_easy_setopt(client.get(), CURLOPT_URL, url.c_str());
        curl_easy_setopt(client.get(), CURLOPT_HTTPHEADER, headers.get());
        curl_easy_setopt(client.get(), CURLOPT_POSTFIELDS, body.data());
        curl_easy_setopt(client.get(), CURLOPT_POSTFIELDSIZE, static_cast<long>(body.size()));
        curl_easy_setopt(client.get(), CURLOPT_CONNECTTIMEOUT_MS, 1500L);
        curl_easy_setopt(client.get(), CURLOPT_TIMEOUT_MS, 3000L);
        curl_easy_setopt(client.get(), CURLOPT_NOSIGNAL, 1L);
        Response response;
        curl_easy_setopt(client.get(), CURLOPT_WRITEFUNCTION, capture);
        curl_easy_setopt(client.get(), CURLOPT_WRITEDATA, &response);
        const auto result = curl_easy_perform(client.get());
        long code{};
        curl_easy_getinfo(client.get(), CURLINFO_RESPONSE_CODE, &code);
        if (result == CURLE_OK && code >= 200 && code < 300 && accepted(response)) return true;
        std::cerr << messageType << " delivery failed, HTTP " << code << ", curl " << result << '\n';
        return false;
    }

    void run() noexcept {
        for (;;) {
            std::optional<Json::Value> alert;
            bool heartbeat = false;
            {
                std::unique_lock lock(mutex_);
                cv_.wait(lock, [&] { return closing_ || heartbeatPending_ || alert_.has_value(); });
                if (closing_ && !heartbeatPending_ && !alert_) return;
                std::swap(heartbeat, heartbeatPending_);
                alert.swap(alert_);
            }
            try {
                if (heartbeat) {
                    Json::Value body;
                    body["task_id"] = config_.taskId;
                    body["port"] = config_.controlPort;
                    body["process_id"] = static_cast<int>(getpid());
                    if (!post(config_.heartbeatUrl, body, "Heartbeat")) ++status_.eventErrors;
                }
                if (alert) {
                    Json::Value body;
                    body["task_id"] = config_.taskId;
                    body["task_type"] = "realtime";
                    body["device_id"] = config_.deviceIdText;
                    body["device_name"] = config_.deviceName;
                    body["event"] = config_.taskName;
                    body["object"] = (*alert)["detections"][Json::ArrayIndex(0)]["class_name"];
                    body["time"] = (*alert)["time"];
                    body["correlation_id"] = eventPrefix_ + "-" + (*alert)["frame"].asString();
                    body["information"] = json(*alert);
                    body["detections"] = (*alert)["detections"];
                    if (!post(config_.alertHook, body, "Alert")) ++status_.eventErrors;
                }
            } catch (const std::exception& error) {
                ++status_.eventErrors;
                std::cerr << "HTTP event delivery failed: " << error.what() << '\n';
            }
        }
    }

    const Config& config_;
    Status& status_;
    std::vector<std::string> alertClasses_;
    const std::string eventPrefix_ = std::to_string(getpid()) + "-" +
        std::to_string(std::chrono::system_clock::now().time_since_epoch().count());
    Clock::time_point nextHeartbeat_{}, nextAlert_{};
    std::mutex mutex_;
    std::condition_variable cv_;
    std::optional<Json::Value> alert_;
    bool heartbeatPending_{}, closing_{};
    std::thread worker_;
};

int run(const Config& config, Status& status) {
    const std::function<bool()> stopping = [&] { return signalStop || status.stop.load(); };
    Device device(config.deviceId);
    Vpc vpc;
    std::vector<std::unique_ptr<Model>> models;
    models.reserve(config.models.size());
    for (const auto& model : config.models) models.push_back(std::make_unique<Model>(model, device));
    Demuxer demuxer(config, stopping);
    Decoder decoder(config, demuxer.parameters(), device);
    Control control(config, status, device.soc(), config.deviceId, device.deviceCount(),
                    decoder.endpoint());
    Reporter reporter(config, status);
    std::cerr << "Ascend " << device.soc() << " " << demuxer.parameters().width << 'x'
              << demuxer.parameters().height << ", " << models.size() << " model(s), "
              << decoder.endpoint() << " decode\n";
    const Decoder::FrameHandler handle = [&](const hi_vpc_pic_info* frame) {
        if (!frame) {
            ++status.decodeErrors;
            return;
        }
        const auto frameNumber = ++status.decoded;
        status.lastDecoded.store(steadyMs());
        if ((frameNumber - 1) % config.frameSkip != 0) return;
        const auto start = Clock::now();
        for (auto& model : models) model->submit(vpc, *frame);
        Json::Value result;
        result["frame"] = Json::UInt64(frameNumber);
        result["time"] = utcNow();
        result["width"] = frame->picture_width;
        result["height"] = frame->picture_height;
        Json::Value detections(Json::arrayValue);
        for (auto& model : models) {
            for (const auto& detection : model->collect(config.confidence, config.nmsThreshold)) {
                Json::Value item;
                item["model_id"] = model->config().id;
                item["class_id"] = Json::UInt64(detection.classId);
                item["class_name"] = model->config().classes[detection.classId];
                item["confidence"] = detection.score;
                item["bbox"].append(detection.left);
                item["bbox"].append(detection.top);
                item["bbox"].append(detection.right);
                item["bbox"].append(detection.bottom);
                detections.append(std::move(item));
            }
        }
        status.inferenceUs += std::chrono::duration_cast<std::chrono::microseconds>(Clock::now() - start).count();
        ++status.inferred;
        result["detections"] = std::move(detections);
        {
            std::lock_guard lock(status.mutex);
            status.latest = json(result);
        }
        reporter.frame(result);
    };
    const auto opened = steadyMs();
    while (!stopping()) {
        const auto* packet = demuxer.next();
        if (!packet) break;
        decoder.submit(*packet, handle, stopping);
        const auto last = std::max(opened, status.lastDecoded.load());
        if (demuxer.live() && steadyMs() - last > static_cast<uint64_t>(config.timeoutMs)) {
            throw std::runtime_error("No valid DVPP output frames within ascend.timeout_ms");
        }
    }
    if (!stopping()) decoder.finish(handle, stopping);
    std::cout << json(status.metrics()) << '\n';
    if (!stopping() && status.inferred.load() == 0) throw std::runtime_error("No frames were inferred");
    status.stop.store(true);
    return 0;
}

}  // namespace
}  // namespace easyaiot::ascend

int main(int argc, char** argv) {
    using namespace easyaiot::ascend;
    if (argc == 2 && (std::string_view(argv[1]) == "--version" || std::string_view(argv[1]) == "-V")) {
        std::cout << kRuntimeModule << ' ' << RUNTIME_VERSION_STR << '\n';
        return 0;
    }
    std::signal(SIGINT, onSignal);
    std::signal(SIGTERM, onSignal);
    av_log_set_level(AV_LOG_QUIET);
    Status status;
    try {
        if (argc == 3 && std::string_view(argv[1]) == "--check-device") {
            std::size_t end{};
            const int id = std::stoi(argv[2], &end);
            if (end != std::string_view(argv[2]).size()) throw std::runtime_error("Invalid Ascend device ID");
            const Device device(id);
            const Vpc vpc;
            std::string vdecError;
            const bool vdec = probeVdec(device, vdecError);
            std::cout << "ASCEND_PREFLIGHT_OK " << device.soc()
                      << (vdec ? " VDEC_OK" : " VDEC_UNAVAILABLE " + vdecError) << '\n';
            return 0;
        }
        if (argc == 3 && std::string_view(argv[1]) == "--check-config") {
            Config::load(argv[2]);
            std::cout << "ASCEND_CONFIG_OK\n";
            return 0;
        }
        if (argc == 2) return run(Config::load(argv[1]), status);
        std::cerr << "Usage: RUNTIME <task.ini> | --check-config <task.ini> | --check-device <id> | --version\n";
        return 2;
    } catch (const std::exception& error) {
        if (signalStop || status.stop.load()) return 0;
        std::cerr << kRuntimeModule << ": " << error.what() << '\n';
        return 1;
    }
}
