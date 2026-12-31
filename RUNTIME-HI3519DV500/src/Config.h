#pragma once

#include <string>
#include <vector>

namespace easyaiot::hisi {

struct ModelConfig {
    std::string path;
    std::string classesPath;
    int id = -2;
};

struct RuntimeConfig {
    std::string source;
    std::string rtmpUrl;
    int width = 1920;
    int height = 1080;
    int fps = 25;
    int frameSkip = 1;
    float confidence = 0.5F;
    float nmsThreshold = 0.45F;
    std::vector<ModelConfig> models;

    int deviceId = 0;
    int inferStreams = 1;
    int decoderSurfaces = 16;
    int decodeQueueDepth = 8;
    int inferQueueDepth = 4;
    int resultQueueDepth = 64;
    int encodeQueueDepth = 4;
    bool preallocate = true;
    bool requireVdec = true;
    bool requireSvp = true;
    bool requireVenc = true;
    std::string encoder = "h264_venc";
    std::string decoder = "h264_vdec,hevc_vdec";
    int outputWidth = 1280;
    int outputHeight = 720;
    int bitrateKbps = 3500;
    int gop = 50;
    bool drawOverlay = true;

    bool enableRtmp = false;
    bool enableAlarm = false;
    std::string alertHookUrl;
    int cooldownSec = 30;
    int taskId = 0;
    int controlPort = 8000;
    std::string taskType = "realtime";
    std::string deviceIdText;
    std::string deviceName;
    std::string algorithmName = "yolov8";
    std::string heartbeatUrl;
    int heartbeatIntervalSec = 10;
    std::string logPath;
    std::string computeNodeId;
    std::string busTransport = "mqtt";
    std::string mqttBrokers;
    std::string mqttUsername;
    std::string mqttPassword;
    std::string mqttClientId = "runtime-hi3519dv500";
    std::string mqttTenant = "default";
    std::string runtimeTarget = "hi3519dv500";
};

struct ConfigParser {
    static RuntimeConfig load(const std::string& path);
};

}  // namespace easyaiot::hisi
