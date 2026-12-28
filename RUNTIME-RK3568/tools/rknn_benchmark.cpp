#include "YoloThreadPool.h"
#include "rk3568/platform.h"

#include <algorithm>
#include <chrono>
#include <cstdlib>
#include <cstring>
#include <deque>
#include <dlfcn.h>
#include <fstream>
#include <glog/logging.h>
#include <iostream>
#include <linux/dma-buf.h>
#include <mpp_buffer.h>
#include <sys/ioctl.h>
#include <opencv2/imgcodecs.hpp>
#include <opencv2/imgproc.hpp>
#include <string>
#include <string_view>
#include <thread>
#include <vector>

namespace {

struct BenchmarkBuffer {
    MppBufferGroup group{nullptr};
    MppBuffer buffer{nullptr};

    ~BenchmarkBuffer() {
        if (buffer) mpp_buffer_put(buffer);
        if (group) mpp_buffer_group_put(group);
    }
};

bool makeBenchmarkFrame(const cv::Mat& image, BenchmarkBuffer& storage,
                        runtime::rk3568::FrameView& frame) {
    // Match the NV12 DMA-BUF that the MPP decoder supplies during RTSP inference.
    cv::Mat padded;
    cv::copyMakeBorder(image, padded, 0, image.rows % 2, 0, image.cols % 2, cv::BORDER_REPLICATE);
    cv::Mat yuv;
    cv::cvtColor(padded, yuv, cv::COLOR_BGR2YUV_I420);

    const int stride = (padded.cols + 15) & ~15;
    const size_t ySize = static_cast<size_t>(stride) * padded.rows;
    if (mpp_buffer_group_get_internal(&storage.group, MPP_BUFFER_TYPE_DMA_HEAP) != MPP_OK ||
        !storage.group ||
        mpp_buffer_get(storage.group, &storage.buffer, ySize + ySize / 2) != MPP_OK ||
        !storage.buffer) {
        return false;
    }
    auto* pixels = static_cast<uint8_t*>(mpp_buffer_get_ptr(storage.buffer));
    const int fd = mpp_buffer_get_fd(storage.buffer);
    // The MPP SDK shipped with Debian 11 lacks mpp_buffer_sync_begin/end.
    dma_buf_sync sync{DMA_BUF_SYNC_START | DMA_BUF_SYNC_WRITE};
    if (!pixels || fd < 0 || ioctl(fd, DMA_BUF_IOCTL_SYNC, &sync) < 0) return false;

    const auto* luma = yuv.ptr<uint8_t>();
    const auto* u = luma + static_cast<size_t>(padded.cols) * padded.rows;
    const auto* v = u + static_cast<size_t>(padded.cols / 2) * (padded.rows / 2);
    std::memset(pixels, 16, ySize);
    std::memset(pixels + ySize, 128, ySize / 2);
    for (int row = 0; row < padded.rows; ++row) {
        std::memcpy(pixels + static_cast<size_t>(row) * stride,
                    luma + static_cast<size_t>(row) * padded.cols, padded.cols);
    }
    for (int row = 0; row < padded.rows / 2; ++row) {
        auto* uvLine = pixels + ySize + static_cast<size_t>(row) * stride;
        const size_t offset = static_cast<size_t>(row) * (padded.cols / 2);
        for (int col = 0; col < padded.cols / 2; ++col) {
            uvLine[2 * col] = u[offset + col];
            uvLine[2 * col + 1] = v[offset + col];
        }
    }
    sync.flags = DMA_BUF_SYNC_END | DMA_BUF_SYNC_WRITE;
    if (ioctl(fd, DMA_BUF_IOCTL_SYNC, &sync) < 0) return false;

    frame.dmaFd = fd;
    frame.width = padded.cols;
    frame.height = padded.rows;
    frame.widthStride = stride;
    frame.heightStride = padded.rows;
    frame.format = runtime::rk3568::FrameFormat::NV12;
    return true;
}

int checkModel(char* path) {
    Dl_info runtime{};
    const char* library = dladdr(reinterpret_cast<void*>(&rknn_init), &runtime) && runtime.dli_fname
        ? runtime.dli_fname : "unknown";
    std::cerr << "RKNN_CHECK model=" << path << " librknnrt=" << library << "\n";
    rknn_context context = 0;
    const int initResult = rknn_init(&context, path, 0, 0, nullptr);
    if (initResult != RKNN_SUCC) {
        std::cerr << "RKNN_CHECK_FAIL rknn_init ret=" << initResult << "\n";
        return 67;
    }

    rknn_sdk_version version{};
    const int queryResult = rknn_query(context, RKNN_QUERY_SDK_VERSION, &version, sizeof(version));
    const int destroyResult = rknn_destroy(context);
    if (queryResult != RKNN_SUCC || destroyResult != RKNN_SUCC) {
        std::cerr << "RKNN_CHECK_FAIL rknn_query ret=" << queryResult
                  << " rknn_destroy ret=" << destroyResult << "\n";
        return 67;
    }
    std::cout << "RKNN_CHECK_OK api=" << version.api_version
              << " driver=" << version.drv_version << "\n";
    return 0;
}

std::vector<std::string> readClasses(const std::string& path) {
    std::vector<std::string> classes;
    if (path.empty()) return classes;
    std::ifstream input(path);
    std::string line;
    while (std::getline(input, line)) {
        if (!line.empty()) classes.push_back(line);
    }
    return classes;
}

void drainReady(YoloThreadPool& pool, std::deque<int>& pending) {
    for (auto iterator = pending.begin(); iterator != pending.end();) {
        std::vector<DetectObject> detections;
        if (pool.getTargetResultNonBlock(detections, 0, 0, *iterator) == 0) {
            iterator = pending.erase(iterator);
        } else {
            ++iterator;
        }
    }
}

void keepLanesBusy(YoloThreadPool& pool,
                   const runtime::rk3568::FrameView& frame,
                   std::deque<int>& pending,
                   int& nextFrameId,
                   size_t inFlight) {
    drainReady(pool, pending);
    while (pending.size() < inFlight && pool.failedTasks() == 0) {
        const int frameId = nextFrameId++;
        if (pool.submitTask(frame, 0, 0, frameId) != 0) break;
        pending.push_back(frameId);
    }
}

}  // namespace

