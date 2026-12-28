#pragma once

#include <string_view>

namespace easyaiot::ascend {

inline constexpr std::string_view kRuntimeTarget = "ascend300iduo";
inline constexpr std::string_view kRuntimeModule = "RUNTIME-ASCEND-300I-DUO";
inline constexpr std::string_view kSocPrefix = "Ascend310P";
inline constexpr int kVpcWidthAlignment = 16;
inline constexpr int kDecoderChannels = 256;

}  // namespace easyaiot::ascend
