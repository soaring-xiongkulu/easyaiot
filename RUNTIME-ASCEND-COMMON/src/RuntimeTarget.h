#pragma once

#include <string_view>

namespace easyaiot::ascend {

#if defined(EASYAIOT_ASCEND_310B)
inline constexpr char kRuntimeTarget[] = "ascend310b";
inline constexpr char kRuntimeModule[] = "RUNTIME-ASCEND-310B";
inline constexpr std::string_view kSocPrefix = "Ascend310B";
inline constexpr int kVpcWidthAlignment = 2;
inline constexpr int kDecoderChannels = 128;
#elif defined(EASYAIOT_ASCEND_310P)
inline constexpr char kRuntimeTarget[] = "ascend310p";
inline constexpr char kRuntimeModule[] = "RUNTIME-ASCEND-310P";
inline constexpr std::string_view kSocPrefix = "Ascend310P";
inline constexpr int kVpcWidthAlignment = 16;
inline constexpr int kDecoderChannels = 256;
#else
#error "Configure a 310B or 310P runtime target"
#endif

}  // namespace easyaiot::ascend
