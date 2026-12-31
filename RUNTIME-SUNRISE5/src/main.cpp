#include "config.h"
#include "publisher.h"
#include <opencv2/imgcodecs.hpp>
#include <opencv2/imgproc.hpp>
#include <curl/curl.h>
#include <event2/buffer.h>
#include <event2/http.h>
#include <event2/event.h>
#include <csignal>
#include <chrono>
#include <condition_variable>
#include <iostream>
#include <thread>
#include <unistd.h>
extern "C" {
#include <libavutil/log.h>
}

std::atomic<bool> running{true};
using namespace std::chrono;
using namespace std::chrono_literals;

static int64_t millis() {
    return duration_cast<milliseconds>(steady_clock::now().time_since_epoch()).count();
}

static std::string compact(const Json::Value& value) {
    Json::StreamWriterBuilder writer;
    writer["indentation"] = "";
    return Json::writeString(writer, value);
}

static bool post(const std::string& url, const Json::Value& value) {
    auto* curl = curl_easy_init();
    if (!curl) return false;
    auto* headers = curl_slist_append(nullptr, "Content-Type: application/json");
    if (!headers) {
        curl_easy_cleanup(curl);
        return false;
    }
    auto body = compact(value);
    curl_easy_setopt(curl, CURLOPT_URL, url.c_str());
    curl_easy_setopt(curl, CURLOPT_PROTOCOLS, CURLPROTO_HTTP | CURLPROTO_HTTPS);
    curl_easy_setopt(curl, CURLOPT_HTTPHEADER, headers);
    curl_easy_setopt(curl, CURLOPT_POSTFIELDS, body.c_str());
    curl_easy_setopt(curl, CURLOPT_NOSIGNAL, 1L);
    curl_easy_setopt(curl, CURLOPT_TIMEOUT_MS, 3000L);
    curl_easy_setopt(curl, CURLOPT_WRITEFUNCTION, +[](char*, size_t n, size_t size, void*) {
        return n * size;
    });
    auto code = curl_easy_perform(curl);
    long status = 0;
    curl_easy_getinfo(curl, CURLINFO_RESPONSE_CODE, &status);
    curl_slist_free_all(headers);
    curl_easy_cleanup(curl);
    if (code == CURLE_OK && status >= 200 && status < 300) return true;
    std::cerr << "HTTP delivery failed, curl=" << code << " status=" << status << std::endl;
    return false;
}

struct Runtime {
    const Config& cfg;
    Metrics metrics;
    Publisher publisher;
    std::vector<std::unique_ptr<Model>> models;
    std::mutex mutex;
    std::condition_variable wake;
    cv::Mat latest, snapshot;
    Json::Value last{Json::arrayValue}, pending;
    uint64_t overwritten = 0;
    std::atomic<std::time_t> lastDetection{0}, lastAlarm{0};
    int64_t nextAlarm = 0;
    int64_t start = millis();

    explicit Runtime(const Config& cfg) : cfg(cfg), publisher(cfg.rtmp, cfg.fps, cfg.bitrate, cfg.publish), models(cfg.loadModels()) {}

    void ingest() {
        while (running) {
            try {
                decode(cfg.url, metrics, [&](const cv::Mat& frame) {
                    if (metrics.decoded++ % cfg.skip) return;
                    std::lock_guard lock(mutex);
                    if (!latest.empty()) ++overwritten;
                    latest = frame;
                    wake.notify_all();
                });
                if (running) std::cerr << "stream ended, reconnecting\n";
            } catch (const std::exception& e) {
                if (running) std::cerr << e.what() << std::endl;
            }
            metrics.connected = false;
            if (running) ++metrics.reconnects;
            for (int i = 0; i < 20 && running; ++i) std::this_thread::sleep_for(100ms);
        }
    }

