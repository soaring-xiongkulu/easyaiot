#include "Pipeline.h"

#include "SvpEngine.h"

#include <json/json.h>

#include <arpa/inet.h>
#include <netinet/in.h>
#include <sys/select.h>
#include <sys/socket.h>
#include <unistd.h>

#include <algorithm>
#include <chrono>
#include <cmath>
#include <ctime>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <utility>

namespace easyaiot::hisi {
namespace {

std::string compactJson(const Json::Value& value) {
    Json::FastWriter writer;
    std::string output = writer.write(value);
    while (!output.empty() && (output.back() == '\n' || output.back() == '\r')) output.pop_back();
    return output;
}

std::vector<Detection> mapModelToSource(const std::vector<Detection>& input,
                                        int sourceWidth, int sourceHeight) {
    if (sourceWidth <= 0 || sourceHeight <= 0) return input;
    const float modelW = static_cast<float>(SvpRuntime::kModelWidth);
    const float modelH = static_cast<float>(SvpRuntime::kModelHeight);
    const float scale = std::min(modelW / sourceWidth, modelH / sourceHeight);
    const float padX = (modelW - sourceWidth * scale) / 2.0F;
    const float padY = (modelH - sourceHeight * scale) / 2.0F;
    std::vector<Detection> output;
    output.reserve(input.size());
    for (auto detection : input) {
        detection.x1 = std::clamp((detection.x1 - padX) / scale, 0.0F, static_cast<float>(sourceWidth));
        detection.y1 = std::clamp((detection.y1 - padY) / scale, 0.0F, static_cast<float>(sourceHeight));
        detection.x2 = std::clamp((detection.x2 - padX) / scale, 0.0F, static_cast<float>(sourceWidth));
        detection.y2 = std::clamp((detection.y2 - padY) / scale, 0.0F, static_cast<float>(sourceHeight));
        if (detection.x2 > detection.x1 && detection.y2 > detection.y1) {
            output.push_back(std::move(detection));
        }
    }
    return output;
}

std::vector<Detection> mapSourceToOutput(const std::vector<Detection>& input,
                                         int sourceWidth, int sourceHeight,
                                         int outputWidth, int outputHeight) {
    if (sourceWidth <= 0 || sourceHeight <= 0) return {};
    const float sx = static_cast<float>(outputWidth) / sourceWidth;
    const float sy = static_cast<float>(outputHeight) / sourceHeight;
    std::vector<Detection> output;
    output.reserve(input.size());
    for (auto detection : input) {
        detection.x1 = std::clamp(detection.x1 * sx, 0.0F, static_cast<float>(outputWidth));
        detection.y1 = std::clamp(detection.y1 * sy, 0.0F, static_cast<float>(outputHeight));
        detection.x2 = std::clamp(detection.x2 * sx, 0.0F, static_cast<float>(outputWidth));
        detection.y2 = std::clamp(detection.y2 * sy, 0.0F, static_cast<float>(outputHeight));
        if (detection.x2 > detection.x1 && detection.y2 > detection.y1) {
            output.push_back(std::move(detection));
        }
    }
    return output;
}
}  // namespace

Pipeline::Pipeline(RuntimeConfig config)
    : config_(std::move(config)), eventBus_(config_),
      resultRing_(static_cast<std::size_t>(config_.resultQueueDepth)) {
    encoderEnabled_ = config_.enableRtmp;
    deviceName_ = config_.runtimeTarget + "-svp";
    media_ = std::make_unique<HisiMedia>(config_);
}

Pipeline::~Pipeline() { stop(); }

void Pipeline::start() {
    bool expected = false;
    if (!started_.compare_exchange_strong(expected, true)) return;
    media_->validateHardware();
    media_->start();
    if (encoderEnabled_) {
        encoder_ = std::make_unique<RtmpEncoder>(config_);
        encoder_->validateHardware();
    }
    running_.store(true);
    startedAt_ = std::chrono::steady_clock::now();
    inferThread_ = std::thread(&Pipeline::inferLoop, this);
    if (encoderEnabled_) encodeThread_ = std::thread(&Pipeline::encodeLoop, this);
    emitThread_ = std::thread(&Pipeline::emitLoop, this);
    heartbeatThread_ = std::thread(&Pipeline::heartbeatLoop, this);
    controlThread_ = std::thread(&Pipeline::controlLoop, this);
}

void Pipeline::stop() {
    if (!started_.exchange(false)) return;
    running_.store(false);
    if (inferThread_.joinable()) inferThread_.join();
    if (encodeThread_.joinable()) encodeThread_.join();
    resultRing_.close();
    if (emitThread_.joinable()) emitThread_.join();
    if (heartbeatThread_.joinable()) heartbeatThread_.join();
    if (controlThread_.joinable()) controlThread_.join();
    if (encoder_) encoder_->close();
    media_->stop();
}

void Pipeline::inferLoop() {
    try {
        SvpRuntime runtime(config_);
        runtime.initialize();
        modelBytes_.store(runtime.modelBytes());
        std::vector<std::uint8_t> nv12;
        std::uint64_t sequence = 0;
        while (running_.load() && media_->running()) {
            if (!media_->acquireInferFrame(nv12, 100)) continue;
            ++sequence;
            metrics_.decoded.fetch_add(1);
            metrics_.lastFrameTime.store(static_cast<std::int64_t>(std::time(nullptr)));
            if ((sequence - 1) % static_cast<std::uint64_t>(config_.frameSkip) != 0) continue;

            const auto started = std::chrono::steady_clock::now();
            auto rawDetections = runtime.infer(nv12.data(), nv12.size());
            const double elapsed = std::chrono::duration<double, std::milli>(
                std::chrono::steady_clock::now() - started).count();

            int sourceWidth = 0;
            int sourceHeight = 0;
            media_->sourceSize(sourceWidth, sourceHeight);
            auto detections = mapModelToSource(rawDetections, sourceWidth, sourceHeight);

            metrics_.lastInferenceMs.store(elapsed);
            metrics_.inferred.fetch_add(1);
            metrics_.detections.fetch_add(detections.size());
            {
                std::lock_guard<std::mutex> lock(overlayMutex_);
                overlayDetections_ =
                    std::make_shared<const std::vector<Detection>>(detections);
            }
            FrameResult result;
            result.sequence = sequence;
            result.detections = std::move(detections);
            result.inferenceMs = elapsed;
            bool dropped = false;
            if (resultRing_.pushDropOldest(std::move(result), &dropped) && dropped) {
                metrics_.resultDrops.fetch_add(1);
            }
        }
        runtime.shutdown();
    } catch (const std::exception& error) {
        metrics_.errors.fetch_add(1);
        std::cerr << "[HISI SVP] " << error.what() << '\n';
        running_.store(false);
    }
}

void Pipeline::encodeLoop() {
    if (!encoder_) return;
    while (running_.load()) {
        if (!media_->vencEnabled()) {
            std::this_thread::sleep_for(std::chrono::milliseconds(50));
            continue;
        }
        std::shared_ptr<const std::vector<Detection>> detections;
        {
            std::lock_guard<std::mutex> lock(overlayMutex_);
            detections = overlayDetections_;
        }
        int sourceWidth = 0;
        int sourceHeight = 0;
        media_->sourceSize(sourceWidth, sourceHeight);
        std::vector<Detection> outputDetections;
        if (detections && !detections->empty()) {
            outputDetections = mapSourceToOutput(
                *detections, sourceWidth, sourceHeight,
                config_.outputWidth, config_.outputHeight);
        }
        try {
            if (media_->encodeFrame(outputDetections, config_.drawOverlay, 50)) {
                metrics_.encodedFrames.fetch_add(1);
            }
        } catch (const std::exception& error) {
            metrics_.errors.fetch_add(1);
            std::cerr << "[HISI VENC] " << error.what() << '\n';
            std::this_thread::sleep_for(std::chrono::milliseconds(10));
        }
        std::vector<std::uint8_t> packet;
        while (running_.load() && media_->nextVencPacket(packet, 0)) {
            if (encoder_->push(packet)) {
                metrics_.encoded.fetch_add(1);
            }
        }
    }
}

std::string Pipeline::makeAlertJson(const FrameResult& result) const {
    Json::Value detections(Json::arrayValue);
    for (const auto& detection : result.detections) {
        Json::Value item;
        item["class_name"] = detection.className;
        item["confidence"] = detection.score;
        item["class_id"] = detection.classId;
        item["model_id"] = detection.modelId;
        Json::Value box(Json::arrayValue);
        box.append(static_cast<int>(detection.x1));
        box.append(static_cast<int>(detection.y1));
        box.append(static_cast<int>(detection.x2));
        box.append(static_cast<int>(detection.y2));
        item["bbox"] = box;
        detections.append(std::move(item));
    }
    Json::Value information;
    information["task_id"] = config_.taskId;
    information["runtime"] = deviceName_;
    information["soc"] = config_.runtimeTarget;
    information["device_id"] = config_.deviceId;
    information["inference_ms"] = result.inferenceMs;
    information["detections"] = std::move(detections);
    Json::Value alert;
    alert["object"] = result.detections.empty() ? "object" : result.detections.front().className;
    alert["event"] = config_.algorithmName;
    alert["device_id"] = config_.deviceIdText;
    alert["device_name"] = config_.deviceName;
    alert["task_type"] = "realtime";
    alert["task_id"] = config_.taskId;
    alert["correlation_id"] = std::to_string(config_.taskId) + "_" + std::to_string(result.sequence);
    alert["time"] = nowIso();
    alert["image_path"] = "";
    alert["region"] = "";
    alert["information"] = compactJson(information);
    return compactJson(alert);
}

void Pipeline::emitLoop() {
    while (running_.load() || resultRing_.size() > 0) {
        FrameResult result;
        if (!resultRing_.pop(result)) continue;
        if (!config_.enableAlarm || result.detections.empty()) continue;
        const auto now = std::chrono::steady_clock::now();
        if (lastAlertAt_ != std::chrono::steady_clock::time_point{} &&
            now - lastAlertAt_ < std::chrono::seconds(config_.cooldownSec)) {
            continue;
        }
        lastAlertAt_ = now;
        if (eventBus_.publishAlert(makeAlertJson(result))) {
            metrics_.alerts.fetch_add(1);
        }
    }
}

void Pipeline::heartbeatLoop() {
    while (running_.load()) {
        Json::Value stream;
        stream["device_id"] = config_.deviceIdText;
        stream["status"] = media_->running() ? "running" : "stopped";
        stream["source_mode"] = "mpp-vdec-vpss-svp";
        stream["decode_ep"] = media_->decoderName();
        stream["infer_ep"] = "svp-acl-om";
        stream["encode_ep"] = encoderEnabled_ ? media_->encoderName() + "-rtmp" : "disabled";
        stream["stream_key"] = "task_" + std::to_string(config_.taskId) + "_" + config_.deviceIdText;
        stream["last_frame_time"] = static_cast<Json::Int64>(metrics_.lastFrameTime.load());
        Json::Value streams(Json::arrayValue);
        streams.append(std::move(stream));
        Json::Value heartbeat;
        heartbeat["task_id"] = config_.taskId;
        heartbeat["port"] = config_.controlPort;
        heartbeat["process_id"] = static_cast<int>(::getpid());
        heartbeat["log_path"] = config_.logPath;
        heartbeat["runtime_target"] = config_.runtimeTarget;
        heartbeat["stream_runtime"] = std::move(streams);
        heartbeat["total_frames"] = static_cast<Json::UInt64>(metrics_.inferred.load());
        heartbeat["total_detections"] = static_cast<Json::UInt64>(metrics_.detections.load());
        eventBus_.postHeartbeat(compactJson(heartbeat));
        for (int tick = 0; tick < config_.heartbeatIntervalSec * 10 && running_.load(); ++tick) {
            std::this_thread::sleep_for(std::chrono::milliseconds(100));
        }
    }
}

std::string Pipeline::healthJson() const {
    int sourceWidth = 0;
    int sourceHeight = 0;
    media_->sourceSize(sourceWidth, sourceHeight);
    Json::Value root;
    root["status"] = running_.load() ? "ok" : "stopping";
    root["runtime"] = "RUNTIME-HI3519DV500";
    root["target"] = config_.runtimeTarget;
    root["soc"] = config_.runtimeTarget;
    root["device"] = deviceName_;
    root["device_id"] = config_.deviceId;
    root["decode_ep"] = media_->decoderName();
    root["preprocess_ep"] = "vpss-640x640-letterbox";
    root["infer_ep"] = "svp-acl-om";
    root["encode_ep"] = encoderEnabled_ ? media_->encoderName() + "-rtmp" : "disabled";
    root["rtmp_enabled"] = encoderEnabled_;
    root["preallocate"] = config_.preallocate;
    root["infer_streams"] = config_.inferStreams;
    root["decoder_surfaces"] = config_.decoderSurfaces;
    root["output_width"] = config_.outputWidth;
    root["output_height"] = config_.outputHeight;
    root["bitrate_kbps"] = config_.bitrateKbps;
    root["source_width"] = sourceWidth;
    root["source_height"] = sourceHeight;
    root["model_bytes"] = static_cast<Json::UInt64>(modelBytes_.load());
    root["uptime_sec"] = static_cast<Json::Int64>(
        std::chrono::duration_cast<std::chrono::seconds>(
            std::chrono::steady_clock::now() - startedAt_).count());
    root["decoded"] = static_cast<Json::UInt64>(metrics_.decoded.load());
    root["inferred"] = static_cast<Json::UInt64>(metrics_.inferred.load());
    root["detections"] = static_cast<Json::UInt64>(metrics_.detections.load());
    root["alerts"] = static_cast<Json::UInt64>(metrics_.alerts.load());
    root["encoded_frames"] = static_cast<Json::UInt64>(metrics_.encodedFrames.load());
    root["encoded"] = static_cast<Json::UInt64>(metrics_.encoded.load());
    root["result_drops"] = static_cast<Json::UInt64>(metrics_.resultDrops.load());
    root["errors"] = static_cast<Json::UInt64>(metrics_.errors.load());
    root["last_inference_ms"] = metrics_.lastInferenceMs.load();
    return compactJson(root);
}

void Pipeline::controlLoop() {
    const int server = ::socket(AF_INET, SOCK_STREAM, 0);
    if (server < 0) return;
    int reuse = 1;
    setsockopt(server, SOL_SOCKET, SO_REUSEADDR, &reuse, sizeof(reuse));
    sockaddr_in address{};
    address.sin_family = AF_INET;
    address.sin_addr.s_addr = htonl(INADDR_ANY);
    address.sin_port = htons(static_cast<std::uint16_t>(config_.controlPort));
    if (::bind(server, reinterpret_cast<sockaddr*>(&address), sizeof(address)) != 0 ||
        ::listen(server, 8) != 0) {
        ::close(server);
        return;
    }
    while (running_.load()) {
        fd_set set;
        FD_ZERO(&set);
        FD_SET(server, &set);
        timeval timeout{0, 250000};
        if (::select(server + 1, &set, nullptr, nullptr, &timeout) <= 0) continue;
        const int client = ::accept(server, nullptr, nullptr);
        if (client < 0) continue;
        char request[2048]{};
        const auto count = ::recv(client, request, sizeof(request) - 1, 0);
        const std::string line = count > 0 ? std::string(request, static_cast<std::size_t>(count)) : "";
        const bool stopRequested = line.rfind("POST /stop", 0) == 0;
        const bool known = line.rfind("GET /health", 0) == 0 ||
                           line.rfind("GET /metrics", 0) == 0 || stopRequested;
        const std::string body = known ? healthJson() : "{\"error\":\"not found\"}";
        const std::string response = "HTTP/1.1 " + std::string(known ? "200 OK" : "404 Not Found") +
            "\r\nContent-Type: application/json\r\nConnection: close\r\nContent-Length: " +
            std::to_string(body.size()) + "\r\n\r\n" + body;
        ::send(client, response.data(), response.size(), MSG_NOSIGNAL);
        ::close(client);
        if (stopRequested) running_.store(false);
    }
    ::close(server);
}

std::string Pipeline::nowIso() {
    const auto now = std::chrono::system_clock::now();
    const auto time = std::chrono::system_clock::to_time_t(now);
    std::tm value{};
    gmtime_r(&time, &value);
    std::ostringstream output;
    output << std::put_time(&value, "%Y-%m-%dT%H:%M:%SZ");
    return output.str();
}

}  // namespace easyaiot::hisi
