#include "Config.h"
#include "RuntimeTarget.h"

#include <array>
#include <charconv>
#include <cmath>
#include <filesystem>
#include <fstream>
#include <map>
#include <stdexcept>

namespace easyaiot::ascend {
namespace {

std::string trim(const std::string& value) {
    const auto first = value.find_first_not_of(" \t\r\n");
    return first == std::string::npos
        ? std::string{} : value.substr(first, value.find_last_not_of(" \t\r\n") - first + 1);
}

bool startsWith(const std::string& value, const char* prefix) {
    return value.rfind(prefix, 0) == 0;
}

class Ini {
public:
    explicit Ini(const std::string& path) {
        std::ifstream file(path);
        if (!file) throw std::runtime_error("Cannot open task INI: " + path);
        std::string section;
        std::string line;
        std::size_t number = 0;
        while (std::getline(file, line)) {
            ++number;
            line = trim(line);
            if (line.empty() || line.front() == '#' || line.front() == ';') continue;
            if (line.front() == '[' && line.back() == ']') {
                section = trim(line.substr(1, line.size() - 2));
                continue;
            }
            const auto equal = line.find('=');
            if (section.empty() || equal == std::string::npos || trim(line.substr(0, equal)).empty()) {
                throw std::runtime_error("Invalid INI line " + std::to_string(number));
            }
            const auto key = section + "." + trim(line.substr(0, equal));
            if (!values_.emplace(key, trim(line.substr(equal + 1))).second) {
                throw std::runtime_error("Duplicate INI key: " + key);
            }
        }
    }

    std::string get(const std::string& key, const std::string& fallback = {}) const {
        const auto it = values_.find(key);
        return it == values_.end() ? fallback : it->second;
    }

    int integer(const std::string& key, int fallback, int min, int max) const {
        const auto value = get(key, std::to_string(fallback));
        int parsed{};
        const auto result = std::from_chars(value.data(), value.data() + value.size(), parsed);
        if (result.ec != std::errc{} || result.ptr != value.data() + value.size() ||
            parsed < min || parsed > max) {
            throw std::runtime_error("Invalid integer: " + key);
        }
        return parsed;
    }

    float threshold(const std::string& key, float fallback) const {
        const auto value = get(key, std::to_string(fallback));
        std::size_t end{};
        const float parsed = std::stof(value, &end);
        if (end != value.size() || !std::isfinite(parsed) || parsed <= 0 || parsed > 1) {
            throw std::runtime_error("Invalid threshold: " + key);
        }
        return parsed;
    }

    bool enabled(const std::string& key, bool fallback = false) const {
        const auto value = get(key, fallback ? "true" : "false");
        if (value == "true" || value == "1") return true;
        if (value == "false" || value == "0") return false;
        throw std::runtime_error("Expected true or false: " + key);
    }

