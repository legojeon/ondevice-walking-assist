#include "temporal/temporal.hpp"

#include <algorithm>
#include <cmath>

namespace rpm {

const char* to_string(Approach a) {
    switch (a) {
        case Approach::New: return "new";
        case Approach::Approaching: return "approaching";
        case Approach::Receding: return "receding";
        case Approach::Steady: return "steady";
        default: return "unknown";
    }
}

void SnapshotRing::push(SnapshotPtr s) {
    std::lock_guard<std::mutex> lk(mu_);
    q_.push_back(std::move(s));
    while (q_.size() > cap_) q_.pop_front();
}

SnapshotPtr SnapshotRing::baseline(int64_t t, const TemporalConfig& cfg) const {
    std::lock_guard<std::mutex> lk(mu_);
    SnapshotPtr best;
    for (const auto& s : q_) {
        const int64_t age = t - s->capture_timestamp_ns;
        if (age <= 0 || age > cfg.max_window_dt_ns) continue;
        if (!best || age >= cfg.baseline_ns) best = s;  // 오래된 → 최신 순회
    }
    return best;
}

namespace {
float iou(const std::array<float, 4>& a, const std::array<float, 4>& b) {
    float ix = std::max(0.f, std::min(a[2], b[2]) - std::max(a[0], b[0]));
    float iy = std::max(0.f, std::min(a[3], b[3]) - std::max(a[1], b[1]));
    float in = ix * iy, u = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - in;
    return u > 0 ? in / u : 0.f;
}
}  // namespace

void Tracker::assign(SceneSnapshot& s) {
    const int64_t t = s.capture_timestamp_ns;
    tracks_.erase(std::remove_if(tracks_.begin(), tracks_.end(), [&](const Track& k) { return t - k.last_ns > cfg_.track_max_gap_ns; }),
                  tracks_.end());
    struct Cand { size_t k, o; float s; };
    std::vector<Cand> cands;
    for (size_t k = 0; k < tracks_.size(); ++k)
        for (size_t o = 0; o < s.objects.size(); ++o)
            if (tracks_[k].cls == s.objects[o].cls) {
                float u = iou(tracks_[k].box, s.objects[o].box);
                if (u >= cfg_.min_iou) cands.push_back({k, o, u});
            }
    std::sort(cands.begin(), cands.end(), [](const Cand& a, const Cand& b) { return a.s > b.s; });
    std::vector<char> used_k(tracks_.size()), used_o(s.objects.size());
    for (const auto& c : cands) {
        if (used_k[c.k] || used_o[c.o]) continue;
        used_k[c.k] = used_o[c.o] = 1;
        auto& k = tracks_[c.k];
        auto& o = s.objects[c.o];
        k.box = o.box;
        k.last_ns = t;
        o.track_id = k.id;
        o.first_seen_ns = k.first_ns;
    }
    for (size_t i = 0; i < s.objects.size(); ++i) {
        if (used_o[i]) continue;
        auto& o = s.objects[i];
        tracks_.push_back({next_id_, o.cls, o.box, t, t});
        o.track_id = next_id_++;
        o.first_seen_ns = t;
    }
}

void annotate_motion(SceneSnapshot& cur, const SceneSnapshot* base, const TemporalConfig& cfg) {
    const int64_t dt = base ? cur.capture_timestamp_ns - base->capture_timestamp_ns : 0;
    const bool dt_ok = base && dt > 0 && dt <= cfg.max_window_dt_ns;
    for (auto& o : cur.objects) {
        // 기준 프레임 이후에 처음 보인 track → 새로 나타남
        if (!dt_ok || o.first_seen_ns > base->capture_timestamp_ns) { o.approach = Approach::New; continue; }
        const AlignedObject* p = nullptr;
        for (const auto& b : base->objects)
            if (b.track_id == o.track_id) { p = &b; break; }
        if (!p) continue;  // 기준 프레임에서만 놓침 → unknown
        o.prev_distance_m = p->distance_m;
        // 거리 출처가 같을 때만 거리 차이로 판단 (ToF↔MiDaS 전환 시 점프 방지), 아니면 박스 높이 변화
        if (o.distance_m > 0 && p->distance_m > 0 && o.dist_source == p->dist_source) {
            const float dd = o.distance_m - p->distance_m;
            o.approach = dd < -cfg.min_dist_change_m ? Approach::Approaching
                       : dd > cfg.min_dist_change_m  ? Approach::Receding : Approach::Steady;
        } else {
            const float h0 = p->box[3] - p->box[1], h1 = o.box[3] - o.box[1];
            const float r = h0 > 0 ? h1 / h0 - 1.f : 0.f;
            o.approach = r > cfg.min_scale_change ? Approach::Approaching
                       : r < -cfg.min_scale_change ? Approach::Receding : Approach::Steady;
        }
        const float dx = 0.5f * (o.box[0] + o.box[2]) - 0.5f * (p->box[0] + p->box[2]);
        if (std::fabs(dx) > cfg.min_lateral_shift) o.lateral = dx > 0 ? "right" : "left";
    }
}

}  // namespace rpm
