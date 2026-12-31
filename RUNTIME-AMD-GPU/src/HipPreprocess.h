#pragma once

#include <cstddef>
#include <cstdint>
#include <string>

namespace easyaiot::amd {

struct Letterbox {
    float scale{1.0F};
    float padX{0.0F};
    float padY{0.0F};
};

struct GpuBox {
    float x1{0};
    float y1{0};
    float x2{0};
    float y2{0};
    std::uint8_t y{235};
    std::uint8_t u{128};
    std::uint8_t v{128};
};

inline constexpr int kMaxLabelChars = 32;

struct GpuLabel {
    int x1{0};
    int y1{0};
    int x2{0};
    int y2{0};
    int textX{0};
    int textY{0};
    int textLength{0};
    std::uint8_t y{235};
    std::uint8_t u{128};
    std::uint8_t v{128};
    unsigned char text[kMaxLabelChars]{};
};

void* hipAllocDevice(std::size_t bytes);
void hipFreeDevice(void* pointer);
void hipCopyToDevice(void* destination, const void* source, std::size_t bytes);
void hipCopyToHost(void* destination, const void* source, std::size_t bytes);
void hipSynchronize();
void hipSetDevice(int device);
std::string hipDeviceName(int device);
std::string hipGfxArch(int device);
std::size_t hipDeviceMemoryBytes(int device);

void hipUploadNv12(void* device, const unsigned char* yPlane, int yPitch,
                   const unsigned char* uvPlane, int uvPitch,
                   int width, int height);
void hipDownloadNv12(unsigned char* yPlane, int yPitch,
                     unsigned char* uvPlane, int uvPitch,
                     const void* device, int width, int height);

Letterbox launchNv12Letterbox(const void* deviceNv12, int sourceWidth, int sourceHeight,
                              void* tensor, int tensorType,
                              int targetWidth, int targetHeight);

void launchNv12ScaleOverlay(const void* sourceNv12, int sourceWidth, int sourceHeight,
                            void* destinationNv12, int destinationWidth, int destinationHeight,
                            const void* deviceBoxes, int boxCount,
                            const void* deviceLabels, int labelCount,
                            int labelRegionX1, int labelRegionY1,
                            int labelRegionX2, int labelRegionY2,
                            const void* deviceFont, int glyphWidth, int glyphHeight);

}  // namespace easyaiot::amd
