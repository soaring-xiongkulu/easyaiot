#include "Config.h"

#include <cassert>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>

using easyaiot::hisi::ConfigParser;

namespace {
std::string writeFile(const std::string& name, const std::string& content) {
    const auto path = std::filesystem::temp_directory_path() / name;
    std::ofstream output(path);
    output << content;
    return path.string();
}
}

int main() {
    const auto dir = std::filesystem::temp_directory_path();
    const auto model = writeFile("runtime_hisi_test.om", "not-a-real-model");
    const auto classes = writeFile("runtime_hisi_test.names", "person\n");
    const auto config = writeFile("runtime_hisi_test.ini",
        "[task]\nid=7\ntarget=hi3519dv500\ncontrol_port=8007\n"
        "[video]\nrtsp_url=rtsp://127.0.0.1/test\nwidth=1920\nheight=1080\nfps=25\n"
        "rtmp_url=rtmp://127.0.0.1:1935/ai/t7_dev1\n"
        "[ai]\nmodel_path=" + model + "\nclasses_path=" + classes + "\nmodel_id=12\n"
        "frame_skip=4\n"
        "[hisi]\ndevice_id=0\ninfer_streams=1\ndecoder_surfaces=16\n"
        "output_width=1280\noutput_height=720\nbitrate_kbps=3500\ngop=50\n"
        "encoder=h264_venc\ndecoder=h264_vdec,hevc_vdec\nrequire_vdec=true\n"
        "require_svp=true\nrequire_venc=true\npreallocate=true\ndraw_overlay=true\n"
        "[features]\nenable_rtmp=true\nenable_alarm=true\n"
        "[alarm]\nconfidence_threshold=0.42\ncooldown_time=15\n");
    auto parsed = ConfigParser::load(config);
    assert(parsed.taskId == 7);
    assert(parsed.runtimeTarget == "hi3519dv500");
    assert(parsed.models.size() == 1);
    assert(parsed.models[0].id == 12);
    assert(parsed.frameSkip == 4);
    assert(parsed.inferStreams == 1);
    assert(parsed.decoderSurfaces == 16);
    assert(parsed.outputWidth == 1280);
    assert(parsed.outputHeight == 720);
    assert(parsed.bitrateKbps == 3500);
    assert(parsed.gop == 50);
    assert(parsed.enableRtmp);
    assert(parsed.enableAlarm);
    assert(parsed.requireVdec && parsed.requireSvp && parsed.requireVenc);
    assert(parsed.encoder == "h264_venc");
    assert(parsed.confidence > 0.419F && parsed.confidence < 0.421F);

    const auto noRtmp = writeFile("runtime_hisi_test_nortmp.ini",
        "[video]\nrtsp_url=rtsp://127.0.0.1/test\n"
        "[ai]\nmodel_path=" + model + "\nclasses_path=" + classes + "\n");
    assert(!ConfigParser::load(noRtmp).enableRtmp);

    const auto badExt = writeFile("runtime_hisi_test_bad.ini",
        "[video]\nrtsp_url=rtsp://127.0.0.1/test\n"
        "[ai]\nmodel_path=" + writeFile("runtime_hisi_bad.onnx", "x") +
        "\nclasses_path=" + classes + "\n");
    bool rejected = false;
    try { ConfigParser::load(badExt); } catch (const std::exception&) { rejected = true; }
    assert(rejected);

    const auto fallback = writeFile("runtime_hisi_test_fallback.ini",
        "[video]\nrtsp_url=rtsp://127.0.0.1/test\n"
        "[hisi]\nrequire_svp=false\n"
        "[ai]\nmodel_path=" + model + "\nclasses_path=" + classes + "\n");
    rejected = false;
    try { ConfigParser::load(fallback); } catch (const std::exception&) { rejected = true; }
    assert(rejected);

    const auto badEncoder = writeFile("runtime_hisi_test_encoder.ini",
        "[video]\nrtsp_url=rtsp://127.0.0.1/test\n"
        "[hisi]\nencoder=h264_vaapi\n"
        "[ai]\nmodel_path=" + model + "\nclasses_path=" + classes + "\n");
    rejected = false;
    try { ConfigParser::load(badEncoder); } catch (const std::exception&) { rejected = true; }
    assert(rejected);

    for (const auto& item : {"runtime_hisi_test.om", "runtime_hisi_test.names",
                             "runtime_hisi_test.ini", "runtime_hisi_test_nortmp.ini",
                             "runtime_hisi_test_bad.ini", "runtime_hisi_bad.onnx",
                             "runtime_hisi_test_fallback.ini", "runtime_hisi_test_encoder.ini"}) {
        std::filesystem::remove(dir / item);
    }
    return 0;
}
