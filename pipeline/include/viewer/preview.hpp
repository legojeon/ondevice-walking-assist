#pragma once
#include <atomic>
#include <deque>
#include <memory>
#include <mutex>
#include <optional>
#include <sys/types.h>
#include "qnn/vision.hpp"

namespace rpm {

struct Alert;
struct AlignConfig;
struct PreviewPoint { uint32_t id; double x, y; };  // normalized camera raster
struct PreviewFrame {
    uint64_t request;
    int width, height;
    std::vector<uint8_t> nv12;
    std::optional<double> radar_skew_ms;
    bool radar_nominal_mount = false;
    std::vector<PreviewPoint> radar_points;
};

class PreviewServer {
public:
    PreviewServer(int port, int fps, bool slm_enabled);
    ~PreviewServer();
    PreviewServer(const PreviewServer&) = delete;
    PreviewServer& operator=(const PreviewServer&) = delete;
    std::shared_ptr<PreviewFrame> capture_if_requested(const NV12View& view);
    void log_alert(const Alert& alert);
    void set_slm_answer(uint64_t frame, const std::string& text);
    void publish(const PreviewFrame& preview, const DepthMap& depth, const LabelMap& seg, const SceneSnapshot& scene, bool radar_on, bool tof_enabled, const AlignConfig& align);
    std::atomic<uint64_t> sampled{0}, sent{0}, bytes{0};
private:
    struct SlmAnswer {
        uint64_t frame;
        std::string text;
    };
    struct AlertEntry {
        uint64_t id, frame;
        std::string source, message;
    };
    const bool slm_enabled_;
    const int64_t alert_session_ns_;
    std::mutex alerts_mu_;
    uint64_t next_alert_id_ = 1;
    std::deque<AlertEntry> alerts_;
    std::shared_ptr<const SlmAnswer> latest_answer_;
    int fd_ = -1;
    pid_t child_ = -1;
};
}  // namespace rpm
