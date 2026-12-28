#ifndef EASYAIOT_RK3576_PLATFORM_H
#define EASYAIOT_RK3576_PLATFORM_H

#include <string>
#include <vector>

namespace runtime::rk3576 {

struct PlatformReport {
    bool aarch64{false};
    bool rk3576{false};
    bool rgaDevice{false};
    bool mppDevice{false};
    bool drmRenderDevice{false};
    std::string machine;
    std::string compatible;
    std::string rknpuDevice;
    std::vector<std::string> errors;

    bool ready() const {
        return aarch64 && rk3576 && !rknpuDevice.empty() && rgaDevice && mppDevice && drmRenderDevice;
    }
    std::string summary() const;
};

PlatformReport inspectPlatform();
bool requirePlatform();

}  // namespace runtime::rk3576

#endif
