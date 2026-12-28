#pragma once

#include <string>
#include <vector>

namespace easyaiot::ascend {

struct ModelConfig {
    std::string path;
    std::vector<std::string> classes;
    int id;
};

struct Config {
    std::vector<ModelConfig> models;
    std::string source;
    int deviceId{};
    int vdecChannel{};
    int decodeBuffers{};
    int packetLimitMiB{};
    int timeoutMs{};
    int frameSkip{};
    int controlPort{};
    int taskId{};
    std::string deviceIdText;
    std::string deviceName;
    std::string taskName;
    float confidence{};
    float nmsThreshold{};
    int cooldownSec{};
    int heartbeatSec{};
    std::string alertHook;
    std::string alertClassNames;
    std::string heartbeatUrl;
    std::string decoder;

    static Config load(const std::string& path);
};

}  // namespace easyaiot::ascend
