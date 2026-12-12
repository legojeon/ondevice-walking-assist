// Timestamped ToF sample ring (fixed capacity, thread-safe). Hardware independent.
#pragma once

#include <array>
#include <chrono>
#include <condition_variable>
#include <cstdint>
#include <cstdlib>
#include <mutex>
#include <optional>
#include <vector>

namespace rpm::sensor {

struct ToFResult {
    uint64_t sample_id = 0;
    int64_t measurement_timestamp_ns = 0;  // estimated (see docs/TOF_SENSOR.md)
    int64_t receive_timestamp_ns = 0;      // CLOCK_MONOTONIC when I2C read completed
    float distance_mm[64] = {};
    bool valid[64] = {};
    uint16_t range_sigma_mm[64] = {};
    uint8_t target_status[64] = {};
    uint8_t nb_target_detected[64] = {};
    int64_t read_latency_ns = 0;
    int8_t silicon_temp_degc = 0;
};

class ToFRing {
public:
    explicit ToFRing(size_t capacity = 64) : buf_(capacity) {}

    void push(const ToFResult &r) {
        {
            std::lock_guard<std::mutex> lk(m_);
            buf_[head_ % buf_.size()] = r;
            ++head_;
        }
        cv_.notify_all();
    }

    std::optional<ToFResult> latest() const {
        std::lock_guard<std::mutex> lk(m_);
        if (head_ == 0) return std::nullopt;
        return buf_[(head_ - 1) % buf_.size()];
    }

    // Sample whose measurement timestamp is closest to t_ns, if |dt| <= max_skew_ns.
    std::optional<ToFResult> nearest(int64_t t_ns, int64_t max_skew_ns) const {
        std::lock_guard<std::mutex> lk(m_);
        return nearest_locked(t_ns, max_skew_ns);
    }

    // As nearest(), but if no sample measured at/after t_ns exists yet, wait up to max_wait
    // for one (a future sample may be closer). Never waits beyond max_wait.
    std::optional<ToFResult> nearest_wait(int64_t t_ns, int64_t max_skew_ns, std::chrono::nanoseconds max_wait) const {
        std::unique_lock<std::mutex> lk(m_);
        cv_.wait_for(lk, max_wait, [&] {
            return head_ > 0 && buf_[(head_ - 1) % buf_.size()].measurement_timestamp_ns >= t_ns;
        });
        return nearest_locked(t_ns, max_skew_ns);
    }

    uint64_t size() const {
        std::lock_guard<std::mutex> lk(m_);
        return head_ < buf_.size() ? head_ : buf_.size();
    }
    uint64_t total_pushed() const {
        std::lock_guard<std::mutex> lk(m_);
        return head_;
    }
    size_t capacity() const { return buf_.size(); }

private:
    std::optional<ToFResult> nearest_locked(int64_t t_ns, int64_t max_skew_ns) const {
        const uint64_t n = head_ < buf_.size() ? head_ : buf_.size();
        const ToFResult *best = nullptr;
        int64_t best_d = 0;
        for (uint64_t i = 0; i < n; ++i) {
            const ToFResult &r = buf_[(head_ - 1 - i) % buf_.size()];
            const int64_t d = std::llabs(r.measurement_timestamp_ns - t_ns);
            if (!best || d < best_d) { best = &r; best_d = d; }
        }
        if (!best || best_d > max_skew_ns) return std::nullopt;
        return *best;
    }

    mutable std::mutex m_;
    mutable std::condition_variable cv_;
    std::vector<ToFResult> buf_;
    uint64_t head_ = 0;
};

}  // namespace rpm::sensor
