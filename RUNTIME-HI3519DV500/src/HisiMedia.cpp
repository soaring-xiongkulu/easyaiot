#include "HisiMedia.h"

extern "C" {
#include <libavcodec/avcodec.h>
#include <libavformat/avformat.h>
#include <libavutil/avutil.h>
}

#include "ot_buffer.h"
#include "ot_common.h"
#include "ot_common_sys.h"
#include "ot_common_vb.h"
#include "ot_common_vdec.h"
#include "ot_common_venc.h"
#include "ot_common_video.h"
#include "ot_common_vpss.h"
#include "ss_mpi_sys.h"
#include "ss_mpi_sys_bind.h"
#include "ss_mpi_sys_mem.h"
#include "ss_mpi_vb.h"
#include "ss_mpi_vdec.h"
#include "ss_mpi_venc.h"
#include "ss_mpi_vpss.h"

#include <unistd.h>

#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstring>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <thread>

namespace easyaiot::hisi {
namespace {

constexpr int kAiWidth = 640;
constexpr int kAiHeight = 640;
constexpr int kVpssGrp = 0;
constexpr int kVpssChnOut = 0;
constexpr int kVpssChnAi = 1;
constexpr int kVdecChn = 0;
constexpr int kVencChn = 0;
constexpr int kMaxVdecRefFrame = 2;
constexpr int kAiQueueDepth = 2;

std::string hexError(td_s32 code) {
    std::ostringstream output;
    output << "0x" << std::hex << static_cast<unsigned int>(code);
    return output.str();
}

void checkMpp(td_s32 ret, const char* what) {
    if (ret != TD_SUCCESS) {
        throw std::runtime_error(std::string(what) + " failed: " + hexError(ret));
    }
}

}  // namespace

HisiMedia::HisiMedia(const RuntimeConfig& config) : config_(config) {
    fps_ = std::clamp(config_.fps, 1, 60);
    outputWidth_ = config_.outputWidth;
    outputHeight_ = config_.outputHeight;
}

HisiMedia::~HisiMedia() { stop(); }

void HisiMedia::validateHardware() const {
    const char* nodes[] = {"/dev/svp_npu", "/dev/hi_mpi", "/dev/hi_sys"};
    int present = 0;
    for (const char* node : nodes) {
        if (::access(node, F_OK) == 0) ++present;
    }
    if (present == 0) {
        std::cerr << "[HISI MPP] warning: none of /dev/svp_npu,/dev/hi_mpi,/dev/hi_sys found; "
                     "MPP/SVP initialization will fail if drivers are not loaded\n";
    }
}

void HisiMedia::start() {
    bool expected = false;
    if (!running_.compare_exchange_strong(expected, true)) return;
    stopRequested_.store(false);
    try {
        avformat_network_init();
        if (!openDemux(true)) {
            throw std::runtime_error("failed to open RTSP source: " + config_.source);
        }
        int width = sourceWidth_.load();
        int height = sourceHeight_.load();
        maxWidth_ = std::max(config_.width, width);
        maxHeight_ = std::max(config_.height, height);
        // Align to even dimensions for MPP.
        maxWidth_ = (maxWidth_ + 1) & ~1;
        maxHeight_ = (maxHeight_ + 1) & ~1;
        outputWidth_ = std::min(outputWidth_, maxWidth_) & ~1;
        outputHeight_ = std::min(outputHeight_, maxHeight_) & ~1;

        bool h265 = false;
        if (format_ && videoStreamIndex_ >= 0) {
            AVCodecParameters* codecpar = format_->streams[videoStreamIndex_]->codecpar;
            h265 = codecpar->codec_id == AV_CODEC_ID_HEVC;
            if (codecpar->codec_id != AV_CODEC_ID_H264 && codecpar->codec_id != AV_CODEC_ID_HEVC) {
                throw std::runtime_error("unsupported RTSP video codec (H264/H265 only)");
            }
        }
        initSystemAndVb(maxWidth_, maxHeight_);
        initVdec(maxWidth_, maxHeight_, h265, fps_);
        initVpss(maxWidth_, maxHeight_, outputWidth_, outputHeight_);
        if (config_.enableRtmp) initVenc(outputWidth_, outputHeight_, fps_);

        std::cerr << "[HISI MPP] started source=" << config_.source
                  << " source_size=" << width << "x" << height
                  << " max=" << maxWidth_ << "x" << maxHeight_
                  << " output=" << outputWidth_ << "x" << outputHeight_
                  << " codec=" << (h265 ? "hevc" : "h264")
                  << " venc=" << (vencCreated_ ? "h264" : "off") << '\n';

        demuxThread_ = std::thread(&HisiMedia::demuxLoop, this);
    } catch (...) {
        running_.store(false);
        deinitMpp();
        closeDemux();
        throw;
    }
}

void HisiMedia::stop() {
    if (!running_.exchange(false)) return;
    stopRequested_.store(true);
    if (demuxThread_.joinable()) demuxThread_.join();
    if (vdecCreated_) {
        ot_vdec_stream eos{};
        eos.end_of_stream = TD_TRUE;
        ss_mpi_vdec_send_stream(kVdecChn, &eos, 100);
    }
    deinitMpp();
    closeDemux();
    avformat_network_deinit();
}

void HisiMedia::initSystemAndVb(int maxWidth, int maxHeight) {
    ot_pic_buf_attr attr{};
    attr.width = static_cast<td_u32>(maxWidth);
    attr.height = static_cast<td_u32>(maxHeight);
    attr.align = OT_DEFAULT_ALIGN;
    attr.bit_width = OT_DATA_BIT_WIDTH_8;
    attr.pixel_format = OT_PIXEL_FORMAT_YVU_SEMIPLANAR_420;
    attr.compress_mode = OT_COMPRESS_MODE_NONE;
    attr.video_format = OT_VIDEO_FORMAT_LINEAR;

    ot_vb_cfg vb{};
    vb.max_pool_cnt = 1;
    vb.common_pool[0].blk_size = ot_common_get_pic_buf_size(&attr);
    vb.common_pool[0].blk_cnt = 16;

    ss_mpi_sys_exit();
    ss_mpi_vb_exit_mod_common_pool(OT_VB_UID_VDEC);
    ss_mpi_vb_exit();
    checkMpp(ss_mpi_vb_set_cfg(&vb), "ss_mpi_vb_set_cfg");
    checkMpp(ss_mpi_vb_init(), "ss_mpi_vb_init");
    checkMpp(ss_mpi_sys_init(), "ss_mpi_sys_init");
    sysInited_ = true;
}

void HisiMedia::initVdec(int maxWidth, int maxHeight, bool h265, int fps) {
    (void)fps;
    const ot_payload_type type = h265 ? OT_PT_H265 : OT_PT_H264;
    ot_pic_buf_attr bufAttr{};
    bufAttr.width = static_cast<td_u32>(maxWidth);
    bufAttr.height = static_cast<td_u32>(maxHeight);
    bufAttr.align = 0;
    bufAttr.bit_width = OT_DATA_BIT_WIDTH_8;
    bufAttr.pixel_format = OT_PIXEL_FORMAT_YVU_SEMIPLANAR_420;

    const td_u32 picBufSize = ot_vdec_get_pic_buf_size(type, &bufAttr);
    const td_u32 tmvBufSize = h265
        ? ot_vdec_get_tmv_buf_size(type, maxWidth, maxHeight)
        : 0;

    ot_vb_cfg vb{};
    vb.common_pool[0].blk_size = picBufSize;
    vb.common_pool[0].blk_cnt = static_cast<td_u32>(std::max(4, config_.decoderSurfaces));
    if (tmvBufSize > 0) {
        vb.common_pool[1].blk_size = tmvBufSize;
        vb.common_pool[1].blk_cnt = kMaxVdecRefFrame + 1;
        vb.max_pool_cnt = 2;
    } else {
        vb.max_pool_cnt = 1;
    }
    ss_mpi_vb_exit_mod_common_pool(OT_VB_UID_VDEC);
    checkMpp(ss_mpi_vb_set_mod_pool_cfg(OT_VB_UID_VDEC, &vb), "ss_mpi_vb_set_mod_pool_cfg");
    checkMpp(ss_mpi_vb_init_mod_common_pool(OT_VB_UID_VDEC), "ss_mpi_vb_init_mod_common_pool");

    ot_vdec_mod_param modParam{};
    checkMpp(ss_mpi_vdec_get_mod_param(&modParam), "ss_mpi_vdec_get_mod_param");
    modParam.vb_src = OT_VB_SRC_MOD;
    checkMpp(ss_mpi_vdec_set_mod_param(&modParam), "ss_mpi_vdec_set_mod_param");

    ot_vdec_chn_attr attr{};
    attr.type = type;
    attr.mode = OT_VDEC_SEND_MODE_FRAME;
    attr.pic_width = static_cast<td_u32>(maxWidth);
    attr.pic_height = static_cast<td_u32>(maxHeight);
    attr.stream_buf_size = static_cast<td_u32>(maxWidth) * static_cast<td_u32>(maxHeight);
    attr.frame_buf_size = picBufSize;
    attr.frame_buf_cnt = static_cast<td_u32>(std::max(4, config_.decoderSurfaces));
    attr.video_attr.ref_frame_num = kMaxVdecRefFrame;
    attr.video_attr.temporal_mvp_en = h265 ? TD_TRUE : TD_FALSE;
    checkMpp(ss_mpi_vdec_create_chn(kVdecChn, &attr), "ss_mpi_vdec_create_chn");
    vdecCreated_ = true;

    ot_vdec_chn_param chnParam{};
    checkMpp(ss_mpi_vdec_get_chn_param(kVdecChn, &chnParam), "ss_mpi_vdec_get_chn_param");
    chnParam.display_frame_num = 1;
    chnParam.video_param.dec_mode = OT_VIDEO_DEC_MODE_IP;
    chnParam.video_param.compress_mode = OT_COMPRESS_MODE_NONE;
    chnParam.video_param.video_format = OT_VIDEO_FORMAT_TILE_64x16;
    chnParam.video_param.out_order = OT_VIDEO_OUT_ORDER_DEC;
    checkMpp(ss_mpi_vdec_set_chn_param(kVdecChn, &chnParam), "ss_mpi_vdec_set_chn_param");
    checkMpp(ss_mpi_vdec_set_display_mode(kVdecChn, OT_VIDEO_DISPLAY_MODE_PREVIEW),
             "ss_mpi_vdec_set_display_mode");
    checkMpp(ss_mpi_vdec_start_recv_stream(kVdecChn), "ss_mpi_vdec_start_recv_stream");
}

void HisiMedia::initVpss(int maxWidth, int maxHeight, int outputWidth, int outputHeight) {
    ot_vpss_grp_attr grpAttr{};
    grpAttr.ie_en = TD_FALSE;
    grpAttr.dci_en = TD_FALSE;
    grpAttr.buf_share_en = TD_FALSE;
    grpAttr.mcf_en = TD_FALSE;
    grpAttr.max_width = static_cast<td_u32>(maxWidth);
    grpAttr.max_height = static_cast<td_u32>(maxHeight);
    grpAttr.dynamic_range = OT_DYNAMIC_RANGE_SDR8;
    grpAttr.pixel_format = OT_PIXEL_FORMAT_YVU_SEMIPLANAR_420;
    grpAttr.dei_mode = OT_VPSS_DEI_MODE_OFF;
    grpAttr.buf_share_chn = OT_VPSS_CHN0;
    grpAttr.frame_rate.src_frame_rate = -1;
    grpAttr.frame_rate.dst_frame_rate = -1;
    checkMpp(ss_mpi_vpss_create_grp(kVpssGrp, &grpAttr), "ss_mpi_vpss_create_grp");
    checkMpp(ss_mpi_vpss_start_grp(kVpssGrp), "ss_mpi_vpss_start_grp");
    vpssCreated_ = true;

    auto makeChnAttr = [](int width, int height, ot_aspect_ratio_type aspect) {
        ot_vpss_chn_attr attr{};
        attr.mirror_en = TD_FALSE;
        attr.flip_en = TD_FALSE;
        attr.border_en = TD_FALSE;
        attr.width = static_cast<td_u32>(width);
        attr.height = static_cast<td_u32>(height);
        attr.depth = 2;
        attr.chn_mode = OT_VPSS_CHN_MODE_USER;
        attr.video_format = OT_VIDEO_FORMAT_LINEAR;
        attr.dynamic_range = OT_DYNAMIC_RANGE_SDR8;
        attr.pixel_format = OT_PIXEL_FORMAT_YVU_SEMIPLANAR_420;
        attr.compress_mode = OT_COMPRESS_MODE_NONE;
        attr.aspect_ratio.mode = aspect;
        attr.aspect_ratio.bg_color = 0x727272;  // training letterbox gray (114,114,114)
        attr.frame_rate.src_frame_rate = -1;
        attr.frame_rate.dst_frame_rate = -1;
        return attr;
    };

    if (config_.enableRtmp) {
        auto outAttr = makeChnAttr(outputWidth, outputHeight, OT_ASPECT_RATIO_NONE);
        checkMpp(ss_mpi_vpss_set_chn_attr(kVpssGrp, kVpssChnOut, &outAttr),
                 "ss_mpi_vpss_set_chn_attr chn0");
        checkMpp(ss_mpi_vpss_enable_chn(kVpssGrp, kVpssChnOut), "ss_mpi_vpss_enable_chn chn0");
    }

    auto aiAttr = makeChnAttr(kAiWidth, kAiHeight, OT_ASPECT_RATIO_AUTO);
    aiAttr.depth = kAiQueueDepth;
    checkMpp(ss_mpi_vpss_set_chn_attr(kVpssGrp, kVpssChnAi, &aiAttr),
             "ss_mpi_vpss_set_chn_attr chn1");
    checkMpp(ss_mpi_vpss_enable_chn(kVpssGrp, kVpssChnAi), "ss_mpi_vpss_enable_chn chn1");

    ot_mpp_chn src{};
    src.mod_id = OT_ID_VDEC;
    src.dev_id = kVdecChn;
    src.chn_id = 0;
    ot_mpp_chn dst{};
    dst.mod_id = OT_ID_VPSS;
    dst.dev_id = kVpssGrp;
    dst.chn_id = 0;
    checkMpp(ss_mpi_sys_bind(&src, &dst), "ss_mpi_sys_bind vdec->vpss");
}

void HisiMedia::initVenc(int outputWidth, int outputHeight, int fps) {
    ot_venc_chn_attr attr{};
    attr.venc_attr.type = OT_PT_H264;
    attr.venc_attr.max_pic_width = static_cast<td_u32>(outputWidth);
    attr.venc_attr.max_pic_height = static_cast<td_u32>(outputHeight);
    attr.venc_attr.pic_width = static_cast<td_u32>(outputWidth);
    attr.venc_attr.pic_height = static_cast<td_u32>(outputHeight);
    attr.venc_attr.buf_size = OT_ALIGN_UP(
        static_cast<td_u32>(outputWidth) * static_cast<td_u32>(outputHeight) * 3 / 4, 64);
    attr.venc_attr.profile = 0;
    attr.venc_attr.is_by_frame = TD_TRUE;
    attr.venc_attr.h264_attr.frame_buf_ratio = 70;
    attr.venc_attr.h264_attr.rcn_ref_share_buf_en = TD_TRUE;
    attr.rc_attr.rc_mode = OT_VENC_RC_MODE_H264_CBR;
    attr.rc_attr.h264_cbr.gop = static_cast<td_u32>(config_.gop);
    attr.rc_attr.h264_cbr.stats_time = 1;
    attr.rc_attr.h264_cbr.src_frame_rate = static_cast<td_u32>(fps);
    attr.rc_attr.h264_cbr.dst_frame_rate = static_cast<td_u32>(fps);
    attr.rc_attr.h264_cbr.bit_rate = static_cast<td_u32>(config_.bitrateKbps);
    attr.gop_attr.gop_mode = OT_VENC_GOP_MODE_NORMAL_P;
    attr.gop_attr.normal_p.ip_qp_delta = 0;
    checkMpp(ss_mpi_venc_create_chn(kVencChn, &attr), "ss_mpi_venc_create_chn");
    vencCreated_ = true;
    ot_venc_start_param startParam{};
    startParam.recv_pic_num = -1;
    checkMpp(ss_mpi_venc_start_chn(kVencChn, &startParam), "ss_mpi_venc_start_chn");
}

void HisiMedia::deinitMpp() {
    if (vencCreated_) {
        ss_mpi_venc_stop_chn(kVencChn);
        ss_mpi_venc_destroy_chn(kVencChn);
        vencCreated_ = false;
    }
    if (vdecCreated_) {
        ot_mpp_chn src{};
        src.mod_id = OT_ID_VDEC;
        src.dev_id = kVdecChn;
        src.chn_id = 0;
        ot_mpp_chn dst{};
        dst.mod_id = OT_ID_VPSS;
        dst.dev_id = kVpssGrp;
        dst.chn_id = 0;
        ss_mpi_sys_unbind(&src, &dst);
    }
    if (vpssCreated_) {
        ss_mpi_vpss_disable_chn(kVpssGrp, kVpssChnAi);
        if (config_.enableRtmp) {
            ss_mpi_vpss_disable_chn(kVpssGrp, kVpssChnOut);
        }
        ss_mpi_vpss_stop_grp(kVpssGrp);
        ss_mpi_vpss_destroy_grp(kVpssGrp);
        vpssCreated_ = false;
    }
    if (vdecCreated_) {
        ss_mpi_vdec_stop_recv_stream(kVdecChn);
        ss_mpi_vdec_destroy_chn(kVdecChn);
        vdecCreated_ = false;
    }
    if (sysInited_) {
        ss_mpi_sys_exit();
        ss_mpi_vb_exit_mod_common_pool(OT_VB_UID_VDEC);
        ss_mpi_vb_exit();
        sysInited_ = false;
    }
}

bool HisiMedia::openDemux(bool updateSourceSize) {
    AVFormatContext* format = avformat_alloc_context();
    if (!format) return false;
    format->interrupt_callback.callback = [](void* opaque) -> int {
        auto* self = static_cast<HisiMedia*>(opaque);
        return self && self->stopRequested_.load() ? 1 : 0;
    };
    format->interrupt_callback.opaque = this;

    AVDictionary* options = nullptr;
    av_dict_set(&options, "rtsp_transport", "tcp", 0);
    av_dict_set(&options, "stimeout", "5000000", 0);
    av_dict_set(&options, "fflags", "nobuffer", 0);
    av_dict_set(&options, "flags", "low_delay", 0);
    int ret = avformat_open_input(&format, config_.source.c_str(), nullptr, &options);
    av_dict_free(&options);
    if (ret < 0) {
        char error[256] = {0};
        av_strerror(ret, error, sizeof(error));
        std::cerr << "[HISI RTSP] open failed: " << error << '\n';
        return false;
    }
    ret = avformat_find_stream_info(format, nullptr);
    if (ret < 0) {
        avformat_close_input(&format);
        std::cerr << "[HISI RTSP] find_stream_info failed\n";
        return false;
    }
    const int streamIndex = av_find_best_stream(format, AVMEDIA_TYPE_VIDEO, -1, -1, nullptr, 0);
    if (streamIndex < 0) {
        avformat_close_input(&format);
        std::cerr << "[HISI RTSP] no video stream\n";
        return false;
    }
    const AVCodecParameters* codecpar = format->streams[streamIndex]->codecpar;
    if (updateSourceSize) {
        if (codecpar->width > 0 && codecpar->height > 0) {
            sourceWidth_.store(codecpar->width);
            sourceHeight_.store(codecpar->height);
        }
        const AVRational rate = format->streams[streamIndex]->avg_frame_rate.num > 0
            ? format->streams[streamIndex]->avg_frame_rate
            : format->streams[streamIndex]->r_frame_rate;
        if (rate.num > 0 && rate.den > 0) {
            const int fps = static_cast<int>(rate.num / rate.den + 0.5);
            if (fps >= 1 && fps <= 60) fps_ = fps;
        }
    }
    {
        std::lock_guard<std::mutex> lock(demuxMutex_);
        format_ = format;
        videoStreamIndex_ = streamIndex;
    }
    std::cerr << "[HISI RTSP] connected " << config_.source << " codec="
              << (codecpar->codec_id == AV_CODEC_ID_HEVC ? "hevc" : "h264")
              << " size=" << codecpar->width << "x" << codecpar->height
              << " fps=" << fps_ << '\n';
    return true;
}

void HisiMedia::closeDemux() {
    std::lock_guard<std::mutex> lock(demuxMutex_);
    if (format_) {
        avformat_close_input(&format_);
        format_ = nullptr;
    }
    videoStreamIndex_ = -1;
}

void HisiMedia::reconnect() {
    closeDemux();
    while (running_.load() && !stopRequested_.load()) {
        std::this_thread::sleep_for(std::chrono::milliseconds(500));
        if (openDemux(true)) return;
        std::this_thread::sleep_for(std::chrono::milliseconds(1500));
    }
}

void HisiMedia::demuxLoop() {
    AVPacket* packet = av_packet_alloc();
    if (!packet) return;
    std::uint64_t pts = 0;
    const td_u64 ptsStep = static_cast<td_u64>(1000 / std::max(1, fps_));
    while (running_.load() && !stopRequested_.load()) {
        AVFormatContext* format = nullptr;
        int streamIndex = -1;
        {
            std::lock_guard<std::mutex> lock(demuxMutex_);
            format = format_;
            streamIndex = videoStreamIndex_;
        }
        if (!format || streamIndex < 0) {
            reconnect();
            continue;
        }
        const int ret = av_read_frame(format, packet);
        if (ret < 0) {
            if (stopRequested_.load()) break;
            std::cerr << "[HISI RTSP] read interrupted, reconnecting\n";
            reconnect();
            continue;
        }
        if (packet->stream_index != streamIndex) {
            av_packet_unref(packet);
            continue;
        }
        ot_vdec_stream stream{};
        stream.addr = packet->data;
        stream.len = static_cast<td_u32>(packet->size);
        stream.end_of_frame = TD_TRUE;
        stream.end_of_stream = TD_FALSE;
        stream.need_display = TD_TRUE;
        stream.pts = pts;
        pts += ptsStep;
        td_s32 sendRet = TD_FAILURE;
        for (int attempt = 0; attempt < 20 && running_.load(); ++attempt) {
            sendRet = ss_mpi_vdec_send_stream(kVdecChn, &stream, 100);
            if (sendRet == TD_SUCCESS) break;
            if (sendRet != OT_ERR_VDEC_BUF_FULL) {
                break;
            }
            std::this_thread::sleep_for(std::chrono::milliseconds(5));
        }
        av_packet_unref(packet);
        if (sendRet != TD_SUCCESS) {
            std::cerr << "[HISI VDEC] send_stream failed: " << hexError(sendRet) << '\n';
            std::this_thread::sleep_for(std::chrono::milliseconds(20));
        }
    }
    av_packet_free(&packet);
}

bool HisiMedia::acquireInferFrame(std::vector<std::uint8_t>& nv12, int timeoutMs) {
    if (!vpssCreated_) return false;
    ot_video_frame_info frame{};
    const td_s32 ret = ss_mpi_vpss_get_chn_frame(kVpssGrp, kVpssChnAi, &frame, timeoutMs);
    if (ret != TD_SUCCESS) return false;
    const auto& vf = frame.video_frame;
    if (vf.width != kAiWidth || vf.height != kAiHeight) {
        ss_mpi_vpss_release_chn_frame(kVpssGrp, kVpssChnAi, &frame);
        return false;
    }
    const std::size_t ySize = static_cast<std::size_t>(kAiWidth) * kAiHeight;
    const std::size_t uvSize = ySize / 2;
    const std::size_t yStride = vf.stride[0];
    const std::size_t uvStride = vf.stride[1];
    const td_u32 yMapSize = static_cast<td_u32>(yStride * kAiHeight);
    const td_u32 uvMapSize = static_cast<td_u32>(uvStride * (kAiHeight / 2));
    const auto* ySrc = static_cast<const std::uint8_t*>(
        ss_mpi_sys_mmap(vf.phys_addr[0], yMapSize));
    const auto* uvSrc = static_cast<const std::uint8_t*>(
        ss_mpi_sys_mmap(vf.phys_addr[1], uvMapSize));
    if (!ySrc || !uvSrc) {
        if (ySrc) ss_mpi_sys_munmap(const_cast<std::uint8_t*>(ySrc), yMapSize);
        if (uvSrc) ss_mpi_sys_munmap(const_cast<std::uint8_t*>(uvSrc), uvMapSize);
        ss_mpi_vpss_release_chn_frame(kVpssGrp, kVpssChnAi, &frame);
        return false;
    }
    nv12.resize(ySize + uvSize);
    if (yStride == static_cast<std::size_t>(kAiWidth)) {
        std::memcpy(nv12.data(), ySrc, ySize);
    } else {
        for (int row = 0; row < kAiHeight; ++row) {
            std::memcpy(nv12.data() + static_cast<std::size_t>(row) * kAiWidth,
                        ySrc + static_cast<std::size_t>(row) * yStride, kAiWidth);
        }
    }
    auto* uvDst = nv12.data() + ySize;
    if (uvStride == static_cast<std::size_t>(kAiWidth)) {
        std::memcpy(uvDst, uvSrc, uvSize);
    } else {
        for (int row = 0; row < kAiHeight / 2; ++row) {
            std::memcpy(uvDst + static_cast<std::size_t>(row) * kAiWidth,
                        uvSrc + static_cast<std::size_t>(row) * uvStride, kAiWidth);
        }
    }
    ss_mpi_sys_munmap(const_cast<std::uint8_t*>(ySrc), yMapSize);
    ss_mpi_sys_munmap(const_cast<std::uint8_t*>(uvSrc), uvMapSize);
    ss_mpi_vpss_release_chn_frame(kVpssGrp, kVpssChnAi, &frame);
    return true;
}

bool HisiMedia::encodeFrame(const std::vector<Detection>& outputDetections, bool draw,
                            int timeoutMs) {
    if (!vpssCreated_ || !vencCreated_) return false;
    ot_video_frame_info frame{};
    const td_s32 ret = ss_mpi_vpss_get_chn_frame(kVpssGrp, kVpssChnOut, &frame, timeoutMs);
    if (ret != TD_SUCCESS) return false;
    if (draw && !outputDetections.empty()) {
        drawOverlay(&frame, outputDetections);
    }
    const td_s32 sendRet = ss_mpi_venc_send_frame(kVencChn, &frame, timeoutMs);
    ss_mpi_vpss_release_chn_frame(kVpssGrp, kVpssChnOut, &frame);
    if (sendRet != TD_SUCCESS) {
        throw std::runtime_error("ss_mpi_venc_send_frame failed: " + hexError(sendRet));
    }
    return true;
}

bool HisiMedia::nextVencPacket(std::vector<std::uint8_t>& packet, int timeoutMs) {
    if (!vencCreated_) return false;
    ot_venc_chn_status status{};
    if (ss_mpi_venc_query_status(kVencChn, &status) != TD_SUCCESS) return false;
    if (status.cur_packs == 0) return false;
    ot_venc_stream stream{};
    stream.pack_cnt = status.cur_packs;
    stream.pack = static_cast<ot_venc_pack*>(std::malloc(sizeof(ot_venc_pack) * status.cur_packs));
    if (!stream.pack) return false;
    std::memset(stream.pack, 0, sizeof(ot_venc_pack) * status.cur_packs);
    const td_s32 ret = ss_mpi_venc_get_stream(kVencChn, &stream, timeoutMs);
    if (ret != TD_SUCCESS) {
        std::free(stream.pack);
        return false;
    }
    packet.clear();
    for (td_u32 i = 0; i < stream.pack_cnt; ++i) {
        const auto& pack = stream.pack[i];
        if (!pack.addr || pack.len == 0) continue;
        packet.insert(packet.end(), pack.addr, pack.addr + pack.len);
    }
    ss_mpi_venc_release_stream(kVencChn, &stream);
    std::free(stream.pack);
    return !packet.empty();
}

void HisiMedia::requestIdr() {
    if (vencCreated_) ss_mpi_venc_request_idr(kVencChn, TD_TRUE);
}

void HisiMedia::sourceSize(int& width, int& height) const {
    width = sourceWidth_.load();
    height = sourceHeight_.load();
}

std::string HisiMedia::decoderName() const { return "mpp-vdec"; }

std::string HisiMedia::encoderName() const { return "mpp-venc-h264"; }

void HisiMedia::drawOverlay(const void* frameInfo,
                            const std::vector<Detection>& detections) const {
    const auto* info = static_cast<const ot_video_frame_info*>(frameInfo);
    const auto& vf = info->video_frame;
    const int width = static_cast<int>(vf.width);
    const int height = static_cast<int>(vf.height);
    const int yStride = static_cast<int>(vf.stride[0]);
    const int uvStride = static_cast<int>(vf.stride[1]);
    const td_u32 yMapSize = static_cast<td_u32>(vf.stride[0]) * vf.height;
    const td_u32 uvMapSize = static_cast<td_u32>(vf.stride[1]) * (vf.height / 2);
    auto* yPlane = static_cast<std::uint8_t*>(ss_mpi_sys_mmap(vf.phys_addr[0], yMapSize));
    auto* uvPlane = static_cast<std::uint8_t*>(ss_mpi_sys_mmap(vf.phys_addr[1], uvMapSize));
    if (!yPlane || !uvPlane) {
        if (yPlane) ss_mpi_sys_munmap(yPlane, yMapSize);
        if (uvPlane) ss_mpi_sys_munmap(uvPlane, uvMapSize);
        return;
    }

    auto putY = [&](int x, int y) {
        if (x >= 0 && x < width && y >= 0 && y < height) {
            yPlane[static_cast<std::size_t>(y) * yStride + x] = 235;
        }
    };
    auto putUv = [&](int x, int y) {
        const int cx = x / 2;
        const int cy = y / 2;
        if (cx >= 0 && cx < width / 2 && cy >= 0 && cy < height / 2) {
            const std::size_t offset = static_cast<std::size_t>(cy) * uvStride + cx * 2;
            uvPlane[offset] = 128;
            uvPlane[offset + 1] = 128;
        }
    };
    constexpr int thickness = 2;
    for (const auto& det : detections) {
        const int x1 = std::clamp(static_cast<int>(std::lround(det.x1)), 0, width - 1);
        const int y1 = std::clamp(static_cast<int>(std::lround(det.y1)), 0, height - 1);
        const int x2 = std::clamp(static_cast<int>(std::lround(det.x2)), 0, width - 1);
        const int y2 = std::clamp(static_cast<int>(std::lround(det.y2)), 0, height - 1);
        if (x2 <= x1 || y2 <= y1) continue;
        for (int t = 0; t < thickness; ++t) {
            for (int x = x1; x <= x2; ++x) {
                putY(x, y1 + t);
                putY(x, y2 - t);
                putUv(x, y1 + t);
                putUv(x, y2 - t);
            }
            for (int y = y1; y <= y2; ++y) {
                putY(x1 + t, y);
                putY(x2 - t, y);
                putUv(x1 + t, y);
                putUv(x2 - t, y);
            }
        }
    }
    ss_mpi_sys_munmap(yPlane, yMapSize);
    ss_mpi_sys_munmap(uvPlane, uvMapSize);
}

}  // namespace easyaiot::hisi
