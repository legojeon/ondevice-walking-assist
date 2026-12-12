#include "radar/radar.hpp"
#include "viewer/preview.hpp"

#include <glib.h>
#include <sys/socket.h>
#include <sys/wait.h>
#include <unistd.h>
#include <cerrno>
#include <cmath>
#include <csignal>
#include <cstdio>
#include <stdexcept>

#include <nlohmann/json.hpp>

namespace rpm {

RadarReceiver::RadarReceiver(const std::string& demo_dir, const std::string& config) {
    int sockets[2];
    if (socketpair(AF_UNIX, SOCK_SEQPACKET | SOCK_CLOEXEC, 0, sockets) < 0)
        throw std::runtime_error("radar socketpair failed");
    const char* args[] = {"/usr/bin/python3", "-B", "scripts/radar_observations.py",
                          demo_dir.c_str(), config.c_str(), nullptr};
    GError* error = nullptr;
    bool started = g_spawn_async_with_fds(nullptr, const_cast<char**>(args), nullptr,
        G_SPAWN_DO_NOT_REAP_CHILD, nullptr, nullptr, &child_, -1, sockets[1], -1, &error);
    close(sockets[1]);
    if (!started) {
        close(sockets[0]);
        std::string reason = error->message;
        g_error_free(error);
        throw std::runtime_error(reason);
    }
    fd_ = sockets[0];
}

RadarReceiver::~RadarReceiver() {
    if (fd_ >= 0) close(fd_);
    if (child_ > 0) {
        kill(child_, SIGTERM);
        while (waitpid(child_, nullptr, 0) < 0 && errno == EINTR) {}
        g_spawn_close_pid(child_);
    }
}

void RadarReceiver::drain() {
    // Read only complete, already queued packets. Never wait for the HTTP poller.
    char packet[65536];
    for (int count = 0; fd_ >= 0 && count < 128; ++count) {
        ssize_t n = recv(fd_, packet, sizeof(packet), MSG_DONTWAIT | MSG_TRUNC);
        if (n < 0 && (errno == EAGAIN || errno == EWOULDBLOCK || errno == EINTR)) return;
        if (n <= 0) {
            history_.clear();
            close(fd_);
            fd_ = -1;
            pid_t reaped;
            do { reaped = waitpid(child_, nullptr, WNOHANG); } while (reaped < 0 && errno == EINTR);
            if (reaped == child_) child_ = -1;
            return;
        }
        if (size_t(n) > sizeof(packet)) { history_.clear(); continue; }
        try {
            auto msg = nlohmann::json::parse(packet, packet + n);
            if (msg.is_null()) { history_.clear(); continue; }
            Observation sample{msg.at("observed_ns"), msg.at("max_skew_ns"), msg.at("width"), msg.at("height"), msg.at("nominal_mount"), {}};
            for (auto& row : msg.at("tracks")) {
                Point p{row.at("u"), row.at("v"), {row.at("id")}};
                if (sample.width && sample.height && row.contains("camera_depth_m")) {
                    const double z = row.at("camera_depth_m");
                    if (std::isfinite(z) && z > 0)
                        p.motion.depth_point = RadarDepthPoint{float(p.u / sample.width), float(p.v / sample.height), z};
                }
                p.motion.nominal_mount = sample.nominal_mount;
                if (row.contains("speed_mps")) {
                    p.motion.speed_mps = row.at("speed_mps").get<double>();
                    double vx = row.at("camera_vx_mps");
                    // Camera optical +X is right. Suppress small lateral components.
                    if (std::abs(vx) >= 0.15) p.motion.lateral_motion = vx > 0 ? "right" : "left";
                }
                sample.points.push_back(std::move(p));
            }
            history_.push_back(std::move(sample));
            if (history_.size() > 128) history_.pop_front();
        } catch (const nlohmann::json::exception&) {
            history_.clear();
        }
    }
}

void RadarReceiver::enrich(const FrameMetadata& meta, const std::vector<Detection>& boxes,
                           std::vector<AlignedObject>& objects, PreviewFrame* preview) {
    drain();
    if (!meta.has_capture_pts || meta.capture_timestamp_ns <= 0 || boxes.size() != objects.size()) return;
    auto lag = meta.receive_timestamp_ns - meta.capture_timestamp_ns;
    if (lag < -10000000 || lag > 2000000000) return;
    const Observation* nearest = nullptr;
    int64_t min_delta = INT64_MAX;
    for (const auto& sample : history_) {
        if (meta.width != sample.width || meta.height != sample.height) continue;
        auto delta = std::abs(sample.time_ns - meta.capture_timestamp_ns);
        if (delta <= sample.max_skew_ns && delta < min_delta) {
            nearest = &sample;
            min_delta = delta;
        }
    }
    if (!nearest) return;
    if (preview) {
        preview->radar_nominal_mount = nearest->nominal_mount;
        preview->radar_skew_ms = (nearest->time_ns - meta.capture_timestamp_ns) / 1e6;
        for (const auto& p : nearest->points)
            preview->radar_points.push_back({p.motion.track_id, p.u / meta.width, p.v / meta.height});
    }
    // Both endpoints must have degree one, including candidates in overlapping boxes.
    std::vector<int> candidates(boxes.size());
    std::vector<const Point*> unique(boxes.size());
    for (const Point& p : nearest->points) {
        size_t hits = 0, index = 0;
        for (size_t i = 0; i < boxes.size(); ++i) {
            const auto& b = boxes[i];
            if (b.cls == 0 && b.x0 < b.x1 && b.y0 < b.y1 &&
                b.x0 <= p.u && p.u <= b.x1 && b.y0 <= p.v && p.v <= b.y1) {
                ++candidates[i];
                ++hits;
                index = i;
            }
        }
        if (hits == 1) unique[index] = &p;
    }
    for (size_t i = 0; i < boxes.size(); ++i) {
        if (candidates[i] == 1 && unique[i]) {
            objects[i].radar = unique[i]->motion;
            objects[i].radar->skew_ms = (nearest->time_ns - meta.capture_timestamp_ns) / 1e6;
        }
    }
}

}  // namespace rpm
