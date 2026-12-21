#pragma once

#include <string_view>

namespace easyaiot::ascend {

inline constexpr char kRuntimeTarget[] = "ascend310b";
inline constexpr char kRuntimeModule[] = "RUNTIME-ASCEND-310B";
inline constexpr std::string_view kSocPrefix = "Ascend310B";
inline constexpr int kVpcWidthAlignment = 2;
inline constexpr int kDecoderChannels = 128;

}  // namespace easyaiot::ascend
