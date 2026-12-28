#include "NvDecoder.h"

#include <cudaEGL.h>
#include <cuda_runtime_api.h>
#include <gst/app/gstappsink.h>
#include <nvbufsurface.h>

#include <chrono>
#include <stdexcept>
#include <utility>

namespace easyaiot::nvidia {
namespace {

void checkDriver(CUresult result, const char* operation) {
    if (result == CUDA_SUCCESS) return;
    const char* reason = nullptr;
    cuGetErrorString(result, &reason);
    throw std::runtime_error(std::string(operation) + ": " + (reason ? reason : "CUDA driver error"));
}

// A sample pins the converter pool slot until all users of its planes are done.
// Map only the NvBufSurface descriptor on the host, never the video pixels.
struct MappedSample {
    explicit MappedSample(GstSample* value) : sample(value), buffer(gst_sample_get_buffer(value)) {}
    ~MappedSample() {
        // A ring eviction may run on a dispatcher thread with no current CUDA context.
        if (resource) {
            const bool pushed = cuCtxPushCurrent(context) == CUDA_SUCCESS;
            cuGraphicsUnregisterResource(resource);
            if (pushed) cuCtxPopCurrent(&context);
        }
        if (surface) NvBufSurfaceUnMapEglImage(surface, 0);
        if (map.data) gst_buffer_unmap(buffer, &map);
        gst_sample_unref(sample);
    }

    GstSample* sample;
    GstBuffer* buffer;
    GstMapInfo map{};
    NvBufSurface* surface{nullptr};
    CUcontext context{nullptr};
    CUgraphicsResource resource{nullptr};
};

DeviceFrame mapFrame(GstSample* sample, std::uint64_t sequence) {
    auto owner = std::make_shared<MappedSample>(sample);
    auto* caps = gst_sample_get_caps(sample);
    if (!caps || gst_caps_is_empty(caps) ||
        !gst_caps_features_contains(gst_caps_get_features(caps, 0), "memory:NVMM")) {
        throw std::runtime_error("Jetson decoder requires NVMM memory");
    }
    if (!owner->buffer || !gst_buffer_map(owner->buffer, &owner->map, GST_MAP_READ) ||
        owner->map.size < sizeof(NvBufSurface)) {
        throw std::runtime_error("cannot map NVMM surface descriptor");
    }
    auto* surface = reinterpret_cast<NvBufSurface*>(owner->map.data);
    if (surface->batchSize != 1 || !surface->surfaceList ||
        surface->memType != NVBUF_MEM_SURFACE_ARRAY) {
        throw std::runtime_error("expected a single Jetson NVMM surface array");
    }
    const auto& plane = surface->surfaceList[0];
    if (plane.layout != NVBUF_LAYOUT_PITCH || plane.planeParams.num_planes != 2 ||
        !plane.width || !plane.height || plane.width % 2 || plane.height % 2) {
        throw std::runtime_error("expected even-sized pitch-linear NV12 from nvvidconv");
    }
    if (NvBufSurfaceMapEglImage(surface, 0) != 0) {
        throw std::runtime_error("NvBufSurfaceMapEglImage failed");
    }
    owner->surface = surface;
    checkDriver(cuCtxGetCurrent(&owner->context), "get Jetson CUDA context");
    checkDriver(cuGraphicsEGLRegisterImage(&owner->resource, plane.mappedAddr.eglImage,
                                           CU_GRAPHICS_MAP_RESOURCE_FLAGS_READ_ONLY),
                "register NVMM EGL image");
    CUeglFrame egl{};
    checkDriver(cuGraphicsResourceGetMappedEglFrame(&egl, owner->resource, 0, 0),
                "get CUDA EGL frame");
    if (egl.frameType != CU_EGL_FRAME_TYPE_PITCH || egl.planeCount != 2 ||
        !egl.frame.pPitch[0] || !egl.frame.pPitch[1]) {
        throw std::runtime_error("CUDA EGL image has no pitch-linear NV12 planes");
    }
    return {sequence, std::move(owner),
            static_cast<const unsigned char*>(egl.frame.pPitch[0]),
            static_cast<const unsigned char*>(egl.frame.pPitch[1]),
            static_cast<int>(plane.planeParams.pitch[0]), static_cast<int>(plane.planeParams.pitch[1]),
            static_cast<int>(plane.width), static_cast<int>(plane.height)};
}
}  // namespace

struct NvDecoder::Pipeline {
    GstElement* pipeline{nullptr};
    GstElement* sink{nullptr};
    GstBus* bus{nullptr};
    std::chrono::steady_clock::time_point lastFrame{std::chrono::steady_clock::now()};

