#include "RuntimeTarget.h"
#include "Config.h"
#include "Detection.h"
#include "MediaGeometry.h"

#include <cmath>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <unistd.h>

using namespace easyaiot::ascend;

namespace {

void require(bool condition, const char* message) {
    if (!condition) throw std::runtime_error(message);
}

template <typename Action>
void reject(Action action, const char* message) {
    try {
        action();
    } catch (const std::exception&) {
        return;
    }
    throw std::runtime_error(message);
}

void detectionContract() {
    const auto fit = letterbox(1920, 1080, 640, 640);
    require(fit.width == 640 && fit.height == 360 && fit.left == 0 && fit.top == 140,
            "incorrect 16:9 letterbox");
    const auto oddFit = letterbox(958, 632, 640, 640);
    require(oddFit.height % 2 == 0 && oddFit.top % 2 == 0, "NV12 letterbox must be even");
    reject([] { letterbox(1, 4096, 640, 640); }, "tiny ROI accepted");

    const float bad = std::numeric_limits<float>::quiet_NaN();
    const std::vector<float> rows{
        320, 320, 100, 100, 0.9F, 0.1F,
        320, 320, 100, 100, 0.8F, 0.2F,
        320, 320, 100, 100, 0.2F, 0.7F,
        320,  30, 100,  20, 0.9F, 0.1F,
        bad, 320, 100, 100, 0.9F, 0.1F,
    };
    const auto expected = decodeYolo(rows.data(), YoloOutput::parse({1, 5, 6}, 2), fit, 0.5F, 0.45F);
    require(expected.size() == 2 && expected[0].classId == 0 && expected[1].classId == 1,
            "class-aware NMS or invalid-box filtering failed");
    require(std::abs(expected[0].left - 810) < 0.01F && std::abs(expected[0].top - 390) < 0.01F,
            "coordinates were not mapped to the source");
    std::vector<float> cols(rows.size());
    for (std::size_t row = 0; row < 5; ++row) {
        for (std::size_t col = 0; col < 6; ++col) cols[col * 5 + row] = rows[row * 6 + col];
    }
    const auto transposed = decodeYolo(cols.data(), YoloOutput::parse({1, 6, 5}, 2), fit, 0.5F, 0.45F);
    require(transposed.size() == 2 && transposed[0].top == expected[0].top &&
            transposed[1].score == expected[1].score, "YOLO tensor layouts disagree");
    reject([] { YoloOutput::parse({2, 84, 8400}, 80); }, "dynamic/batched output accepted");
    reject([] { YoloOutput::parse({1, 84, 84}, 80); }, "ambiguous YOLO layout accepted");
    reject([] { YoloOutput::parse({1, 84, 0}, 80); }, "empty tensor accepted");
}

void mediaContract() {
    const MediaProfile p310{16, 256};
    const MediaProfile b310{2, 128};
    const auto actual = mediaProfileForSoc(std::string(kSocPrefix) + "1");
    const bool is310P = std::string_view(kRuntimeTarget) == "ascend310p";
    const auto expected = is310P ? p310 : b310;
    require(actual.widthAlignment == expected.widthAlignment &&
            actual.decoderChannels == expected.decoderChannels, "incorrect selected DVPP profile");
    if (!is310P) {
        const auto b4 = mediaProfileForSoc("Ascend310B4");
        require(b4.widthAlignment == expected.widthAlignment &&
                b4.decoderChannels == expected.decoderChannels, "incorrect Ascend310B4 DVPP profile");
    }
    reject([&] { mediaProfileForSoc(is310P ? "Ascend310B1" : "Ascend310P1"); },
           "sibling Ascend family accepted");
    reject([] { mediaProfileForSoc("Ascend310"); }, "original Ascend 310 accepted");

    const auto padded = nv12Layout(1922, 1080, p310);
    const auto packed = nv12Layout(1922, 1080, b310);
    require(padded.widthStride == 1936 && padded.heightStride == 1080 &&
            padded.bytes == 1936 * 1080 * 3 / 2, "310P buffer sizing ignored the padded stride");
    require(packed.widthStride == 1922 && packed.heightStride == 1080 &&
            packed.bytes == 1922 * 1080 * 3 / 2, "310B buffer sizing changed");
    require(nv12Layout(640, 640, p310).bytes == 640 * 640 * 3 / 2,
            "aligned 310P frame must match the packed AIPP input");

    const auto pFit = letterbox(1080, 1920, 656, 640, p310.widthAlignment);
    require(pFit.width == 352 && pFit.height == 640 && pFit.left == 144 && pFit.top == 0,
            "310P portrait ROI must align both paste width and left offset");
    const auto bFit = letterbox(1080, 1920, 656, 640, b310.widthAlignment);
    require(bFit.width == 360 && bFit.left == 148, "310B portrait ROI behavior changed");
    reject([&] { letterbox(1080, 1920, 642, 640, p310.widthAlignment); },
           "misaligned 310P canvas accepted");

    const float box[]{320, 320, 176, 320, 0.9F};
    const auto detections = decodeYolo(box, YoloOutput::parse({1, 5, 1}, 1), pFit, 0.5F, 0.45F);
    require(detections.size() == 1 && std::abs(detections[0].left - 270) < 0.01F &&
            std::abs(detections[0].top - 480) < 0.01F, "inverse mapping ignored the 310P paste ROI");
}

struct Fixture {
    Fixture() {
        char path[] = "/tmp/easyaiot-ascend-test-XXXXXX";
        const auto* created = mkdtemp(path);
        if (!created) throw std::runtime_error("mkdtemp failed");
        root = created;
    }
    ~Fixture() {
        std::error_code ignored;
        std::filesystem::remove_all(root, ignored);
    }