    Json::Value detect(const cv::Mat& frame) {
        Json::Value result(Json::arrayValue);
        for (const auto& model : models) {
            ++metrics.started;
            auto before = steady_clock::now();
            auto boxes = model->infer(frame, cfg.confidence);
            metrics.elapsedUs += duration_cast<microseconds>(steady_clock::now() - before).count();
            ++metrics.completed;
            for (const auto& det : boxes) {
                const auto& name = model->labels[det.label];
                if (!cfg.classes.empty() && !cfg.classes.count(name)) continue;
                std::string region;
                cv::Point2f center((det.box.x + det.box.width * .5f)/frame.cols,
                                   (det.box.y + det.box.height * .5f)/frame.rows);
                for (const auto& [id, polygon] : cfg.regions) {
                    if (cv::pointPolygonTest(polygon, center, false) >= 0) {
                        region = id;
                        break;
                    }
                }
                if (!cfg.regions.empty() && region.empty()) continue;
                Json::Value item;
                item["class_id"] = det.label;
                item["class_name"] = name;
                item["model_id"] = model->id;
                item["confidence"] = det.score;
                item["region"] = region;
                for (int coord : {det.box.x, det.box.y, det.box.br().x, det.box.br().y})
                    item["bbox"].append(coord);
                result.append(item);
            }
        }
        return result;
    }

    void process() {
        while (running) {
            cv::Mat frame;
            {
                std::unique_lock lock(mutex);
                wake.wait_for(lock, 500ms, [&] { return !running || !latest.empty(); });
                if (latest.empty()) continue;
                frame = std::move(latest);
            }
            auto objects = detect(frame);
            publisher.submit(frame, objects);
            metrics.detections += objects.size();
            if (!objects.empty()) lastDetection = std::time(nullptr);
            metrics.lastFrame = millis();
            std::lock_guard lock(mutex);
            last = objects;
            if (cfg.alarm && !last.empty() && nextAlarm <= millis() && pending.isNull()) {
                pending = objects;
                if (!cfg.imageDir.empty()) snapshot = frame;
                nextAlarm = millis() + 1000LL * cfg.cooldown;
                wake.notify_all();
            }
        }
    }

    void alarm(const Json::Value& objects, const cv::Mat& image) {
        auto now = std::time(nullptr);
        std::tm local{};
        localtime_r(&now, &local);
        char stamp[32];
        std::strftime(stamp, sizeof stamp, "%Y-%m-%d %H:%M:%S", &local);
        auto uid = std::to_string(getpid()) + "_" + std::to_string(g_get_real_time());
        std::string path;
        if (!cfg.imageDir.empty()) {
            path = cfg.imageDir + "/sunrise5_" + uid + ".jpg";
            if (g_mkdir_with_parents(cfg.imageDir.c_str(), 0750) || !cv::imwrite(path, image))
                throw std::runtime_error("cannot write alarm image");
        }
        Json::Value body, info;
        body["task_id"] = info["task_id"] = cfg.task;
        body["device_id"] = cfg.device;
        body["device_name"] = cfg.get("video_task", "device_name", cfg.device);
        body["task_type"] = "realtime";
        body["event"] = cfg.get("video_task", "algorithm_name", "detection");
        body["object"] = objects[0]["class_name"];
        body["region"] = info["region"] = objects[0]["region"];
        body["time"] = stamp;
        body["correlation_id"] = cfg.task + "_" + uid;
        body["image_path"] = path;
        info["detection_count"] = objects.size();
        info["detections"] = objects;
        body["information"] = compact(info);
        if (cfg.get("video_task", "compute_node_id") != "")
            body["compute_node_id"] = cfg.get("video_task", "compute_node_id");
        if (!cfg.hook.empty() && !post(cfg.hook, body)) ++metrics.failures;
        else {
            ++metrics.alarms;
            lastAlarm = std::time(nullptr);
        }
        std::cout << compact(body) << std::endl;
    }

