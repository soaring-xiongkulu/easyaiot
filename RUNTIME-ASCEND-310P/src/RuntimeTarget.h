#pragma once

#include <string_view>

namespace easyaiot::ascend {

inline constexpr char kRuntimeTarget[] = "ascend310p";
inline constexpr char kRuntimeModule[] = "RUNTIME-ASCEND-310P";
inline constexpr std::string_view kSocPrefix = "Ascend310P";
inline constexpr int kVpcWidthAlignment = 16;
inline constexpr int kDecoderChannels = 256;

}  // namespace easyaiot::ascend
