#include "MediaGeometry.h"
#include "RuntimeTarget.h"

#include <algorithm>
#include <cmath>
#include <stdexcept>
#include <string>

namespace easyaiot::ascend {

MediaProfile mediaProfileForSoc(std::string_view soc) {
    if (soc.substr(0, kSocPrefix.size()) == kSocPrefix) {
        const auto suffix = soc.substr(kSocPrefix.size());
        if (!suffix.empty() && suffix.find_first_not_of("0123456789") == std::string_view::npos) {
            return {kVpcWidthAlignment, kDecoderChannels};
        }
    }
    throw std::runtime_error(std::string(kRuntimeModule) + " cannot run on " + std::string(soc));
}

Nv12Layout nv12Layout(unsigned width, unsigned height, MediaProfile profile) {
    // Both families use an even visible height as the NV12 height stride.
    const unsigned alignment = profile.widthAlignment;
    const unsigned stride = (width + alignment - 1) / alignment * alignment;
    return {stride, height, stride * height * 3 / 2};
}

Letterbox letterbox(unsigned sourceWidth, unsigned sourceHeight, unsigned width, unsigned height,
                    unsigned widthAlignment) {
    if (!sourceWidth || !sourceHeight || width < 10 || height < 6 || !widthAlignment ||
        width % widthAlignment || height % 2) {
        throw std::runtime_error("Invalid DVPP letterbox dimensions");
    }
    const double scale = std::min(double(width) / sourceWidth, double(height) / sourceHeight);
    const auto scaledWidth = std::min(width, static_cast<unsigned>(std::round(sourceWidth * scale)));
    const auto fitWidth = scaledWidth / widthAlignment * widthAlignment;
    const auto fitHeight = std::min(height, static_cast<unsigned>(std::round(sourceHeight * scale))) & ~1U;
    if (fitWidth < 10 || fitHeight < 6) throw std::runtime_error("DVPP letterbox ROI too small");

    // Align the paste position in the application so post-processing uses the actual ROI.
    const auto left = (width - fitWidth) / 2 / widthAlignment * widthAlignment;
    return {sourceWidth, sourceHeight, fitWidth, fitHeight, left, ((height - fitHeight) / 2) & ~1U};
}

}  // namespace easyaiot::ascend
