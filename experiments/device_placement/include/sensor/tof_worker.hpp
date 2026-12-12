// Background ToF sampling thread: VL53L5CX -> ToFRing. Never waits on the NPU pipeline.
#pragma once

#include <atomic>
#include <cstdint>
#include <memory>
#include <mutex>
#include <optional>
#include <string>
#include <thread>
#include <vector>

#include "sensor/tof_ring.hpp"
#include "sensor/vl53l5cx.hpp"

namespace rpm::sensor {

struct ToFStats {
    uint64_t samples = 0;
    uint64_t timeouts = 0;
    uint64_t read_errors = 0;
    double sample_rate_hz = 0;       // over the measured window
    double read_latency_p50_ms = 0;  // I2C read of one frame
    double read_latency_p95_ms = 0;
    double interval_p50_ms = 0;      // between consecutive data-ready events
    double interval_p95_ms = 0;
    double valid_fraction = 0;       // mean fraction of valid zones
};

class ToFWorker {
public:
    explicit ToFWorker(ToFConfig cfg, size_t ring_capacity = 64);
    ~ToFWorker();
    ToFWorker(const ToFWorker &) = delete;
    ToFWorker &operator=(const ToFWorker &) = delete;

    // Opens/initialises the sensor and starts the sampling thread. Throws on failure.
    void start();
    void stop();
    bool running() const { return running_; }

    std::optional<ToFResult> latest() const { return ring_.latest(); }
    std::optional<ToFResult> nearest(int64_t t_ns, int64_t max_skew_ns) const { return ring_.nearest(t_ns, max_skew_ns); }
    std::optional<ToFResult> nearest_wait(int64_t t_ns, int64_t max_skew_ns, std::chrono::nanoseconds max_wait) const {
        return ring_.nearest_wait(t_ns, max_skew_ns, max_wait);
    }
    const ToFRing &ring() const { return ring_; }

    ToFStats stats() const;
    const ToFConfig &config() const { return cfg_; }
    std::string last_error() const;
    int64_t init_time_ms() const { return init_ms_; }

private:
    void loop();

    ToFConfig cfg_;
    ToFRing ring_;
    std::unique_ptr<Vl53l5cx> dev_;
    std::thread th_;
    std::atomic<bool> running_{false};
    std::atomic<bool> stop_{false};
    int64_t init_ms_ = 0;

    mutable std::mutex stats_m_;
    uint64_t samples_ = 0, timeouts_ = 0, read_errors_ = 0;
    std::vector<double> read_ms_, interval_ms_, valid_frac_;
    int64_t first_ns_ = 0, last_ns_ = 0;
    std::string last_error_;
};

}  // namespace rpm::sensor