    const auto& entries() const { return values_; }

private:
    std::map<std::string, std::string> values_;
};

std::string filePath(const std::filesystem::path& directory, const std::string& value,
                     const std::string& key) {
    const auto path = (directory / value).lexically_normal();
    if (value.empty() || !std::filesystem::is_regular_file(path)) {
        throw std::runtime_error("File required for " + key + ": " + path.string());
    }
    return path.string();
}

std::vector<std::string> loadClasses(const std::string& path) {
    std::ifstream file(path);
    if (!file) throw std::runtime_error("Cannot read class names: " + path);
    std::vector<std::string> labels;
    std::string line;
    while (std::getline(file, line)) {
        line = trim(line);
        if (line.empty()) continue;
        if (labels.size() == 4096) throw std::runtime_error("Too many class names: " + path);
        labels.push_back(std::move(line));
    }
    if (labels.empty()) throw std::runtime_error("No class names in " + path);
    return labels;
}

std::string httpUrl(const Ini& ini, const char* key) {
    const auto value = ini.get(key);
    if (!value.empty() && !startsWith(value, "http://") && !startsWith(value, "https://")) {
        throw std::runtime_error("Expected HTTP(S) URL: " + std::string(key));
    }
    return value;
}

}  // namespace

Config Config::load(const std::string& path) {
    const Ini ini(path);
    const auto target = ini.get("task.target");
    // Atlas 300V shares this runtime module (SoC Ascend310P3) and keeps its
    // product-specific task target for VIDEO selection and model resolution.
    if (!target.empty() && target != "ascend" && target != kRuntimeTarget && target != "ascend300v") {
        throw std::runtime_error("INI targets " + target + "; expected " +
                                 std::string(kRuntimeTarget) + " or ascend300v");
    }
    const auto directory = std::filesystem::canonical(path).parent_path();
    Config config;
    const auto source = ini.get("video.rtsp_url");
    if (startsWith(source, "rtsp://") || startsWith(source, "rtsps://")) {
        config.source = source;
    } else {
        config.source = filePath(directory, source, "video.rtsp_url");
    }

    if (!ini.enabled("ai.enable", true) || ini.get("video_task.task_type", "realtime") != "realtime" ||
        ini.enabled("features.enable_rtmp")) {
        throw std::runtime_error("Ascend tasks require realtime inference with features.enable_rtmp=false");
    }

    constexpr int maxModels = 16;
    std::array<bool, maxModels> configured{};
    for (int index = 0; index < maxModels; ++index) {
        const auto suffix = index == 0 ? std::string{} : "_" + std::to_string(index);
        configured[index] = !ini.get("ai.model_path" + suffix).empty();
        if (!configured[index]) continue;
        const auto model = filePath(directory, ini.get("ai.model_path" + suffix), "ai.model_path" + suffix);
        if (std::filesystem::path(model).extension() != ".om") {
            throw std::runtime_error("Expected an ATC .om model: " + model);
        }
        const auto names = filePath(directory, ini.get("ai.classes_path" + suffix), "ai.classes_path" + suffix);
        config.models.push_back({model, loadClasses(names), ini.integer("ai.model_id" + suffix, index == 0 ? -2 : index, -2, 2147483647)});
    }
    if (!configured.front()) throw std::runtime_error("Missing ai.model_path");
    for (const auto& [key, value] : ini.entries()) {
        (void)value;
        for (const std::string prefix : {"ai.model_path_", "ai.classes_path_", "ai.model_id_"}) {
            if (!startsWith(key, prefix.c_str())) continue;
            const auto suffix = key.substr(prefix.size());
            int index{};
            const auto parsed = std::from_chars(suffix.data(), suffix.data() + suffix.size(), index);
            if (parsed.ec != std::errc{} || suffix != std::to_string(index) ||
                index < 1 || index >= maxModels || !configured[index]) {
                throw std::runtime_error("Invalid or unpaired model option: " + key);
            }
        }
    }
    config.deviceId = ini.integer("ascend.device_id", 0, 0, 255);
    config.decoder = ini.get("ascend.decoder", "auto");
    if (config.decoder != "auto" && config.decoder != "dvpp" && config.decoder != "ffmpeg") {
        throw std::runtime_error("Invalid decoder: ascend.decoder");
    }
    config.vdecChannel = ini.get("ascend.vdec_channel") == "auto"
        ? -1 : ini.integer("ascend.vdec_channel", 0, 0, kDecoderChannels - 1);
    config.decodeBuffers = ini.integer("ascend.decode_buffers", 20, 8, 32);
    config.packetLimitMiB = ini.integer("ascend.packet_limit_mib", 2, 1, 16);
    config.timeoutMs = ini.integer("ascend.timeout_ms", 10000, 1000, 60000);
    config.frameSkip = ini.integer("ai.frame_skip", 1, 1, 1000);
    config.controlPort = ini.integer("task.control_port", 8200, 1, 65535);
    config.taskId = ini.integer("task.id", 0, 0, 2147483647);
    config.deviceIdText = ini.get("video_task.device_id");
    config.deviceName = ini.get("video_task.device_name", config.deviceIdText);
    config.taskName = ini.get("video_task.algorithm_name", "yolo");
    config.confidence = ini.threshold("alarm.confidence_threshold", 0.5F);
    config.nmsThreshold = ini.threshold("ai.nms_threshold", 0.45F);
    config.cooldownSec = ini.integer("alarm.cooldown_time", 30, 0, 86400);
    config.heartbeatSec = ini.integer("video_task.heartbeat_interval_sec", 10, 1, 3600);
    config.heartbeatUrl = httpUrl(ini, "video_task.heartbeat_url");
    config.alertClassNames = ini.get("alarm.alert_class_names", "[]");
    if (ini.enabled("alarm.enable", ini.enabled("features.enable_alarm"))) {
        config.alertHook = httpUrl(ini, "alarm.alert_hook_url");
        if (config.alertHook.empty()) throw std::runtime_error("Missing alarm.alert_hook_url");
    }
    if (!config.alertHook.empty() && config.deviceIdText.empty()) {
        throw std::runtime_error("HTTP alerts require video_task.device_id");
    }
    if (!config.heartbeatUrl.empty() && config.taskId == 0) {
        throw std::runtime_error("VIDEO heartbeat requires a positive task.id");
    }
    return config;
}

}  // namespace easyaiot::ascend
