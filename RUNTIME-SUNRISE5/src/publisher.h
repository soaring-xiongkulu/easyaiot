#pragma once
#include "runtime.h"
#include <condition_variable>
#include <mutex>

class Publisher {
    std::string url;
    int fps, kbps;
    std::mutex mutex;
    std::condition_variable changed;
    cv::Mat latest;
    Json::Value boxes;
public:
    std::atomic<bool> enabled{false}, streaming{false};
    std::atomic<uint64_t> sent{0}, errors{0};
    Publisher(const std::string& url, int fps, int kbps, bool start);
    bool toggle(bool start);
    void submit(const cv::Mat& frame, const Json::Value& detections);
    void run();
};
