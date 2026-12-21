#pragma once

namespace easyaiot::bm1688 {

#if defined(EASYAIOT_BM1684)
inline constexpr char kRuntimeTarget[] = "bm1684";
inline constexpr char kRuntimeName[] = "RUNTIME-BM1684";
inline constexpr char kCoreIds[] = "0";
inline constexpr char kInferEndpoint[] = "bmrt";
inline constexpr char kAlertRuntime[] = "bmrt-bm1684";
#else
inline constexpr char kRuntimeTarget[] = "bm1688";
inline constexpr char kRuntimeName[] = "RUNTIME-BM1688";
inline constexpr char kCoreIds[] = "0,1";
inline constexpr char kInferEndpoint[] = "bmrt-2core";
inline constexpr char kAlertRuntime[] = "bmrt-bm1688-2core-ring";
#endif

}  // namespace easyaiot::bm1688
