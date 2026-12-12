#include "viewer/preview.hpp"
#include "alignment/aligner.hpp"
#include "common/clock.hpp"
#include "alert/emergency.hpp"

#include <glib.h>
#include <sys/socket.h>
#include <sys/wait.h>
#include <unistd.h>
#include <algorithm>
#include <cerrno>
#include <cmath>
#include <csignal>
#include <stdexcept>
#include <nlohmann/json.hpp>

namespace rpm {
using json = nlohmann::json;

PreviewServer::PreviewServer(int port, int fps, bool slm_enabled)
    : slm_enabled_(slm_enabled), alert_session_ns_(now_ns()) {
    if (port < 1024 || port > 65535 || fps < 1 || fps > 14)
        throw std::invalid_argument("preview port must be 1024..65535 and fps 1..14");
    int sockets[2];
    if (socketpair(AF_UNIX, SOCK_SEQPACKET | SOCK_CLOEXEC, 0, sockets) < 0)
        throw std::runtime_error("preview socketpair failed");
    auto port_str = std::to_string(port), fps_str = std::to_string(fps);
    const char* args[] = {"/usr/bin/python3", "-B", "viewer/server.py", port_str.c_str(), fps_str.c_str(), nullptr};
    GError* error = nullptr;
    bool ok = g_spawn_async_with_fds(nullptr, const_cast<char**>(args), nullptr, G_SPAWN_DO_NOT_REAP_CHILD,
                                    nullptr, nullptr, &child_, sockets[1], -1, -1, &error);
    close(sockets[1]);
    if (!ok) {
        close(sockets[0]);
        std::string reason = error->message;
        g_error_free(error);
        throw std::runtime_error(reason);
    }
    fd_ = sockets[0];
}

PreviewServer::~PreviewServer() {
    close(fd_);
    kill(child_, SIGTERM);
    while (waitpid(child_, nullptr, 0) < 0 && errno == EINTR) {}
    g_spawn_close_pid(child_);
}

std::shared_ptr<PreviewFrame> PreviewServer::capture_if_requested(const NV12View& view) {
    // Camera/SLM startup or a dropped frame can outlast an HTTP request.
    // Coalesce waiting tickets and avoid sampling for clients whose deadline passed.
    uint64_t request = 0, next;
    while (recv(fd_, &next, sizeof(next), MSG_DONTWAIT | MSG_TRUNC) == sizeof(next)) request = next;
    if (!request || request <= uint64_t(now_ns())) return {};
    const int step = std::max({1, (view.w + 319) / 320, (view.h + 179) / 180});
    int w = (view.w / step) & ~1, h = (view.h / step) & ~1;
    if (w < 2 || h < 2) return {};
    auto frame = std::make_shared<PreviewFrame>();
    frame->request = request;
    frame->width = w;
    frame->height = h;
    frame->nv12.resize(size_t(w) * h * 3 / 2);
    // Sample the existing cached staging copy. Never retain the camera buffer or NPU slot.
    for (int y = 0; y < h; ++y) {
        auto row = view.y + (y * view.h / h) * view.y_stride;
        for (int x = 0; x < w; ++x) frame->nv12[y*w+x] = row[x * view.w / w];
    }
    auto uv = frame->nv12.data() + w*h;
    for (int y = 0; y < h/2; ++y) {
        auto row = view.uv + (y * view.h / h) * view.uv_stride;
        for (int x = 0; x < w; x += 2) {
            int sx = (x * view.w / w) & ~1;
            uv[y*w+x] = row[sx];
            uv[y*w+x+1] = row[sx+1];
        }
    }
    ++sampled;
    return frame;
}

void PreviewServer::log_alert(const Alert& alert) {
    // Carry recent alerts across polls, including bursts and dropped previews.
    constexpr size_t history_limit = 64;
    std::lock_guard<std::mutex> lock(alerts_mu_);
    alerts_.push_back({next_alert_id_++, alert.frame_id, alert.source, alert.message});
    if (alerts_.size() > history_limit) alerts_.pop_front();
}

void PreviewServer::set_slm_answer(uint64_t frame, const std::string& text) {
    std::atomic_store(&latest_answer_, std::make_shared<const SlmAnswer>(SlmAnswer{frame, text}));
}

void PreviewServer::publish(const PreviewFrame& p, const DepthMap& d, const LabelMap& seg, const SceneSnapshot& s, bool radar_on, bool tof_enabled, const AlignConfig& align) {
    json objects = json::array(), points = json::array();
    for (const auto& o : s.objects) {
        json item = {{"id", o.local_id}, {"tid", o.track_id}, {"label", o.label}, {"score", o.score}, {"box", o.box},
                     {"motion", to_string(o.approach)}, {"moving", o.lateral}};
        if (o.distance_m > 0) item["dist_m"] = o.distance_m;
        if (o.radar) {
            item["radar"] = {{"id", o.radar->track_id}};
            if (o.radar->depth_point) {
                const auto& p = *o.radar->depth_point;
                item["radar"]["depth_m"] = p.z_m;
                item["radar"]["uv"] = {p.u, p.v};
                if (p.grid_anchor) item["radar"]["grid_anchor"] = true;
            }
            if (o.radar->speed_mps) item["radar"]["speed_mps"] = *o.radar->speed_mps;
            if (o.radar->lateral_motion) item["radar"]["lateral_motion"] = *o.radar->lateral_motion;
        }
        objects.push_back(std::move(item));
    }
    for (const auto& point : p.radar_points) points.push_back({point.id, point.x, point.y});
    int dw = (d.w + 1) / 2, dh = (d.h + 1) / 2;
    std::vector<float> depth(size_t(dw) * dh);
    for (int y = 0; y < dh; ++y)
        for (int x = 0; x < dw; ++x) depth[y*dw+x] = d.v[2*y*d.w+2*x];
    const auto& fit = s.depth.grid_fit;
    json meta = {{"frame", s.frame_id}, {"capture_ns", std::to_string(s.capture_timestamp_ns)},
                 {"w", p.width}, {"h", p.height}, {"dw", dw}, {"dh", dh},
                 {"sw", seg.w}, {"sh", seg.h},
                 {"objects", std::move(objects)}, {"yolo_score_threshold", YoloxParams{}.score_thr},
                 {"radar_on", radar_on}, {"points", std::move(points)}};
    if (auto answer = std::atomic_load(&latest_answer_)) {
        meta["slm"] = {{"state", "ready"}, {"frame", answer->frame}, {"text", answer->text}};
    } else {
        meta["slm"] = {{"state", slm_enabled_ ? "waiting" : "off"}};
    }
    meta["alert_session"] = std::to_string(alert_session_ns_);
    auto& alerts = meta["alerts"] = json::array();
    {
        std::lock_guard<std::mutex> lock(alerts_mu_);
        for (const auto& alert : alerts_) {
            alerts.push_back({{"id", alert.id}, {"frame", alert.frame}, {"source", alert.source},
                              {"message", alert.message}});
        }
    }
    if (p.radar_skew_ms) {
        meta["radar_skew_ms"] = *p.radar_skew_ms;
        meta["radar_mount"] = p.radar_nominal_mount ? "nominal" : "measured";
    }
    auto& tof = meta["tof"];
    tof["state"] = s.tof.present ? "sample" : tof_enabled ? "no_sample" : "off";
    if (s.tof.present || fit.radar_count) {
        if (align.tof_roi) {
            const auto& roi = *align.tof_roi;
            std::array<int, 64> order{};
            for (int i = 0; i < 64; ++i) order[tof_roi_cell(i / 8, i % 8, align)] = i;
            tof["projection"] = {{"roi", {roi.center_x, roi.center_y, roi.width, roi.height}}, {"order", order}};
        } else {
            tof["projection"] = {{"cam_hfov", align.cam_hfov_deg}, {"cam_vfov", align.cam_vfov_deg},
                                 {"tof_fov", align.tof_fov_deg}, {"flip_x", align.tof_flip_x}, {"flip_y", align.tof_flip_y}};
        }
        tof["valid_zones"] = s.tof.valid_zones;
        tof["skew_ms"] = s.tof.skew_ns / 1e6;
        tof["center_min_mm"] = s.tof.center_min_m > 0 ? json(std::lround(s.tof.center_min_m * 1000)) : json(nullptr);
        auto& zones = tof["zones_mm"] = json::array();
        for (int i = 0; i < 64; ++i)
            zones.push_back(s.tof.valid[i] ? json(std::lround(s.tof.distance_m[i] * 1000)) : json(nullptr));
        tof["anchor_zones"] = s.depth.fit_zones;
        tof["radar_anchors"] = fit.radar_count;
        if (fit.scale > 0) {
            tof["midas_method"] = s.depth.fit_ok ? "affine" : "scale_only";
            auto estimates = json::array();
            for (int i = 0; i < 64; ++i) {
                std::optional<float> meters;
                if (!s.tof.valid[i]) {
                    float relative = tof_zone_midas_p50(i, align, d);
                    if (std::isfinite(relative) && relative > 0) {
                        const double inverse_m = fit.scale * relative + fit.shift;
                        if (inverse_m > 0) {
                            const double estimate = 1.0 / inverse_m;
                            if ((s.depth.fit_ok ? estimate > .3 : estimate >= align.min_valid_m) && estimate < 20)
                                meters = float(estimate);
                        }
                    }
                }
                estimates.push_back(meters ? json(std::lround(*meters * 1000)) : json(nullptr));
            }
            tof["midas_mm"] = std::move(estimates);
        }
    }
    auto header = meta.dump(-1, ' ', false, json::error_handler_t::replace);
    uint32_t n = uint32_t(header.size());
    // Rubik Pi is little endian. One complete seqpacket, or a dropped preview.
    iovec parts[] = {{const_cast<uint64_t*>(&p.request), sizeof(p.request)}, {&n, sizeof(n)},
                     {header.data(), header.size()}, {const_cast<uint8_t*>(p.nv12.data()), p.nv12.size()},
                     {depth.data(), depth.size() * sizeof(float)},
                     {const_cast<uint8_t*>(seg.label.data()), seg.label.size()}};
    msghdr msg{};
    msg.msg_iov = parts;
    msg.msg_iovlen = sizeof(parts)/sizeof(parts[0]);
    auto count = sendmsg(fd_, &msg, MSG_DONTWAIT | MSG_NOSIGNAL);
    if (count > 0) { ++sent; bytes += uint64_t(count) - sizeof(p.request); }
}

}  // namespace rpm
