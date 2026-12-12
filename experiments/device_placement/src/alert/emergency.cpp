#include "alert/emergency.hpp"

#include <cctype>
#include <cstdio>

namespace rpm {

bool Emergency::cooled(const std::string& key, int64_t now) {
    auto it = last_.find(key);
    if (it != last_.end() && now - it->second < cfg_.cooldown_ns) return false;
    last_[key] = now;
    return true;
}

std::optional<Alert> Emergency::check(const TemporalWindow& w, int64_t now) {
    if (!w.current) return std::nullopt;
    const auto& s = *w.current;
    char msg[160];
    // 1) 가까운 객체가 새로 나타났거나 기준 프레임보다 sudden_drop_m 이상 가까워짐 (가장 가까운 것 하나)
    const AlignedObject* hit = nullptr;
    for (const auto& o : s.objects) {
        if (!(o.distance_m > 0 && o.distance_m <= cfg_.near_m)) continue;
        const bool sudden = o.approach == Approach::New ||
                            (o.prev_distance_m > 0 && o.prev_distance_m - o.distance_m >= cfg_.sudden_drop_m);
        if (sudden && (!hit || o.distance_m < hit->distance_m)) hit = &o;
    }
    if (hit && cooled("obj" + std::to_string(hit->track_id), now)) {
        if (hit->direction == "ahead") last_["tof"] = now;  // 같은 장애물을 ToF 로 한 번 더 알리지 않음
        std::string label = hit->label;
        label[0] = char(std::toupper(label[0]));
        snprintf(msg, sizeof msg, "Stop! %s %s, %.1f meters.", label.c_str(),
                 hit->direction == "ahead" ? "ahead" : hit->direction == "left" ? "on your left" : "on your right", hit->distance_m);
        return Alert{"cpu", msg, s.frame_id, s.capture_timestamp_ns, now};
    }
    // 2) 중앙 ToF: 검출되지 않은 장애물(벽·기둥 등)이 갑자기 가까워짐
    const float d = s.tof.present ? s.tof.center_min_m : -1.f;
    const float prev = w.previous && w.previous->tof.present ? w.previous->tof.center_min_m : -1.f;
    if (d > 0 && d <= cfg_.tof_near_m && (prev <= 0 || prev - d >= cfg_.sudden_drop_m) && cooled("tof", now)) {
        snprintf(msg, sizeof msg, "Stop! Obstacle directly ahead, %.1f meters.", d);
        return Alert{"cpu", msg, s.frame_id, s.capture_timestamp_ns, now};
    }
    return std::nullopt;
}

}  // namespace rpm