    void callbacks() {
        int64_t nextHeartbeat = 0;
        while (running) {
            Json::Value objects;
            cv::Mat frame;
            {
                std::unique_lock lock(mutex);
                wake.wait_for(lock, 500ms, [&] { return !running || !pending.isNull(); });
                objects.swap(pending);
                frame = std::move(snapshot);
            }
            if (!objects.isNull()) {
                try { alarm(objects, frame); }
                catch (const std::exception& e) {
                    ++metrics.failures;
                    std::cerr << e.what() << std::endl;
                }
            }
            if (!cfg.heartbeat.empty() && millis() >= nextHeartbeat && (healthy() || millis() - start >= 10000)) {
                Json::Value data;
                data["task_id"] = cfg.task;
                data["port"] = cfg.port;
                data["process_id"] = getpid();
                data["device_id"] = cfg.device;
                data["log_path"] = cfg.get("video_task", "log_path");
                data["server_ip"] = cfg.get("video_task", "server_ip");
                data["node_id"] = cfg.get("video_task", "compute_node_id");
                Json::Value stream;
                stream["device_id"] = cfg.device;
                stream["source_mode"] = "direct";
                if (!healthy()) {
                    stream["status"] = "source_waiting";
                } else {
                    stream["status"] = publisher.streaming ? "publishing" : "inferencing";
                    auto age = std::max<int64_t>(0, millis() - metrics.lastFrame.load());
                    stream["last_frame_time"] = Json::Int64(std::time(nullptr) - age/1000);
                }
                if (lastDetection) stream["last_detection_time"] = Json::Int64(lastDetection);
                if (lastAlarm) stream["last_alert_time"] = Json::Int64(lastAlarm);
                data["stream_runtime"].append(stream);
                if (!post(cfg.heartbeat, data)) ++metrics.failures;
                nextHeartbeat = millis() + 1000LL * cfg.interval;
            }
        }
    }

    bool healthy() const {
        auto stamp = metrics.lastFrame.load();
        return metrics.connected && stamp && millis() - stamp < 10000;
    }

    Json::Value health() {
        Json::Value data;
        data["status"] = healthy() ? "ok" : "waiting";
        data["service"] = "RUNTIME-SUNRISE5";
        data["task_id"] = cfg.task;
        data["task_type"] = "realtime";
        data["streaming"] = publisher.streaming.load();
        data["platform"] = "sunrise5";
        data["decode_ep"] = "hb_mm_mc";
        data["encode_ep"] = publisher.streaming ? "h264_vpu" : "none";
        data["zero_copy"] = false;
        data["infer_ep"] = "BPU";
        data["decoder"] = "hb_mm_mc";
        data["model_count"] = unsigned(models.size());
        auto& m = data["metrics"];
        m["frames_published"] = Json::UInt64(publisher.sent);
        m["rtmp_errors"] = Json::UInt64(publisher.errors);
        m["packets_in"] = Json::UInt64(metrics.packets);
        m["frames_decoded"] = Json::UInt64(metrics.decoded);
        m["infer_in"] = Json::UInt64(metrics.started);
        m["infer_out"] = Json::UInt64(metrics.completed);
        m["bpu_completed"] = m["infer_out"];
        m["detections"] = Json::UInt64(metrics.detections);
        m["alarms_emitted"] = Json::UInt64(metrics.alarms);
        m["http_errors"] = Json::UInt64(metrics.failures);
        m["reconnects"] = Json::UInt64(metrics.reconnects);
        m["avg_infer_ms"] = metrics.elapsedUs / (1000. * std::max<uint64_t>(1, metrics.completed));
        m["infer_fps"] = metrics.completed * 1000. / std::max<int64_t>(1, millis() - start);
        m["last_infer_age_ms"] = metrics.lastFrame ? millis() - metrics.lastFrame : -1;
        std::lock_guard lock(mutex);
        m["frames_dropped"] = Json::UInt64(overwritten);
        data["detections"] = last;
        return data;
    }
};

