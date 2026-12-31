#pragma once

#include <cstdint>
#include <string>
#include <vector>

namespace easyaiot::hisi {

struct Detection {
    float x1 = 0.0F;
    float y1 = 0.0F;
    float x2 = 0.0F;
    float y2 = 0.0F;
    float score = 0.0F;
    int classId = -1;
    int modelId = -2;
    std::string className;
};

struct FrameResult {
    std::uint64_t sequence = 0;
    std::vector<Detection> detections;
    double inferenceMs = 0.0;
};

}  // namespace easyaiot::hisi
