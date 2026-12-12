#include <cerrno>
#include <csignal>
#include <cstring>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <vector>

#include <unistd.h>

#include "camera/camera_source.hpp"
#include "common/clock.hpp"
#include "memory/shared_buffer.hpp"
#include "nlohmann/json.hpp"
#include "qnn/qnn_runtime.hpp"
#include "qnn/vision.hpp"

namespace {
using nlohmann::json;
volatile std::sig_atomic_t stopped = 0;
void stop(int) { stopped = 1; }

bool write_all(int fd, const void* data, size_t bytes) {
    auto* next = static_cast<const uint8_t*>(data);
    while (bytes && !stopped) {
        const auto count = ::write(fd, next, bytes);
        if (count < 0 && errno == EINTR) continue;
        if (count <= 0) return false;
        next += count;
        bytes -= size_t(count);
    }
    return bytes == 0;
}

void copy_plane(uint8_t* out, const uint8_t* in, int stride, int width, int rows) {
    if (!in || stride < width) throw std::runtime_error("invalid NV12 plane");
    for (int row = 0; row < rows; ++row)
        std::memcpy(out + size_t(row) * width, in + size_t(row) * stride, width);
}

int run(const json& config, int output_fd) {
    const auto& camera_config = config.at("camera");
    const auto& npu = config.at("yolox");
    rpm::CameraConfig camera_args;
    camera_args.width = camera_config.at("width").get<int>();
    camera_args.height = camera_config.at("height").get<int>();
    camera_args.fps = camera_config.at("fps").get<int>();
    camera_args.flush_sink_on_stop = true;
    const int width = camera_args.width, height = camera_args.height;
    if (width < 2 || height < 2 || width % 2 || height % 2 || camera_args.fps < 1)
        throw std::runtime_error("camera requires positive, even NV12 dimensions and positive fps");

    auto backend = rpm::QnnBackend::create();
    if (npu.at("perf_burst").get<bool>() && !backend->set_perf_burst())
        std::cerr << "QNN burst mode unavailable\n";

    // Keep buffers alive until the graph releases its binding set.
    std::vector<std::unique_ptr<rpm::SharedBuffer>> buffers;
    rpm::QnnModel model(backend, npu.at("context").get<std::string>(), "yolox");
    if (model.inputs().size() != 1 || model.outputs().size() != 3 ||
        model.outputs()[0].bytes != model.outputs()[1].bytes * 4 ||
        model.outputs()[1].bytes != model.outputs()[2].bytes)
        throw std::runtime_error("unexpected YOLOX context input/output layout");
    const auto& input = model.inputs()[0];
    rpm::Preprocessor preprocess(input, width, height);
    rpm::YoloxParams params;
    params.score_thr = npu.at("score_threshold").get<float>();
    params.nms_iou = npu.at("nms_iou").get<float>();
    params.max_det = npu.at("max_detections").get<int>();

    const bool shared = npu.at("shared_buffers").get<bool>();
    const auto kind = shared ? rpm::BufferKind::RpcMem : rpm::BufferKind::Heap;
    const auto mode = shared ? rpm::BindMode::MemHandleIon : rpm::BindMode::Raw;
    buffers.push_back(rpm::SharedBuffer::allocate(kind, input.bytes, "fusion/yolox/input"));
    std::vector<rpm::SharedBuffer*> outputs;
    for (const auto& spec : model.outputs()) {
        buffers.push_back(rpm::SharedBuffer::allocate(kind, spec.bytes, "fusion/yolox/" + spec.name));
        outputs.push_back(buffers.back().get());
    }
    const int binding = model.add_binding_set({buffers.front().get()}, outputs, mode);
    const rpm::SharedBuffer* const post_outputs[] = {outputs[0], outputs[1], outputs[2]};
    std::cerr << "YOLOX context loaded via " << rpm::to_string(mode) << '\n';
    rpm::CameraSource camera(camera_args);
    std::cerr << "Starting camera: " << camera.pipeline_desc() << '\n';
    camera.start();
    std::cerr << "Waiting for camera frames\n";

    const size_t y_bytes = size_t(width) * height;
    std::vector<uint8_t> pixels(y_bytes + y_bytes / 2);
    int64_t last_frame = rpm::now_ns();
    int64_t last_valid_receive = last_frame, previous_capture = 0;
    unsigned discarded_timestamps = 0;
    bool first = true;
    while (!stopped) {
        auto frame = camera.pull(150);
        if (!frame) {
            if (!stopped && (camera.eos() || rpm::now_ns() - last_frame > 4'000'000'000LL)) {
                std::cerr << "QMMF stopped delivering frames; shutting down camera\n";
                throw std::runtime_error("QMMF returned no camera frames");
            }
            continue;
        }
        last_frame = rpm::now_ns();
        const auto meta = frame->meta;
        if (meta.width != unsigned(width) || meta.height != unsigned(height))
            throw std::runtime_error("camera resolution differs from calibration");
        const double capture_lag_ms = rpm::ms(meta.receive_timestamp_ns - meta.capture_timestamp_ns);
        if (!frame->has_capture_pts || meta.capture_timestamp_ns <= previous_capture ||
            capture_lag_ms < -10 || capture_lag_ms > 2000) {
            if (++discarded_timestamps <= 3)
                std::cerr << "Skipping frame " << meta.frame_id
                          << ": invalid camera PTS (capture-to-dequeue " << capture_lag_ms << " ms)\n";
            if (last_frame - last_valid_receive > 4'000'000'000LL)
                throw std::runtime_error("QMMF did not provide a usable camera timestamp for four seconds");
            continue;
        }
        previous_capture = meta.capture_timestamp_ns;
        last_valid_receive = last_frame;
        if (first) std::cerr << "Received first QMMF frame\n";

        copy_plane(pixels.data(), frame->y, frame->y_stride, width, height);
        copy_plane(pixels.data() + y_bytes, frame->uv, frame->uv_stride, width, height / 2);
        frame.reset();  // Return the camera buffer before HTP runs.
        auto& tensor = *buffers.front();
        tensor.begin_cpu_access(true);
        preprocess.run({pixels.data(), pixels.data() + y_bytes, width, width, width, height},
                       tensor.as<uint8_t>());
        tensor.end_cpu_access(true);
        const auto qnn_start = rpm::now_ns();
        if (first) std::cerr << "Starting first YOLOX inference\n";
        model.execute(binding);
        if (first) std::cerr << "First YOLOX inference complete\n";
        first = false;
        const double qnn_ms = rpm::ms(rpm::now_ns() - qnn_start);
        for (auto* output : outputs) output->begin_cpu_access(false);
        const auto detected = rpm::postprocess_yolox(model, post_outputs, preprocess.lb(), params);
        for (auto* output : outputs) output->end_cpu_access(false);

        auto detections = json::array();
        for (const auto& d : detected) {
            const char* label = d.cls >= 0 && d.cls < 80 ? rpm::kCoco80[d.cls] : "unknown";
            detections.push_back({{"class_id", d.cls}, {"label", label}, {"score", d.score},
                                  {"box", {d.x0, d.y0, d.x1, d.y1}}});
        }
        const auto header = json{
            {"frame_id", meta.frame_id}, {"capture_ns", meta.capture_timestamp_ns},
            {"dequeue_ns", meta.receive_timestamp_ns}, {"qnn_ms", qnn_ms},
            {"width", width}, {"height", height}, {"detections", std::move(detections)},
        }.dump();
        const uint32_t len = uint32_t(header.size());
        const uint8_t prefix[] = {uint8_t(len >> 24), uint8_t(len >> 16), uint8_t(len >> 8), uint8_t(len)};
        if (!write_all(output_fd, prefix, sizeof prefix) || !write_all(output_fd, header.data(), header.size()) ||
            !write_all(output_fd, pixels.data(), pixels.size()))
            break;
    }
    camera.stop();
    return 0;
}
}  // namespace

int main(int argc, char** argv) {
    if (argc != 3) {
        std::cerr << "usage: fusion_camera CONFIG PIPE_FD\n";
        return 2;
    }
    struct sigaction action {};
    action.sa_handler = stop;
    sigemptyset(&action.sa_mask);
    sigaction(SIGINT, &action, nullptr);
    sigaction(SIGTERM, &action, nullptr);
    std::signal(SIGPIPE, SIG_IGN);
    try {
        std::ifstream config(argv[1]);
        if (!config) throw std::runtime_error("cannot open fusion configuration");
        return run(json::parse(config), std::stoi(argv[2]));
    } catch (const std::exception& error) {
        std::cerr << "fusion_camera: " << error.what() << '\n';
        return 1;
    }
}
