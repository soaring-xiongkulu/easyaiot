#pragma once

#include <cstddef>
#include <cstdint>
#include <vector>

namespace easyaiot::ascend {

struct Letterbox {
    unsigned sourceWidth, sourceHeight;
    unsigned width, height, left, top;
};

struct Detection {
    float left, top, right, bottom, score;
    std::size_t classId;
};

struct YoloOutput {
    std::size_t candidates;
    std::size_t classes;
    bool channelsFirst;

    static YoloOutput parse(const std::vector<int64_t>& dims, std::size_t classes);
};

Letterbox letterbox(unsigned sourceWidth, unsigned sourceHeight, unsigned width, unsigned height);
std::vector<Detection> decodeYolo(const float* data, const YoloOutput& output, const Letterbox& fit,
                                  float confidence, float nmsThreshold);

}  // namespace easyaiot::ascend
