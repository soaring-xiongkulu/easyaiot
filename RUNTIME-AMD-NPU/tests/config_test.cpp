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
    const auto model = writeFile("runtime_amd_npu_test.onnx", "not-a-real-model");
    const auto classes = writeFile("runtime_amd_npu_test.names", "person\n");
    const auto vitisai = writeFile("runtime_amd_npu_test_vitisai.json", "{}\n");
    const auto config = writeFile("runtime_amd_npu_test.ini",
        "[task]\nid=4\n[video]\nrtsp_url=rtsp://127.0.0.1/test\nwidth=1280\nheight=720\nfps=25\n"
        "rtmp_url=rtmp://127.0.0.1:1935/ai/t4_test\n"
        "[android]\n[amd]\nhip_device=0\ninfer_streams=2\ndecoder_surfaces=12\n"
        "output_width=1280\noutput_height=720\n"
        "[npu]\nconfig_file=" + vitisai + "\ncache_dir=/tmp/runtime_amd_npu_cache\n"
        "[ai]\nmodel_path=" + model + "\nclasses_path=" + classes + "\n"
        "[features]\nenable_rtmp=true\n");
    auto parsed = ConfigParser::load(config);
    assert(parsed.taskId == 4);
    assert(parsed.models.size() == 1);
    assert(parsed.models[0].vitisaiConfigFile == vitisai);
    assert(parsed.models[0].cacheKey == "runtime_amd_npu_test");
    assert(parsed.inferStreams == 2);
    assert(parsed.decoderSurfaces == 12);
    assert(parsed.requireNpu);
    assert(parsed.enableRtmp);
    assert(parsed.requireVaapiEncode);
    assert(parsed.encoder == "h264_vaapi");

    const auto noRtmp = writeFile("runtime_amd_npu_test_nortmp.ini",
        "[video]\nrtsp_url=rtsp://127.0.0.1/test\n"
        "[npu]\nconfig_file=" + vitisai + "\n"
        "[ai]\nmodel_path=" + model + "\nclasses_path=" + classes + "\n");
    assert(!ConfigParser::load(noRtmp).enableRtmp);

    const auto bad = writeFile("runtime_amd_npu_test_bad.ini",
        "[onnx]\n[video]\nrtsp_url=rtsp://127.0.0.1/test\n"
        "[npu]\nconfig_file=" + vitisai + "\n"
        "[ai]\nmodel_path=" + writeFile("runtime_amd_npu_bad.engine", "x") +
        "\nclasses_path=" + classes + "\n");
    bool rejected = false;
    try { ConfigParser::load(bad); } catch (const std::exception&) { rejected = true; }
    assert(rejected);

    const auto fallback = writeFile("runtime_amd_npu_test_fallback.ini",
        "[video]\nrtsp_url=rtsp://127.0.0.1/test\n"
        "[amd]\nrequire_rocm=false\n"
        "[npu]\nconfig_file=" + vitisai + "\n"
        "[ai]\nmodel_path=" + model + "\nclasses_path=" + classes + "\n");
    rejected = false;
    try { ConfigParser::load(fallback); } catch (const std::exception&) { rejected = true; }
    assert(rejected);

    const auto noNpu = writeFile("runtime_amd_npu_test_nonpu.ini",
        "[video]\nrtsp_url=rtsp://127.0.0.1/test\n"
        "[npu]\nconfig_file=" + vitisai + "\nrequire_npu=false\n"
        "[ai]\nmodel_path=" + model + "\nclasses_path=" + classes + "\n");
    rejected = false;
    try { ConfigParser::load(noNpu); } catch (const std::exception&) { rejected = true; }
    assert(rejected);

    const auto noVitisai = writeFile("runtime_amd_npu_test_novitisai.ini",
        "[video]\nrtsp_url=rtsp://127.0.0.1/test\n"
        "[ai]\nmodel_path=" + model + "\nclasses_path=" + classes + "\n");
    rejected = false;
    try { ConfigParser::load(noVitisai); } catch (const std::exception&) { rejected = true; }
    assert(rejected);

    for (const auto& item : {"runtime_amd_npu_test.onnx", "runtime_amd_npu_test.names",
                             "runtime_amd_npu_test_vitisai.json", "runtime_amd_npu_test.ini",
                             "runtime_amd_npu_test_nortmp.ini", "runtime_amd_npu_test_bad.ini",
                             "runtime_amd_npu_bad.engine", "runtime_amd_npu_test_fallback.ini",
                             "runtime_amd_npu_test_nonpu.ini", "runtime_amd_npu_test_novitisai.ini"}) {
        std::filesystem::remove(dir / item);
    }
    return 0;
}