    std::filesystem::path root;
};

void configContract() {
    const Fixture fixture;
    const auto ini = fixture.root / "task.ini";
    std::ofstream(fixture.root / "one.om") << "om";
    std::ofstream(fixture.root / "two.om") << "om";
    std::ofstream(fixture.root / "not-a-model.onnx") << "onnx";
    std::ofstream(fixture.root / "labels.txt") << "person\r\n\ncar\r\n";
    const std::string minimal = "[video]\nrtsp_url=rtsp://camera/stream\n[ai]\n"
                                "model_path=one.om\nclasses_path=labels.txt\n";
    const bool is310P = std::string_view(kRuntimeTarget) == "ascend310p";
    const char* siblingTarget = is310P ? "ascend310b" : "ascend310p";
    std::ofstream(ini) << minimal << "[task]\ntarget=" << siblingTarget << '\n';
    reject([&] { Config::load(ini.string()); }, "sibling module INI accepted");
    std::ofstream(ini) << minimal << "[task]\ntarget=" << kRuntimeTarget
                       << "\n[ascend]\nvdec_channel=" << kDecoderChannels << '\n';
    reject([&] { Config::load(ini.string()); }, "out-of-range VDEC channel accepted");
    std::ofstream(ini) << minimal << "model_path_2=two.om\nclasses_path_2=labels.txt\nmodel_id_2=12\n";
    std::filesystem::create_directory(fixture.root / "services");
    const auto link = fixture.root / "services" / "enabled.ini";
    std::filesystem::create_symlink(ini, link);
    const auto loaded = Config::load(link.string());
    require(loaded.models.size() == 2 && loaded.models[1].id == 12 &&
            loaded.models[0].classes.at(1) == "car", "multi-model or relative path resolution failed");
    std::ofstream(ini) << minimal << "[ascend]\nvdec_channel=" << kDecoderChannels - 1 << '\n';
    require(Config::load(ini.string()).vdecChannel == kDecoderChannels - 1,
            "last VDEC channel was rejected by the INI parser");
    std::ofstream(ini) << minimal << "[ascend]\nvdec_channel=auto\n[alarm]\nalert_class_names=[\"person\"]\n";
    const auto automatic = Config::load(ini.string());
    require(automatic.vdecChannel == -1 && automatic.alertClassNames == "[\"person\"]",
            "VIDEO auto channel or alarm labels were not parsed");
    std::ofstream(ini) << minimal << "[ascend]\ndecoder=ffmpeg\n";
    require(Config::load(ini.string()).decoder == "ffmpeg", "FFmpeg decoder option rejected");
    std::ofstream(ini) << minimal << "[ascend]\ndecoder=invalid\n";
    reject([&] { Config::load(ini.string()); }, "invalid decoder accepted");
    std::ofstream(ini) << minimal << "frame_skip=1x\n";
    reject([&] { Config::load(ini.string()); }, "invalid frame skip accepted");
    std::ofstream(ini) << minimal << "classes_path_1=labels.txt\n";
    reject([&] { Config::load(ini.string()); }, "unpaired model entry accepted");
    std::ofstream(ini) << minimal << "[video_task]\ntask_type=snap\n";
    reject([&] { Config::load(ini.string()); }, "unsupported task mode accepted");
    std::ofstream(ini) << "[video]\nrtsp_url=rtsp://camera/stream\n"
                         "[ai]\nmodel_path=not-a-model.onnx\nclasses_path=labels.txt\n";
    reject([&] { Config::load(ini.string()); }, "ONNX accepted by the runtime");
}

}  // namespace

int main() {
    try {
        detectionContract();
        mediaContract();
        configContract();
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
