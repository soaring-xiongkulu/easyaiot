#pragma once

#include "Config.h"
#include "Detection.h"

#include <cstddef>
#include <cstdint>
#include <memory>
#include <string>
#include <vector>

namespace easyaiot::hisi {

// Single-threaded SVP ACL runtime. Must be constructed, used and destroyed on
// the same thread (SVP context is bound to the calling thread).
class SvpRuntime {
public:
    explicit SvpRuntime(const RuntimeConfig& config);
    ~SvpRuntime();

    SvpRuntime(const SvpRuntime&) = delete;
    SvpRuntime& operator=(const SvpRuntime&) = delete;

    void initialize();
    void shutdown();

    std::vector<Detection> infer(const std::uint8_t* nv12, std::size_t bytes);

    std::size_t modelBytes() const { return modelBytes_; }
    const std::string& deviceName() const { return deviceName_; }

    static constexpr int kModelWidth = 640;
    static constexpr int kModelHeight = 640;
    static constexpr std::size_t kModelInputBytes =
        static_cast<std::size_t>(kModelWidth) * kModelHeight * 3 / 2;

private:
    class Model;

    const RuntimeConfig& config_;
    void* context_ = nullptr;
    void* stream_ = nullptr;
    bool aclReady_ = false;
    bool deviceReady_ = false;
    std::vector<std::unique_ptr<Model>> models_;
    std::size_t modelBytes_ = 0;
    std::string deviceName_;
};

}  // namespace easyaiot::hisi
