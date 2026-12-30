#include "Config.h"

#include <cassert>
#include <cstdio>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>

using easyaiot::amd::ConfigParser;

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
    const auto model = writeFile("runtime_amd_test.onnx", "not-a-real-model");
    const auto classes = writeFile("runtime_amd_test.names", "person\n");
    const auto config = writeFile("runtime_amd_test.ini",
        "[task]\nid=4\n[video]\nrtsp_url=rtsp://127.0.0.1/test\nwidth=1280\nheight=720\nfps=25\n"
        "rtmp_url=rtmp://127.0.0.1:1935/ai/t4_test\n"
        "[android]\n[amd]\nhip_device=0\ninfer_streams=2\ndecoder_surfaces=12\n"
        "output_width=1280\noutput_height=720\n"
        "[ai]\nmodel_path=" + model + "\nclasses_path=" + classes + "\n"
        "[features]\nenable_rtmp=true\n");
    auto parsed = ConfigParser::load(config);
    assert(parsed.taskId == 4);
    assert(parsed.models.size() == 1);
    assert(parsed.inferStreams == 2);
    assert(parsed.decoderSurfaces == 12);
    assert(parsed.enableRtmp);
    assert(parsed.requireVaapiEncode);
    assert(parsed.encoder == "h264_vaapi");

    const auto noRtmp = writeFile("runtime_amd_test_nortmp.ini",
        "[video]\nrtsp_url=rtsp://127.0.0.1/test\n"
        "[ai]\nmodel_path=" + model + "\nclasses_path=" + classes + "\n");
    assert(!ConfigParser::load(noRtmp).enableRtmp);

    const auto bad = writeFile("runtime_amd_test_bad.ini",
        "[onnx]\n[video]\nrtsp_url=rtsp://127.0.0.1/test\n"
        "[ai]\nmodel_path=" + writeFile("runtime_amd_bad.engine", "x") +
        "\nclasses_path=" + classes + "\n");
    bool rejected = false;
    try { ConfigParser::load(bad); } catch (const std::exception&) { rejected = true; }
    assert(rejected);

    const auto fallback = writeFile("runtime_amd_test_fallback.ini",
        "[video]\nrtsp_url=rtsp://127.0.0.1/test\n"
        "[amd]\nrequire_rocm=false\n"
        "[ai]\nmodel_path=" + model + "\nclasses_path=" + classes + "\n");
    rejected = false;
    try { ConfigParser::load(fallback); } catch (const std::exception&) { rejected = true; }
    assert(rejected);
    for (const auto& item : {"runtime_amd_test.onnx", "runtime_amd_test.names",
                             "runtime_amd_test.ini", "runtime_amd_test_nortmp.ini",
                             "runtime_amd_test_bad.ini", "runtime_amd_bad.engine",
                             "runtime_amd_test_fallback.ini"}) {
        std::filesystem::remove(dir / item);
    }
    return 0;
}