    ~Pipeline() {
        if (pipeline) gst_element_set_state(pipeline, GST_STATE_NULL);
        if (bus) gst_object_unref(bus);
        if (sink) gst_object_unref(sink);
        if (pipeline) gst_object_unref(pipeline);
    }
};

void NvDecoder::validateHardware() {
    gst_init(nullptr, nullptr);
    for (const auto* name : {"nvv4l2decoder", "nvvidconv", "appsink"}) {
        auto* factory = gst_element_factory_find(name);
        if (!factory) throw std::runtime_error(std::string("missing Jetson GStreamer plugin: ") + name);
        gst_object_unref(factory);
    }
}

NvDecoder::NvDecoder(std::string source, int cudaDevice, int extraSurfaces)
    : pipeline_(std::make_unique<Pipeline>()) {
    if (cudaSetDevice(cudaDevice) != cudaSuccess || cudaFree(nullptr) != cudaSuccess) {
        throw std::runtime_error("initialize Jetson CUDA primary context failed");
    }
    const bool rtsp = source.rfind("rtsp://", 0) == 0 || source.rfind("rtsps://", 0) == 0;
    // Set location as a property so credentials and special characters cannot
    // change the pipeline. parsebin selects the RTP depayloader and parser only.
    std::string description = rtsp
        ? "rtspsrc name=source protocols=tcp latency=120 ! application/x-rtp,media=video ! "
        : "filesrc name=source ! qtdemux ! video/x-h264;video/x-h265 ! ";
    description += "parsebin ! video/x-h264;video/x-h265 ! nvv4l2decoder ! "
                   "nvvidconv bl-output=false output-buffers=" + std::to_string(extraSurfaces) +
                   " ! video/x-raw(memory:NVMM),format=NV12 ! "
                   "appsink name=frames sync=true max-buffers=2 drop=false wait-on-eos=false";
    GError* error = nullptr;
    pipeline_->pipeline = gst_parse_launch(description.c_str(), &error);
    if (error || !pipeline_->pipeline) {
        std::string reason = error ? error->message : "invalid pipeline";
        g_clear_error(&error);
        throw std::runtime_error("create Jetson decode pipeline: " + reason);
    }
    auto* input = gst_bin_get_by_name(GST_BIN(pipeline_->pipeline), "source");
    g_object_set(input, "location", source.c_str(), nullptr);
    gst_object_unref(input);
    pipeline_->sink = gst_bin_get_by_name(GST_BIN(pipeline_->pipeline), "frames");
    pipeline_->bus = gst_element_get_bus(pipeline_->pipeline);
    if (gst_element_set_state(pipeline_->pipeline, GST_STATE_PLAYING) == GST_STATE_CHANGE_FAILURE) {
        throw std::runtime_error("start Jetson NVDEC pipeline failed");
    }
}

NvDecoder::~NvDecoder() = default;

DeviceFrame NvDecoder::next() {
    auto* sink = GST_APP_SINK(pipeline_->sink);
    if (auto* message = gst_bus_pop_filtered(pipeline_->bus, GST_MESSAGE_ERROR)) {
        GError* error = nullptr;
        gst_message_parse_error(message, &error, nullptr);
        std::string reason = error->message;
        g_error_free(error);
        gst_message_unref(message);
        throw std::runtime_error("Jetson NVDEC: " + reason);
    }
    if (auto* sample = gst_app_sink_try_pull_sample(sink, 200 * GST_MSECOND)) {
        pipeline_->lastFrame = std::chrono::steady_clock::now();
        return mapFrame(sample, ++sequence_);
    }
    if (std::chrono::steady_clock::now() - pipeline_->lastFrame > std::chrono::seconds(15)) {
        throw std::runtime_error("Jetson NVDEC: no frame for 15 seconds");
    }
    if (gst_app_sink_is_eos(sink)) throw std::runtime_error("Jetson NVDEC stream ended");
    return {};
}

}  // namespace easyaiot::nvidia