int main(int argc, char** argv) {
    google::InitGoogleLogging(argv[0]);
    FLAGS_logtostderr = true;
    const bool checkOnly = argc >= 2 && std::string_view(argv[1]) == "--check-model";
    if (argc < 3 || argc > 6 || (checkOnly && argc != 3)) {
        std::cerr << "用法: " << argv[0]
                  << " <yolov8n-int8.rknn> <test.jpg> [seconds=15] [target_fps=10] [classes.txt]\n"
                  << "     " << argv[0] << " --check-model <model.rknn>\n";
        return 64;
    }
    if (checkOnly) return checkModel(argv[2]);
    if (!runtime::rk3568::requirePlatform()) return 65;

    const int seconds = argc >= 4 ? std::max(3, std::atoi(argv[3])) : 15;
    const double targetFps = argc >= 5 ? std::max(1.0, std::atof(argv[4])) : 10.0;
    const std::vector<std::string> classes = argc >= 6 ? readClasses(argv[5])
                                                        : std::vector<std::string>{};
    cv::Mat image = cv::imread(argv[2], cv::IMREAD_COLOR);
    if (image.empty()) {
        std::cerr << "BENCH_FAIL: 无法读取测试图片 " << argv[2] << "\n";
        return 66;
    }

    BenchmarkBuffer imageBuffer;
    runtime::rk3568::FrameView frame;
    if (!makeBenchmarkFrame(image, imageBuffer, frame)) {
        std::cerr << "BENCH_FAIL: 无法准备 NV12 DMA-BUF 测试帧\n";
        return 66;
    }

    YoloThreadPool pool;
    YoloThreadPool::ModelSpec model;
    model.key = "yolov8n-rk3568-int8";
    model.modelPath = argv[1];
    model.classes = classes;
    if (pool.setUp({model}, 4, false, 0.25f) != 0) {
        std::cerr << "BENCH_FAIL: 单核 RKNN 线程池初始化失败\n";
        return 67;
    }

    std::vector<DetectObject> sample;
    if (pool.submitTask(frame, 0, 0, 0) != 0 ||
        pool.getTargetResult(sample, 0, 0, 0) != 0 || pool.failedTasks() != 0) {
        std::cerr << "BENCH_FAIL: 首帧推理失败\n";
        return 2;
    }
    std::cout << "RK3568_SAMPLE detections=" << sample.size() << "\n";
    for (const auto& object : sample) {
        std::cout << "  class=" << object.class_id << " name=" << object.class_name
                  << " score=" << object.class_score << "\n";
    }

    std::deque<int> pending;
    int nextFrameId = 1;
    const size_t inFlight = 4;
    const auto warmupEnd = std::chrono::steady_clock::now() + std::chrono::seconds(2);
    while (std::chrono::steady_clock::now() < warmupEnd && pool.failedTasks() == 0) {
        keepLanesBusy(pool, frame, pending, nextFrameId, inFlight);
        std::this_thread::sleep_for(std::chrono::microseconds(50));
    }
    if (pool.failedTasks() != 0) {
        std::cerr << "BENCH_FAIL: 硬件预热失败，已停止压测\n";
        return 2;
    }
    const uint64_t completedAtStart = pool.completedTasks();
    const uint64_t droppedAtStart = pool.droppedTasks();
    const auto start = std::chrono::steady_clock::now();
    const auto finish = start + std::chrono::seconds(seconds);
    while (std::chrono::steady_clock::now() < finish && pool.failedTasks() == 0) {
        keepLanesBusy(pool, frame, pending, nextFrameId, inFlight);
        std::this_thread::sleep_for(std::chrono::microseconds(50));
    }
    const auto stop = std::chrono::steady_clock::now();
    const uint64_t completed = pool.completedTasks() - completedAtStart;
    const uint64_t dropped = pool.droppedTasks() - droppedAtStart;
    const uint64_t failed = pool.failedTasks();
    const double elapsed = std::chrono::duration<double>(stop - start).count();
    const double fps = static_cast<double>(completed) / elapsed;

    std::cout << "RK3568_BENCH model=" << argv[1]
              << " workers=1 ring_depth=4"
              << " seconds=" << elapsed
              << " completed=" << completed
              << " dropped=" << dropped
              << " failed=" << failed
              << " throughput_fps=" << fps
              << " target_fps=" << targetFps << "\n";
    if (dropped != 0 || failed != 0 || fps < targetFps) {
        std::cout << "BENCH_FAIL\n";
        return 2;
    }
    std::cout << "BENCH_PASS\n";
    return 0;
}
