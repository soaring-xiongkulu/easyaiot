#ifndef EASYAIOT_RK3568_PLATFORM_H
#define EASYAIOT_RK3568_PLATFORM_H

#include <string>
#include <vector>

namespace runtime::rk3568 {

struct PlatformReport {
    bool aarch64{false};
    bool rk3568{false};
    bool rgaDevice{false};
    bool mppDevice{false};
    bool drmRenderDevice{false};
    std::string machine;
    std::string compatible;
    std::string rknpuDevice;
    std::vector<std::string> errors;

    bool ready() const {
        return aarch64 && rk3568 && !rknpuDevice.empty() && rgaDevice && mppDevice && drmRenderDevice;
    }
    std::string summary() const;
};

PlatformReport inspectPlatform();
bool requirePlatform();

}  // namespace runtime::rk3568

#endif
