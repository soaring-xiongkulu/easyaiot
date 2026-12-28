#pragma once

#include "Config.h"
#include "Detection.h"

#include <acl/acl.h>
#include <acl/dvpp/hi_dvpp.h>

#include <functional>
#include <memory>

struct AVCodecParameters;
struct AVPacket;

namespace easyaiot::ascend {

class Device {
public:
    explicit Device(int id);
    ~Device();
    Device(const Device&) = delete;
    Device& operator=(const Device&) = delete;

    const std::string& soc() const { return soc_; }
    int deviceCount() const { return deviceCount_; }
    aclrtRunMode mode() const { return mode_; }
    MediaProfile mediaProfile() const { return mediaProfile_; }

private:
    void close() noexcept;

    std::string soc_;
    int id_;
    int deviceCount_{};
    aclrtContext context_{};
    aclrtRunMode mode_{};
    MediaProfile mediaProfile_{};
    bool initialized_{};
    bool selected_{};
    bool media_{};
};

// Probes whether the DVPP VDEC channel can be created on the current device.
// Returns true on success (leaving no channel allocated) or false with error.
bool probeVdec(const Device& device, std::string& error);

class Decoder {
public:
    Decoder(const Config& config, const AVCodecParameters& source, const Device& device);
    ~Decoder();
    Decoder(const Decoder&) = delete;
    Decoder& operator=(const Decoder&) = delete;

    using FrameHandler = std::function<void(const hi_vpc_pic_info*)>;
    void submit(const AVPacket& packet, const FrameHandler& handle, const std::function<bool()>& stop);
    void finish(const FrameHandler& handle, const std::function<bool()>& stop);
    const char* endpoint() const;

private:
    struct Impl;
    std::unique_ptr<Impl> impl_;
};

class Vpc {
public:
    Vpc();
    ~Vpc();
    Vpc(const Vpc&) = delete;
    Vpc& operator=(const Vpc&) = delete;

    void prepare(const hi_vpc_pic_info& source, const hi_vpc_pic_info& target,
                 const Letterbox& fit, unsigned luma) const;
private:
    hi_vpc_chn channel_{};
};

class Model {
public:
    Model(const ModelConfig& config, const Device& device);
    ~Model();
    Model(const Model&) = delete;
    Model& operator=(const Model&) = delete;

    void submit(const Vpc& vpc, const hi_vpc_pic_info& frame);
    std::vector<Detection> collect(float confidence, float nmsThreshold);
    const ModelConfig& config() const;

private:
    struct Impl;
    std::unique_ptr<Impl> impl_;
};

}  // namespace easyaiot::ascend