static void healthRequest(evhttp_request* req, void* arg) {
    auto& runtime = *static_cast<Runtime*>(arg);
    std::string uri = evhttp_request_get_uri(req);
    bool change = uri == "/control/streaming/start" || uri == "/control/streaming/stop";
    if (evhttp_request_get_command(req) != (change ? EVHTTP_REQ_POST : EVHTTP_REQ_GET)) {
        evhttp_send_error(req, 405, nullptr);
        return;
    }
    Json::Value response;
    if (uri == "/health") response = runtime.health();
    else {
        response["success"] = !change || runtime.publisher.toggle(uri == "/control/streaming/start");
        response["streaming"] = runtime.publisher.streaming.load();
        response["enabled"] = runtime.publisher.enabled.load();
        response["taskId"] = runtime.cfg.task;
    }
    std::string body = compact(response);
    auto* buf = evhttp_request_get_output_buffer(req);
    evbuffer_add(buf, body.data(), body.size());
    evhttp_add_header(evhttp_request_get_output_headers(req), "Content-Type", "application/json");
    if (response.get("success", true).asBool()) evhttp_send_reply(req, 200, "OK", buf);
    else evhttp_send_reply(req, 409, "Missing RTMP output", buf);
}

static void serve(Runtime& runtime) {
    std::unique_ptr<event_base, decltype(&event_base_free)> base(event_base_new(), event_base_free);
    if (!base) throw std::runtime_error("event_base_new failed");
    std::unique_ptr<evhttp, decltype(&evhttp_free)> http(evhttp_new(base.get()), evhttp_free);
    if (!http || evhttp_bind_socket(http.get(), "127.0.0.1", runtime.cfg.port))
        throw std::runtime_error("cannot bind local control_port");
    evhttp_set_timeout(http.get(), 3);
    evhttp_set_max_body_size(http.get(), 4096);
    evhttp_set_cb(http.get(), "/health", healthRequest, &runtime);
    for (auto* uri : {"/control/streaming/start", "/control/streaming/stop", "/control/streaming/status"})
        evhttp_set_cb(http.get(), uri, healthRequest, &runtime);
    std::thread output(&Publisher::run, &runtime.publisher);
    std::thread reader(&Runtime::ingest, &runtime);
    std::thread sender(&Runtime::callbacks, &runtime);
    std::thread control([&] {
        while (running) {
            timeval timeout{0, 250000};
            event_base_loopexit(base.get(), &timeout);
            if (event_base_dispatch(base.get()) < 0) running = false;
        }
    });
    std::exception_ptr failure;
    try { runtime.process(); }
    catch (...) { failure = std::current_exception(); }
    running = false;
    runtime.wake.notify_all();
    output.join();
    reader.join();
    sender.join();
    control.join();
    if (failure) std::rethrow_exception(failure);
}

int main(int argc, char** argv) {
    if (argc == 2 && std::string(argv[1]) == "--version") {
        std::cout << "RUNTIME-SUNRISE5 1.0.0\n";
        return 0;
    }
    if (argc != 2 && !(argc == 3 && std::string(argv[1]) == "--check-model")) {
        std::cerr << "Usage: RUNTIME [--check-model] task.ini\n";
        return 2;
    }
    std::signal(SIGINT, [](int) { running = false; });
    std::signal(SIGTERM, [](int) { running = false; });
    std::signal(SIGPIPE, SIG_IGN);
    av_log_set_level(AV_LOG_QUIET);  // FFmpeg diagnostics can include camera credentials.
    cv::setNumThreads(2);
    try {
        check(curl_global_init(CURL_GLOBAL_DEFAULT), "curl");
        Config config(argv[argc-1]);
        Runtime runtime(config);
        if (argc == 3) {
            auto result = runtime.detect(cv::Mat(640, 640, CV_8UC3, cv::Scalar::all(114)));
            std::cout << "SUNRISE5_BPU_OK models=" << runtime.models.size() << std::endl;
        } else {
            serve(runtime);
        }
    } catch (const std::exception& error) {
        std::cerr << "SUNRISE5: " << error.what() << std::endl;
        return 1;
    }
    curl_global_cleanup();
}
