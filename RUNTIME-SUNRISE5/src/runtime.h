#pragma once
#include <opencv2/core.hpp>
#include <json/json.h>
#include <atomic>
#include <stdexcept>
#include <functional>
#include <memory>
#include <string>
#include <vector>

struct Detection {
    int label;
    float score;
    cv::Rect box;
};

class Model {
    struct Impl;
    std::unique_ptr<Impl> impl;
public:
    Model(const std::string& path, const std::string& names, const std::string& id);
    ~Model();
    std::vector<Detection> infer(const cv::Mat& bgr, float threshold);
    std::vector<std::string> labels;
    std::string id;
};

struct Metrics {
    std::atomic<uint64_t> packets{0}, decoded{0}, started{0}, completed{0}, elapsedUs{0};
    std::atomic<uint64_t> alarms{0}, failures{0}, reconnects{0}, detections{0};
    std::atomic<int64_t> lastFrame{0};
    std::atomic<bool> connected{false};
};
using FrameHandler = std::function<void(const cv::Mat&)>;
void decode(const std::string& url, Metrics& metrics, const FrameHandler& onFrame);
extern std::atomic<bool> running;

inline void check(int result, const char* operation) {
    if (result) throw std::runtime_error(std::string(operation) + " failed: " + std::to_string(result));
}
