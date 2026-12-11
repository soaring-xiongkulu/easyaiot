#include "Detection.h"

#include <algorithm>
#include <cmath>
#include <stdexcept>

namespace easyaiot::ascend {
namespace {

float overlap(const Detection& a, const Detection& b) {
    const float width = std::max(0.0F, std::min(a.right, b.right) - std::max(a.left, b.left));
    const float height = std::max(0.0F, std::min(a.bottom, b.bottom) - std::max(a.top, b.top));
    const float intersection = width * height;
    return intersection / ((a.right - a.left) * (a.bottom - a.top) +
                           (b.right - b.left) * (b.bottom - b.top) - intersection);
}

}  // namespace

YoloOutput YoloOutput::parse(const std::vector<int64_t>& dims, std::size_t classes) {
    const auto channels = static_cast<int64_t>(classes + 4);
    if (dims.size() != 3 || dims[0] != 1 || (dims[1] == channels) == (dims[2] == channels)) {
        throw std::runtime_error("Expected YOLO output [1,4+classes,N] or [1,N,4+classes]");
    }
    const bool channelMajor = dims[1] == channels;
    const auto count = dims[channelMajor ? 2 : 1];
    if (count < 1 || count > 100000) throw std::runtime_error("Invalid YOLO candidate count");
    return {static_cast<std::size_t>(count), classes, channelMajor};
}

Letterbox letterbox(unsigned sourceWidth, unsigned sourceHeight, unsigned width, unsigned height) {
    if (!sourceWidth || !sourceHeight || width < 10 || height < 6 || width % 2 || height % 2) {
        throw std::runtime_error("Invalid DVPP letterbox dimensions");
    }
    const double scale = std::min(double(width) / sourceWidth, double(height) / sourceHeight);
    const auto fitWidth = std::min(width, static_cast<unsigned>(std::round(sourceWidth * scale))) & ~1U;
    const auto fitHeight = std::min(height, static_cast<unsigned>(std::round(sourceHeight * scale))) & ~1U;
    if (fitWidth < 10 || fitHeight < 6) throw std::runtime_error("DVPP letterbox ROI too small");
    return {sourceWidth, sourceHeight, fitWidth, fitHeight,
            ((width - fitWidth) / 2) & ~1U, ((height - fitHeight) / 2) & ~1U};
}

std::vector<Detection> decodeYolo(const float* data, const YoloOutput& output, const Letterbox& fit,
                                  float confidence, float nmsThreshold) {
    const float resizeX = float(fit.sourceWidth) / fit.width;
    const float resizeY = float(fit.sourceHeight) / fit.height;
    std::vector<Detection> candidates;
    candidates.reserve(output.candidates);
    for (std::size_t index = 0; index < output.candidates; ++index) {
        const auto read = [&](std::size_t channel) {
            return data[output.channelsFirst ? channel * output.candidates + index
                                             : index * (output.classes + 4) + channel];
        };
        float score = 0;
        std::size_t classId = 0;
        for (std::size_t i = 0; i < output.classes; ++i) {
            const float value = read(i + 4);
            if (value > score && value <= 1) {
                score = value;
                classId = i;
            }
        }
        if (score < confidence) continue;
        const float x = read(0), y = read(1), w = read(2), h = read(3);
        if (!std::isfinite(x) || !std::isfinite(y) || !std::isfinite(w) || !std::isfinite(h) ||
            w <= 0 || h <= 0) continue;
        const auto mapX = [&](float value) {
            return std::clamp((value - float(fit.left)) * resizeX, 0.0F, float(fit.sourceWidth));
        };
        const auto mapY = [&](float value) {
            return std::clamp((value - float(fit.top)) * resizeY, 0.0F, float(fit.sourceHeight));
        };
        const Detection detection{mapX(x - w / 2), mapY(y - h / 2), mapX(x + w / 2),
                                  mapY(y + h / 2), score, classId};
        if (detection.right > detection.left && detection.bottom > detection.top) {
            candidates.push_back(detection);
        }
    }

    constexpr std::size_t nmsLimit = 3000;
    constexpr std::size_t detectionLimit = 300;
    const auto compare = [](const Detection& a, const Detection& b) { return a.score > b.score; };
    if (candidates.size() > nmsLimit) {
        std::nth_element(candidates.begin(), candidates.begin() + nmsLimit, candidates.end(), compare);
        candidates.resize(nmsLimit);
    }
    std::sort(candidates.begin(), candidates.end(), compare);
    std::vector<Detection> kept;
    for (const Detection& candidate : candidates) {
        const auto suppressed = [&](const Detection& selected) {
            return candidate.classId == selected.classId && overlap(candidate, selected) > nmsThreshold;
        };
        if (std::none_of(kept.begin(), kept.end(), suppressed)) kept.push_back(candidate);
        if (kept.size() == detectionLimit) break;
    }
    return kept;
}

}  // namespace easyaiot::ascend
