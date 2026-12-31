#pragma once
#include "runtime.h"
#include <glib.h>
#include <set>
#include <sstream>

inline Json::Value parseJson(const std::string& raw) {
    Json::Value value;
    std::istringstream input(raw);
    std::string errors;
    if (!Json::parseFromStream(Json::CharReaderBuilder{}, input, &value, &errors))
        throw std::runtime_error("invalid JSON field: " + errors);
    return value;
}

struct Config {
    std::unique_ptr<GKeyFile, decltype(&g_key_file_free)> ini{g_key_file_new(), g_key_file_free};
    std::string get(const char* section, const std::string& key, std::string fallback = "") const {
        auto* raw = g_key_file_get_value(ini.get(), section, key.c_str(), nullptr);
        if (!raw) return fallback;
        std::string value = g_strstrip(raw);
        g_free(raw);
        return value;
    }
    int number(const char* section, const char* key, int fallback, int low, int high) const {
        auto raw = get(section, key, std::to_string(fallback));
        size_t length = 0;
        int value = std::stoi(raw, &length);
        if (length != raw.size() || value < low || value > high)
            throw std::runtime_error(std::string("invalid ") + key);
        return value;
    }
    std::string url, task, device, hook, heartbeat, imageDir, rtmp;
    int fps, bitrate;
    bool publish;
    int port, skip, cooldown, interval;
    float confidence;
    bool alarm;
    std::set<std::string> classes;
    std::vector<std::pair<std::string, std::vector<cv::Point2f>>> regions;

    explicit Config(const char* path) {
        GError* error = nullptr;
        if (!g_key_file_load_from_file(ini.get(), path, G_KEY_FILE_NONE, &error)) {
            std::string reason = error->message;
            g_error_free(error);
            throw std::runtime_error(reason);
        }
        url = get("video", "rtsp_url");
        rtmp = get("video", "rtmp_url");
        publish = get("features", "enable_rtmp", "false") == "true";
        fps = number("video", "fps", 15, 1, 60);
        bitrate = number("video", "bitrate_kbps", 2500, 128, 30000);
        task = get("task", "id");
        device = get("video_task", "device_id", task);
        if (url.rfind("rtsp://", 0) != 0 && url.rfind("rtsps://", 0) != 0)
            throw std::runtime_error("expected RTSP/RTSPS input");
        if (task.empty() || get("task", "target", "sunrise5") != "sunrise5" ||
            get("video_task", "task_type", "realtime") != "realtime")
            throw std::runtime_error("expected sunrise5 realtime task, id and rtsp_url");
        port = number("task", "control_port", 8201, 1024, 65535);
        skip = number("ai", "frame_skip", 1, 1, 1000);
        interval = number("video_task", "heartbeat_interval_sec", 10, 1, 3600);
        cooldown = number("alarm", "cooldown_time", 30, 0, 86400);
        auto threshold = get("alarm", "confidence_threshold", "0.35");
        size_t used = 0;
        confidence = std::stof(threshold, &used);
        if (used != threshold.size() || !(confidence > 0 && confidence < 1)) throw std::runtime_error("invalid confidence_threshold");
        alarm = get("alarm", "enable", "false") == "true";
        hook = get("alarm", "alert_hook_url", get("video_task", "alert_hook_url"));
        heartbeat = get("video_task", "heartbeat_url");
        imageDir = get("alarm", "image_dir");
        for (const auto& endpoint : {hook, heartbeat}) {
            if (!endpoint.empty() && endpoint.rfind("http://", 0) != 0 && endpoint.rfind("https://", 0) != 0)
                throw std::runtime_error("expected HTTP(S) callback URL");
        }
        if (alarm && hook.empty() && imageDir.empty())
            throw std::runtime_error("alarm requires image_dir or alert_hook_url");
        auto names = parseJson(get("alarm", "alert_class_names", "[]"));
        if (!names.isArray()) throw std::runtime_error("expected JSON alert_class_names array");
        for (const auto& name : names) classes.insert(name.asString());
        auto** keys = g_key_file_get_keys(ini.get(), "regions", nullptr, nullptr);
        for (int i = 0; keys && keys[i]; ++i) {
            auto points = parseJson(get("regions", keys[i]));
            if (!points.isArray() || points.size() < 3) throw std::runtime_error("invalid region");
            std::vector<cv::Point2f> polygon;
            for (auto& point : points) {
                auto x = point.isObject() ? point["x"] : point[0];
                auto y = point.isObject() ? point["y"] : point[1];
                if (!x.isNumeric() || !y.isNumeric() || x.asFloat() < 0 || x.asFloat() > 1 ||
                    y.asFloat() < 0 || y.asFloat() > 1)
                    throw std::runtime_error("expected normalized region vertices");
                polygon.emplace_back(x.asFloat(), y.asFloat());
            }
            regions.emplace_back(keys[i], std::move(polygon));
        }
        g_strfreev(keys);
    }

    std::vector<std::unique_ptr<Model>> loadModels() const {
        std::vector<std::unique_ptr<Model>> models;
        for (int i = 0; ; ++i) {
            std::string suffix = i ? "_" + std::to_string(i) : "";
            auto path = get("ai", "model_path" + suffix);
            if (path.empty()) break;
            models.emplace_back(std::make_unique<Model>(path, get("ai", "classes_path" + suffix),
                                                        get("ai", "model_id" + suffix, std::to_string(i))));
        }
        if (models.empty()) throw std::runtime_error("missing ai.model_path");
        return models;
    }
};
