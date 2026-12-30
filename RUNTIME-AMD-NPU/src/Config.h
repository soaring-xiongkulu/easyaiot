#pragma once

#include <string>
#include <vector>

namespace easyaiot::amd {

struct ModelConfig {
    int id{-2};
    std::string path;
    std::string classesPath;
    std::string vitisaiConfigFile;
    std::string cacheDir;
    std::string cacheKey;
};

struct RuntimeConfig {
    std::string source;
    std::string rtmpUrl;
    int width{1920};
    int height{1080};
    int fps{25};
    int frameSkip{1};
    float confidence{0.5F};
    float nmsThreshold{0.45F};
    std::vector<ModelConfig> models;

    int hipDevice{0};
    std::string vaapiDevice{"/dev/dri/renderD128"};
    int inferStreams{2};
    int decoderSurfaces{16};
    int decodeQueueDepth{8};
    int inferQueueDepth{4};
    int resultQueueDepth{64};
    int encodeQueueDepth{4};
    bool preallocate{true};
    bool requireVaapi{true};
    bool requireRocm{true};
    bool requireNpu{true};
    bool requireVaapiEncode{false};
    std::string vitisaiConfigFile;
    std::string vitisaiCacheDir{"/var/lib/easyaiot/runtime-amd-npu/cache"};
    std::string npuDevice{"/dev/accel/accel0"};
    std::string encoder{"h264_vaapi"};
    int outputWidth{0};
    int outputHeight{0};
    int bitrateKbps{3500};
    int gop{50};
    bool drawOverlay{true};

    bool enableRtmp{false};
    bool enableAlarm{true};
    std::string alertHookUrl;
    std::string heartbeatUrl;
    int heartbeatIntervalSec{10};
    int controlPort{8000};
    int taskId{0};
    std::string taskType{"realtime"};
    std::string deviceIdText;
    std::string deviceName;
    std::string algorithmName{"yolov8"};
    std::string logPath;
    int cooldownSec{30};

    std::string busTransport{"mqtt"};
    std::string mqttBrokers;
    std::string mqttUsername;
    std::string mqttPassword;
    std::string mqttClientId{"runtime-amd-npu"};
    std::string mqttTenant{"default"};
    std::string computeNodeId;
};

class ConfigParser {
public:
    static RuntimeConfig load(const std::string& path);
};

}  // namespace easyaiot::amd
