#pragma once
// Snapshot Ring, 객체 추적(track id), 프레임 차이 움직임, Two-Frame Window, Latest-Only Queue
#include <condition_variable>
#include <deque>
#include <mutex>
#include <optional>
#include <vector>

#include "scene/scene.hpp"

namespace rpm {

struct TemporalConfig {
    int64_t baseline_ns = 700000000;         // 움직임 비교 기준 프레임 (≈0.7 s 전, 바로 앞 프레임은 이동량이 노이즈 수준)
    int64_t max_window_dt_ns = 1500000000;   // 이보다 오래된 기준 프레임과는 비교하지 않음
    float min_iou = 0.2f;                    // 추적: 같은 클래스 IoU 문턱
    int64_t track_max_gap_ns = 1000000000;   // 이 시간 안에 다시 보이면 같은 번호 유지
    float min_dist_change_m = 0.2f;          // 접근/멀어짐 (같은 거리 출처일 때)
    float min_scale_change = 0.15f;          // 거리 없을 때: 박스 높이 비율 변화
    float min_lateral_shift = 0.08f;         // 가로 이동 (정규화 중심 x)
};

// ---- Snapshot Ring: 최근 Snapshot 의 shared reference (복사 없음)
class SnapshotRing {
public:
    explicit SnapshotRing(size_t capacity = 48) : cap_(capacity) {}
    void push(SnapshotPtr s);
    // t_ns 기준 baseline 이상 지난 것 중 최신. 없으면 max_dt 안의 가장 오래된 것 (시작 직후)
    SnapshotPtr baseline(int64_t t_ns, const TemporalConfig& cfg) const;
private:
    size_t cap_;
    mutable std::mutex mu_;
    std::deque<SnapshotPtr> q_;
};

// ---- 프레임 간 객체 번호: 같은 클래스 IoU greedy 1:1 매칭
class Tracker {
public:
    explicit Tracker(TemporalConfig cfg = {}) : cfg_(cfg) {}
    void assign(SceneSnapshot& s);
private:
    struct Track { int id, cls; std::array<float, 4> box; int64_t first_ns, last_ns; };
    TemporalConfig cfg_;
    std::vector<Track> tracks_;
    int next_id_ = 1;
};

// 기준 프레임과 track id 로 짝지어 approach / lateral / prev_distance 를 채움
void annotate_motion(SceneSnapshot& cur, const SceneSnapshot* base, const TemporalConfig& cfg);

struct TemporalWindow {
    uint64_t window_id = 0;
    SnapshotPtr previous;   // 기준 프레임 (없을 수 있음)
    SnapshotPtr current;
};

// ---- Latest-Only Queue: pending 1칸, 교체 시 이전 pending 은 버림
template <class T>
class LatestOnlyQueue {
public:
    bool publish(T item) {
        bool replaced;
        {
            std::lock_guard<std::mutex> lk(mu_);
            replaced = pending_.has_value();
            replaced_ += replaced;
            pending_ = std::move(item);
            ++published_;
        }
        cv_.notify_one();
        return replaced;
    }
    std::optional<T> wait_and_take_latest() {
        std::unique_lock<std::mutex> lk(mu_);
        cv_.wait(lk, [&] { return pending_.has_value() || shutdown_; });
        if (!pending_) return std::nullopt;
        std::optional<T> out = std::move(pending_);
        pending_.reset();
        return out;
    }
    void shutdown() {
        { std::lock_guard<std::mutex> lk(mu_); shutdown_ = true; }
        cv_.notify_all();
    }
    uint64_t published() const { std::lock_guard<std::mutex> lk(mu_); return published_; }
    uint64_t replaced() const { std::lock_guard<std::mutex> lk(mu_); return replaced_; }
private:
    mutable std::mutex mu_;
    std::condition_variable cv_;
    std::optional<T> pending_;
    bool shutdown_ = false;
    uint64_t published_ = 0, replaced_ = 0;
};

}  // namespace rpm
