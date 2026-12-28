#pragma once

extern "C" {
#include <libavformat/avformat.h>
}

namespace runtime::rk3576 {

inline void setRtspOptions(AVDictionary** options) {
    av_dict_set(options, "rtsp_transport", "tcp", 0);
    // Bound the initial packet burst that avformat_find_stream_info buffers.
    av_dict_set(options, "analyzeduration", "500000", 0);
    // FFmpeg 4.x interprets "timeout" as a request to listen for clients.
#if LIBAVFORMAT_VERSION_MAJOR < 59
    av_dict_set(options, "stimeout", "5000000", 0);
#else
    av_dict_set(options, "timeout", "5000000", 0);
#endif
}

}  // namespace runtime::rk3576
