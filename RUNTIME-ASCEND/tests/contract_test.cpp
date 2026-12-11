#include "Config.h"
#include "Detection.h"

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
    std::ofstream(ini) << minimal << "model_path_2=two.om\nclasses_path_2=labels.txt\nmodel_id_2=12\n";
    std::filesystem::create_directory(fixture.root / "services");
    const auto link = fixture.root / "services" / "enabled.ini";
    std::filesystem::create_symlink(ini, link);
    const auto loaded = Config::load(link.string());
    require(loaded.models.size() == 2 && loaded.models[1].id == 12 &&
            loaded.models[0].classes.at(1) == "car", "multi-model or relative path resolution failed");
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
        configContract();
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
