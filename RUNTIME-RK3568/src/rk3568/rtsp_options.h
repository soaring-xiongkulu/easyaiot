#pragma once

extern "C" {
#include <libavformat/version.h>
#include <libavutil/dict.h>
}

namespace runtime::rk3568 {

inline void setRtspTimeout(AVDictionary** options, const char* microseconds) {
    // On FFmpeg 4, "timeout" switches the RTSP client into listen mode.
#if LIBAVFORMAT_VERSION_MAJOR < 59
    av_dict_set(options, "stimeout", microseconds, 0);
#else
    av_dict_set(options, "timeout", microseconds, 0);
#endif
}

}  // namespace runtime::rk3568
