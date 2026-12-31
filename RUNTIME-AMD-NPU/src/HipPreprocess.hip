#include "HipPreprocess.h"

#include <hip/hip_fp16.h>
#include <hip/hip_runtime.h>

#include <algorithm>
#include <cstring>
#include <stdexcept>

namespace easyaiot::amd {
namespace {

void check(hipError_t code, const char* operation) {
    if (code != hipSuccess) {
        throw std::runtime_error(std::string(operation) + ": " + hipGetErrorString(code));
    }
}

__device__ __forceinline__ unsigned char clampByte(float value) {
    return static_cast<unsigned char>(value < 0.0F ? 0.0F : (value > 255.0F ? 255.0F : value));
}

template <typename T>
__device__ __forceinline__ T normalized(unsigned char value);

template <>
__device__ __forceinline__ float normalized<float>(unsigned char value) {
    return static_cast<float>(value) * (1.0F / 255.0F);
}

template <>
__device__ __forceinline__ __half normalized<__half>(unsigned char value) {
    return __float2half(static_cast<float>(value) * (1.0F / 255.0F));
}

template <typename T>
__global__ void nv12LetterboxKernel(const unsigned char* yPlane, int yPitch,
                                    const unsigned char* uvPlane, int uvPitch,
                                    int sourceWidth, int sourceHeight,
                                    T* output, int targetWidth, int targetHeight,
                                    float scale, float padX, float padY) {
    const int x = static_cast<int>(blockIdx.x * blockDim.x + threadIdx.x);
    const int y = static_cast<int>(blockIdx.y * blockDim.y + threadIdx.y);
    if (x >= targetWidth || y >= targetHeight) return;

    unsigned char red = 114;
    unsigned char green = 114;
    unsigned char blue = 114;
    const float sourceX = (static_cast<float>(x) + 0.5F - padX) / scale - 0.5F;
    const float sourceY = (static_cast<float>(y) + 0.5F - padY) / scale - 0.5F;
    if (sourceX >= 0.0F && sourceY >= 0.0F &&
        sourceX < static_cast<float>(sourceWidth) &&
        sourceY < static_cast<float>(sourceHeight)) {
        int sx = __float2int_rn(sourceX);
        int sy = __float2int_rn(sourceY);
        if (sx < 0) sx = 0;
        if (sx > sourceWidth - 1) sx = sourceWidth - 1;
        if (sy < 0) sy = 0;
        if (sy > sourceHeight - 1) sy = sourceHeight - 1;
        const int luma = static_cast<int>(yPlane[sy * yPitch + sx]);
        const int uvOffset = (sy / 2) * uvPitch + (sx / 2) * 2;
        const int u = static_cast<int>(uvPlane[uvOffset]) - 128;
        const int v = static_cast<int>(uvPlane[uvOffset + 1]) - 128;
        red = clampByte(static_cast<float>(luma) + 1.5748F * static_cast<float>(v));
        green = clampByte(static_cast<float>(luma) - 0.1873F * static_cast<float>(u) -
                          0.4681F * static_cast<float>(v));
        blue = clampByte(static_cast<float>(luma) + 1.8556F * static_cast<float>(u));
    }

    const int plane = targetWidth * targetHeight;
    const int offset = y * targetWidth + x;
    output[offset] = normalized<T>(red);
    output[plane + offset] = normalized<T>(green);
    output[2 * plane + offset] = normalized<T>(blue);
}

__global__ void nv12ScaleKernel(const unsigned char* src, int srcWidth, int srcHeight,
                                unsigned char* dst, int dstWidth, int dstHeight) {
    const int x = static_cast<int>(blockIdx.x * blockDim.x + threadIdx.x);
    const int y = static_cast<int>(blockIdx.y * blockDim.y + threadIdx.y);
    if (x >= dstWidth || y >= dstHeight) return;
    const int sx = static_cast<int>(static_cast<long long>(x) * srcWidth / dstWidth);
    const int sy = static_cast<int>(static_cast<long long>(y) * srcHeight / dstHeight);
    dst[y * dstWidth + x] = src[sy * srcWidth + sx];
    const int uvWidth = dstWidth / 2;
    const int cx = x / 2;
    const int cy = y / 2;
    if ((x & 1) == 0 && (y & 1) == 0) {
        const int scx = static_cast<int>(static_cast<long long>(cx) * (srcWidth / 2) / uvWidth);
        const int scy = static_cast<int>(static_cast<long long>(cy) * (srcHeight / 2) / (dstHeight / 2));
        const unsigned char* srcUv = src + srcWidth * srcHeight;
        unsigned char* dstUv = dst + dstWidth * dstHeight;
        const int srcOffset = (scy * (srcWidth / 2) + scx) * 2;
        const int dstOffset = (cy * uvWidth + cx) * 2;
        dstUv[dstOffset] = srcUv[srcOffset];
        dstUv[dstOffset + 1] = srcUv[srcOffset + 1];
    }
}

__device__ __forceinline__ void putBoxPixel(unsigned char* dst, int dstWidth, int dstHeight,
                                            int x, int y, std::uint8_t luma,
                                            std::uint8_t u, std::uint8_t v) {
    if (x < 0 || y < 0 || x >= dstWidth || y >= dstHeight) return;
    dst[y * dstWidth + x] = luma;
    if ((x & 1) == 0 && (y & 1) == 0) {
        unsigned char* uv = dst + dstWidth * dstHeight;
        const int uvWidth = dstWidth / 2;
        const int offset = ((y / 2) * uvWidth + (x / 2)) * 2;
        uv[offset] = u;
        uv[offset + 1] = v;
    }
}

__device__ __forceinline__ void blendBoxPixel(unsigned char* dst, int dstWidth, int dstHeight,
                                              int x, int y, int luma, int u, int v,
                                              int alpha) {
    if (x < 0 || y < 0 || x >= dstWidth || y >= dstHeight) return;
    const int inverse = 255 - alpha;
    dst[y * dstWidth + x] = static_cast<unsigned char>(
        (luma * alpha + static_cast<int>(dst[y * dstWidth + x]) * inverse) / 255);
    if ((x & 1) == 0 && (y & 1) == 0) {
        unsigned char* uv = dst + dstWidth * dstHeight;
        const int uvWidth = dstWidth / 2;
        const int offset = ((y / 2) * uvWidth + (x / 2)) * 2;
        uv[offset] = static_cast<unsigned char>(
            (u * alpha + static_cast<int>(uv[offset]) * inverse) / 255);
        uv[offset + 1] = static_cast<unsigned char>(
            (v * alpha + static_cast<int>(uv[offset + 1]) * inverse) / 255);
    }
}

__global__ void nv12DrawBoxesKernel(unsigned char* dst, int dstWidth, int dstHeight,
                                    const GpuBox* boxes, int count) {
    const int index = static_cast<int>(blockIdx.x * blockDim.x + threadIdx.x);
    if (index >= count) return;
    const GpuBox box = boxes[index];
    const int x1 = static_cast<int>(box.x1);
    const int y1 = static_cast<int>(box.y1);
    const int x2 = static_cast<int>(box.x2);
    const int y2 = static_cast<int>(box.y2);
    constexpr int thickness = 2;
    for (int t = 0; t < thickness; ++t) {
        for (int x = x1; x <= x2; ++x) {
            putBoxPixel(dst, dstWidth, dstHeight, x, y1 + t, box.y, box.u, box.v);
            putBoxPixel(dst, dstWidth, dstHeight, x, y2 - t, box.y, box.u, box.v);
        }
        for (int y = y1; y <= y2; ++y) {
            putBoxPixel(dst, dstWidth, dstHeight, x1 + t, y, box.y, box.u, box.v);
            putBoxPixel(dst, dstWidth, dstHeight, x2 - t, y, box.y, box.u, box.v);
        }
    }
}

__global__ void nv12DrawLabelsKernel(unsigned char* dst, int dstWidth, int dstHeight,
                                     const GpuLabel* labels, int count,
                                     const unsigned char* fontBits,
                                     int glyphWidth, int glyphHeight,
                                     int regionX, int regionY) {
    const int x = regionX + static_cast<int>(blockIdx.x * blockDim.x + threadIdx.x);
    const int y = regionY + static_cast<int>(blockIdx.y * blockDim.y + threadIdx.y);
    if (x >= dstWidth || y >= dstHeight) return;
    constexpr int kBackgroundY = 24;
    constexpr int kBackgroundU = 128;
    constexpr int kBackgroundV = 128;
    constexpr int kBackgroundAlpha = 166;
    const auto* glyphs = reinterpret_cast<const std::uint16_t*>(fontBits);
    for (int index = 0; index < count; ++index) {
        const GpuLabel label = labels[index];
        if (x < label.x1 || x >= label.x2 || y < label.y1 || y >= label.y2) continue;
        blendBoxPixel(dst, dstWidth, dstHeight, x, y,
                      kBackgroundY, kBackgroundU, kBackgroundV, kBackgroundAlpha);
        const int barEnd = label.x1 + 2 < label.x2 ? label.x1 + 2 : label.x2;
        if (x < barEnd) {
            putBoxPixel(dst, dstWidth, dstHeight, x, y, label.y, label.u, label.v);
        }
        const int length = label.textLength < kMaxLabelChars ? label.textLength : kMaxLabelChars;
        const int textX = x - label.textX;
        const int textY = y - label.textY;
        if (textX >= 0 && textY >= 0 && textY < glyphHeight) {
            const int charIndex = textX / glyphWidth;
            if (charIndex < length) {
                int code = static_cast<int>(label.text[charIndex]);
                if (code < 32 || code > 126) code = 32;
                const std::uint16_t* glyph = glyphs + (code - 32) * glyphHeight;
                const int glyphX = textX % glyphWidth;
                if (glyph[textY] & (1u << (glyphWidth - 1 - glyphX))) {
                    putBoxPixel(dst, dstWidth, dstHeight, x, y, 235, 128, 128);
                }
            }
        }
    }
}

}  // namespace

void* hipAllocDevice(std::size_t bytes) {
    if (bytes == 0) throw std::invalid_argument("hipAllocDevice bytes must be positive");
    void* pointer = nullptr;
    check(hipMalloc(&pointer, bytes), "hipMalloc failed");
    return pointer;
}

void hipFreeDevice(void* pointer) {
    if (pointer) (void)hipFree(pointer);
}

void hipCopyToDevice(void* destination, const void* source, std::size_t bytes) {
    if (bytes == 0) return;
    check(hipMemcpy(destination, source, bytes, hipMemcpyHostToDevice), "hipMemcpy H2D failed");
}

void hipCopyToHost(void* destination, const void* source, std::size_t bytes) {
    if (bytes == 0) return;
    check(hipMemcpy(destination, source, bytes, hipMemcpyDeviceToHost), "hipMemcpy D2H failed");
}

void hipSynchronize() {
    check(hipDeviceSynchronize(), "hipDeviceSynchronize failed");
}

void hipSetDevice(int device) {
    check(::hipSetDevice(device), "hipSetDevice failed");
}

std::string hipDeviceName(int device) {
    hipDeviceProp_t properties{};
    check(hipGetDeviceProperties(&properties, device), "hipGetDeviceProperties failed");
    return properties.name;
}

std::string hipGfxArch(int device) {
    hipDeviceProp_t properties{};
    check(hipGetDeviceProperties(&properties, device), "hipGetDeviceProperties failed");
    return properties.gcnArchName;
}

std::size_t hipDeviceMemoryBytes(int device) {
    hipDeviceProp_t properties{};
    check(hipGetDeviceProperties(&properties, device), "hipGetDeviceProperties failed");
    return properties.totalGlobalMem;
}

void hipUploadNv12(void* device, const unsigned char* yPlane, int yPitch,
                   const unsigned char* uvPlane, int uvPitch,
                   int width, int height) {
    if (!device || !yPlane || !uvPlane || yPitch < width || uvPitch < width) {
        throw std::invalid_argument("invalid NV12 upload buffers");
    }
    auto* dst = static_cast<unsigned char*>(device);
    check(hipMemcpy2D(dst, static_cast<std::size_t>(width), yPlane,
                      static_cast<std::size_t>(yPitch), static_cast<std::size_t>(width),
                      static_cast<std::size_t>(height), hipMemcpyHostToDevice),
          "hipMemcpy2D upload Y failed");
    check(hipMemcpy2D(dst + static_cast<std::size_t>(width) * height,
                      static_cast<std::size_t>(width), uvPlane,
                      static_cast<std::size_t>(uvPitch), static_cast<std::size_t>(width),
                      static_cast<std::size_t>(height / 2), hipMemcpyHostToDevice),
          "hipMemcpy2D upload UV failed");
}

void hipDownloadNv12(unsigned char* yPlane, int yPitch,
                     unsigned char* uvPlane, int uvPitch,
                     const void* device, int width, int height) {
    if (!device || !yPlane || !uvPlane || yPitch < width || uvPitch < width) {
        throw std::invalid_argument("invalid NV12 download buffers");
    }
    const auto* src = static_cast<const unsigned char*>(device);
    check(hipMemcpy2D(yPlane, static_cast<std::size_t>(yPitch), src,
                      static_cast<std::size_t>(width), static_cast<std::size_t>(width),
                      static_cast<std::size_t>(height), hipMemcpyDeviceToHost),
          "hipMemcpy2D download Y failed");
    check(hipMemcpy2D(uvPlane, static_cast<std::size_t>(uvPitch),
                      src + static_cast<std::size_t>(width) * height,
                      static_cast<std::size_t>(width), static_cast<std::size_t>(width),
                      static_cast<std::size_t>(height / 2), hipMemcpyDeviceToHost),
          "hipMemcpy2D download UV failed");
}

Letterbox launchNv12Letterbox(const void* deviceNv12, int sourceWidth, int sourceHeight,
                              void* tensor, int tensorType,
                              int targetWidth, int targetHeight) {
    if (!deviceNv12 || !tensor || sourceWidth <= 0 || sourceHeight <= 0 ||
        targetWidth <= 0 || targetHeight <= 0) {
        throw std::invalid_argument("invalid HIP preprocessing buffer or shape");
    }
    const float scale = std::min(static_cast<float>(targetWidth) / sourceWidth,
                                 static_cast<float>(targetHeight) / sourceHeight);
    const Letterbox transform{scale,
                              (targetWidth - sourceWidth * scale) * 0.5F,
                              (targetHeight - sourceHeight * scale) * 0.5F};
    const auto* base = static_cast<const unsigned char*>(deviceNv12);
    const unsigned char* yPlane = base;
    const unsigned char* uvPlane = base + static_cast<std::size_t>(sourceWidth) * sourceHeight;
    const dim3 block(16, 16);
    const dim3 grid((targetWidth + block.x - 1) / block.x,
                    (targetHeight + block.y - 1) / block.y);
    if (tensorType == 0) {
        nv12LetterboxKernel<float><<<grid, block>>>(
            yPlane, sourceWidth, uvPlane, sourceWidth, sourceWidth, sourceHeight,
            static_cast<float*>(tensor), targetWidth, targetHeight,
            transform.scale, transform.padX, transform.padY);
    } else if (tensorType == 1) {
        nv12LetterboxKernel<__half><<<grid, block>>>(
            yPlane, sourceWidth, uvPlane, sourceWidth, sourceWidth, sourceHeight,
            static_cast<__half*>(tensor), targetWidth, targetHeight,
            transform.scale, transform.padX, transform.padY);
    } else {
        throw std::runtime_error("ONNX Runtime input must be FP32 or FP16");
    }
    check(hipGetLastError(), "NV12 HIP preprocessing launch failed");
    return transform;
}

void launchNv12ScaleOverlay(const void* sourceNv12, int sourceWidth, int sourceHeight,
                            void* destinationNv12, int destinationWidth, int destinationHeight,
                            const void* deviceBoxes, int boxCount,
                            const void* deviceLabels, int labelCount,
                            int labelRegionX1, int labelRegionY1,
                            int labelRegionX2, int labelRegionY2,
                            const void* deviceFont, int glyphWidth, int glyphHeight) {
    if (!sourceNv12 || !destinationNv12 || sourceWidth <= 0 || sourceHeight <= 0 ||
        destinationWidth <= 0 || destinationHeight <= 0 ||
        (destinationWidth & 1) || (destinationHeight & 1)) {
        throw std::invalid_argument("invalid HIP scale buffers or shape");
    }
    const dim3 block(16, 16);
    const dim3 grid((destinationWidth + block.x - 1) / block.x,
                    (destinationHeight + block.y - 1) / block.y);
    nv12ScaleKernel<<<grid, block>>>(
        static_cast<const unsigned char*>(sourceNv12), sourceWidth, sourceHeight,
        static_cast<unsigned char*>(destinationNv12), destinationWidth, destinationHeight);
    if (boxCount > 0 && deviceBoxes) {
        const int threads = 64;
        const int blocks = (boxCount + threads - 1) / threads;
        nv12DrawBoxesKernel<<<blocks, threads>>>(
            static_cast<unsigned char*>(destinationNv12), destinationWidth, destinationHeight,
            static_cast<const GpuBox*>(deviceBoxes), boxCount);
    }
    if (labelCount > 0 && deviceLabels && deviceFont && glyphWidth > 0 && glyphHeight > 0) {
        const int regionX = std::max(0, labelRegionX1);
        const int regionY = std::max(0, labelRegionY1);
        const int regionX2 = std::min(destinationWidth, labelRegionX2);
        const int regionY2 = std::min(destinationHeight, labelRegionY2);
        const int regionWidth = regionX2 - regionX;
        const int regionHeight = regionY2 - regionY;
        if (regionWidth > 0 && regionHeight > 0) {
            const dim3 labelBlock(16, 16);
            const dim3 labelGrid((regionWidth + labelBlock.x - 1) / labelBlock.x,
                                 (regionHeight + labelBlock.y - 1) / labelBlock.y);
            nv12DrawLabelsKernel<<<labelGrid, labelBlock>>>(
                static_cast<unsigned char*>(destinationNv12), destinationWidth, destinationHeight,
                static_cast<const GpuLabel*>(deviceLabels), labelCount,
                static_cast<const unsigned char*>(deviceFont), glyphWidth, glyphHeight,
                regionX, regionY);
        }
    }
    check(hipGetLastError(), "NV12 HIP scale/overlay launch failed");
}

}  // namespace easyaiot::amd
