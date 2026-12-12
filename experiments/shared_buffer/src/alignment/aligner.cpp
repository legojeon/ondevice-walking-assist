#include "alignment/aligner.hpp"

#include <algorithm>
#include <cmath>

#include "common/clock.hpp"
#include "radar/radar.hpp"

namespace rpm {

namespace {
constexpr float kDeg = 3.14159265f / 180.f;
}

int tof_roi_cell(int r, int c, const AlignConfig& cfg) {
    for (int deg = 0; deg < cfg.tof_roi->rotate_ccw_deg; deg += 90) {
        int old_row = r;
        r = 7 - c;
        c = old_row;
    }
    if (cfg.tof_flip_y) r = 7 - r;
    if (cfg.tof_flip_x) c = 7 - c;
    return r * 8 + c;
}

bool tof_zone_to_image(int r, int c, const AlignConfig& cfg, float& x, float& y, float& hw, float& hh) {
    if (cfg.tof_roi) {
        const auto& roi = *cfg.tof_roi;
        int cell = tof_roi_cell(r, c, cfg);
        hw = roi.width / 16.f;
        hh = roi.height / 16.f;
        x = roi.center_x + ((cell % 8 + .5f) / 8.f - .5f) * roi.width;
        y = roi.center_y + ((cell / 8 + .5f) / 8.f - .5f) * roi.height;
        return x >= 0 && x < 1 && y >= 0 && y < 1;
    }
    // 8x8 zone 은 tof_fov 를 균등 분할. 각도 → 핀홀 투영 → 정규화 좌표
    const float zone = cfg.tof_fov_deg / 8.f;
    int cc = cfg.tof_flip_x ? 7 - c : c, rr = cfg.tof_flip_y ? 7 - r : r;
    float ax = (-cfg.tof_fov_deg / 2 + (cc + 0.5f) * zone) * kDeg;
    float ay = (-cfg.tof_fov_deg / 2 + (rr + 0.5f) * zone) * kDeg;
    float tx = std::tan(cfg.cam_hfov_deg / 2 * kDeg), ty = std::tan(cfg.cam_vfov_deg / 2 * kDeg);
    x = 0.5f + std::tan(ax) / (2 * tx);
    y = 0.5f + std::tan(ay) / (2 * ty);
    hw = std::tan(zone / 2 * kDeg) / (2 * tx);
    hh = std::tan(zone / 2 * kDeg) / (2 * ty);
    return x > 0 && x < 1 && y > 0 && y < 1;
}

float tof_zone_midas_p50(int zone, const AlignConfig& cfg, const DepthMap& depth) {
    float x, y, hw, hh;
    if (!tof_zone_to_image(zone / 8, zone % 8, cfg, x, y, hw, hh)) return -1;
    return depth_rect_p50(depth, x - hw, y - hh, x + hw, y + hh);
}

// MiDaS 상대 역깊이 x ↔ ToF 역거리 1/d 선형 피팅 (조건을 못 맞추면 fit_ok=false)
static void fit_midas_to_tof(SceneSnapshot& s, const DepthMap& depth, const AlignConfig& cfg, bool want_preview) {
    auto& d = s.depth;
    std::vector<std::pair<float, float>> pts;
    for (int i = 0; i < 64; ++i) {
        if (!s.tof.valid[i]) continue;
        float rel = tof_zone_midas_p50(i, cfg, depth);
        if (std::isfinite(rel) && rel > 0) pts.push_back({rel, 1.f / s.tof.distance_m[i]});
    }
    d.fit_zones = int(pts.size());
    if (int(pts.size()) >= cfg.min_fit_zones) {
        double sx = 0, sy = 0, sxx = 0, sxy = 0, syy = 0, n = double(pts.size()), xmin = 1e30, xmax = -1e30;
        for (auto& p : pts) {
            sx += p.first; sy += p.second; sxx += p.first * p.first; sxy += p.first * p.second; syy += p.second * p.second;
            xmin = std::min(xmin, double(p.first)); xmax = std::max(xmax, double(p.first));
        }
        double den = n * sxx - sx * sx, vy = n * syy - sy * sy;
        if (std::fabs(den) > 1e-9) {
            double a = (n * sxy - sx * sy) / den, b = (sy - a * sx) / n, se = 0;
            for (auto& p : pts) { double e = a * p.first + b - p.second; se += e * e; }
            double rmse = std::sqrt(se / n), corr = vy > 1e-12 ? (n * sxy - sx * sy) / std::sqrt(den * vy) : 0;
            d.scale = float(a); d.shift = float(b); d.fit_rmse = float(rmse); d.fit_corr = float(corr);
            d.fit_ok = a > 0 && rmse / (sy / n) < cfg.max_fit_rel_rmse && corr >= cfg.min_fit_corr &&
                       (xmax - xmin) / std::max(sx / n, 1e-6) >= cfg.min_fit_x_spread;
        }
    }
    if (want_preview && !d.fit_ok && !pts.empty()) {  // 1/m = scale * rel (shift 0)
        std::vector<double> ratios;
        for (auto [rel, inv] : pts) ratios.push_back(double(inv) / rel);
        std::sort(ratios.begin(), ratios.end());
        d.preview_scale = (ratios[(ratios.size() - 1) / 2] + ratios[ratios.size() / 2]) * .5;
    }
}

// ToF 피팅을 기준으로, 레이더와 1:1 매칭된 사람마다 한 표씩 스케일을 보정한다.
static GridDepthFit grid_fit(SceneSnapshot& scene, const DepthMap& depth, const AlignConfig& align) {
    const auto& base = scene.depth;
    GridDepthFit fit;
    if (base.fit_ok) { fit.scale = base.scale; fit.shift = base.shift; }
    else if (base.preview_scale) fit.scale = *base.preview_scale;
    if (!base.valid || depth.w < 1 || depth.h < 1) return fit;
    const bool have_tof = fit.scale > 0;
    std::vector<double> votes;
    for (auto& obj : scene.objects) {
        if (!obj.radar || !obj.radar->depth_point) continue;
        auto& point = *obj.radar->depth_point;
        const auto& box = obj.box;
        const float dx = 1.5f / depth.w, dy = 1.5f / depth.h;
        const float rel = depth_rect_p50(depth, std::max(box[0], point.u - dx), std::max(box[1], point.v - dy),
                                         std::min(box[2], point.u + dx), std::min(box[3], point.v + dy));
        if (!std::isfinite(rel) || rel <= 0 || point.z_m < align.min_valid_m || point.z_m >= 20) continue;
        const double inv = 1.0 / point.z_m;
        if (have_tof) {
            const double predicted = fit.scale * rel + fit.shift;
            if (!(predicted > 0) || std::abs(predicted - inv) > align.max_fit_rel_rmse * inv) continue;
            votes.push_back(inv / predicted);
        } else {
            votes.push_back(inv / rel);
        }
        point.grid_anchor = true;
    }
    fit.radar_count = int(votes.size());
    if (!fit.radar_count) return fit;
    if (have_tof) {
        double total = base.fit_zones;
        for (double v : votes) total += v;
        const double factor = total / (base.fit_zones + fit.radar_count);
        fit.scale *= factor;
        fit.shift *= factor;
    } else {
        std::sort(votes.begin(), votes.end());
        fit.scale = (votes[(fit.radar_count - 1) / 2] + votes[fit.radar_count / 2]) / 2;
    }
    return fit;
}

std::shared_ptr<SceneSnapshot> align_and_fuse(const FrameOutputs& fo, const std::optional<sensor::ToFResult>& tof,
                                              const AlignConfig& cfg, RadarReceiver* radar) {
    auto s = std::make_shared<SceneSnapshot>();
    s->frame_id = fo.meta.frame_id;
    s->capture_timestamp_ns = fo.meta.capture_timestamp_ns;
    s->times = fo.times;
    s->degraded = !(fo.ok[kYolox] && fo.ok[kMidas]);  // FFNet 은 선택 (장면 판단에 쓰지 않음)
    const float W = float(fo.meta.width), H = float(fo.meta.height);

    // ---- ToF (시각 정렬은 호출 측 nearest() 에서 끝남)
    if (tof) {
        auto& t = s->tof;
        t.present = true;
        t.sample_id = tof->sample_id;
        t.measurement_timestamp_ns = tof->measurement_timestamp_ns;
        t.skew_ns = tof->measurement_timestamp_ns - fo.meta.capture_timestamp_ns;
        float cmin = 1e9f;
        for (int i = 0; i < 64; ++i) {
            float d = tof->distance_mm[i] / 1000.f;
            bool v = tof->valid[i] && d >= cfg.min_valid_m && d <= cfg.max_valid_m;
            t.valid[i] = v;
            t.distance_m[i] = v ? d : -1.f;
            t.valid_zones += v;
            int r = i / 8, c = i % 8;
            if (v && r >= 2 && r <= 5 && c >= 2 && c <= 5) cmin = std::min(cmin, d);
        }
        t.center_min_m = cmin < 1e8f ? cmin : -1.f;
    }
    if (fo.ok[kMidas]) {
        s->depth.valid = true;
        if (s->tof.present) fit_midas_to_tof(*s, fo.depth, cfg, fo.preview || radar);
    }

    // ---- 객체: YOLOX 검출 + 박스에 걸친 ToF 블록 평균 거리
    int id = 0;
    for (auto& det : fo.dets) {
        AlignedObject o;
        o.local_id = id++;
        o.cls = det.cls;
        o.label = det.cls >= 0 && det.cls < 80 ? kCoco80[det.cls] : "object";
        o.score = det.score;
        o.box = {det.x0 / W, det.y0 / H, det.x1 / W, det.y1 / H};
        float cxn = 0.5f * (o.box[0] + o.box[2]);
        o.direction = cxn < 1.f / 3 ? "left" : cxn > 2.f / 3 ? "right" : "ahead";
        if (fo.ok[kMidas]) o.rel_inv_depth = depth_box_p90(fo.depth, o.box);
        if (s->tof.present) {
            float sum = 0;
            for (int i = 0; i < 64; ++i) {
                float x, y, hw, hh;
                if (!s->tof.valid[i] || !tof_zone_to_image(i / 8, i % 8, cfg, x, y, hw, hh)) continue;
                if (x >= o.box[0] && x <= o.box[2] && y >= o.box[1] && y <= o.box[3]) { sum += s->tof.distance_m[i]; ++o.tof_zones; }
            }
            if (o.tof_zones) { o.distance_m = sum / float(o.tof_zones); o.dist_source = "tof"; }
        }
        s->objects.push_back(std::move(o));
    }
    if (radar) radar->enrich(fo.meta, fo.dets, s->objects, fo.preview.get());
    if (s->depth.valid) s->depth.grid_fit = grid_fit(*s, fo.depth, cfg);

    // ---- ToF 가 없는 객체: 레이더 깊이 → 검증된 MiDaS 스케일 환산
    const auto& gf = s->depth.grid_fit;
    const bool midas_ok = gf.scale > 0 && (s->depth.fit_ok || gf.radar_count > 0);
    for (auto& o : s->objects) {
        if (o.distance_m > 0) continue;
        if (o.radar && o.radar->depth_point && o.radar->depth_point->z_m > 0) {
            o.distance_m = float(o.radar->depth_point->z_m);
            o.dist_source = "radar";
        } else if (midas_ok && o.rel_inv_depth > 0) {
            const double inv = gf.scale * o.rel_inv_depth + gf.shift;
            if (inv > 1.0 / 20.0 && inv < 1.0 / 0.3) { o.distance_m = float(1.0 / inv); o.dist_source = "midas"; }
        }
    }
    s->alignment_complete_ns = now_ns();
    s->times.alignment_end = s->alignment_complete_ns;
    return s;
}

}  // namespace rpm
