#pragma once

#include <string_view>

namespace easyaiot::ascend {

struct MediaProfile {
    unsigned widthAlignment;
    int decoderChannels;
};

struct Nv12Layout {
    unsigned widthStride, heightStride, bytes;
};

struct Letterbox {
    unsigned sourceWidth, sourceHeight;
    unsigned width, height, left, top;
};

MediaProfile mediaProfileForSoc(std::string_view soc);
Nv12Layout nv12Layout(unsigned width, unsigned height, MediaProfile profile);
Letterbox letterbox(unsigned sourceWidth, unsigned sourceHeight, unsigned width, unsigned height,
                    unsigned widthAlignment = 2);

}  // namespace easyaiot::ascend
