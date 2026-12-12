#include "sensor/vl53l5cx.hpp"

#include <stdexcept>
#include <thread>
#include <time.h>

extern "C" {
#include "platform.h"
#include "vl53l5cx_api.h"
}

namespace rpm::sensor {

int64_t monotonic_ns() {
    timespec ts{};
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return int64_t(ts.tv_sec) * 1000000000LL + ts.tv_nsec;
}

struct Vl53l5cx::Impl {
    VL53L5CX_Configuration dev{};
    VL53L5CX_ResultsData res{};
};

namespace {
[[noreturn]] void fail(const char *what, int st) {
    throw std::runtime_error(std::string("VL53L5CX ") + what + " failed (status " + std::to_string(st) + ")");
}
}  // namespace

Vl53l5cx::Vl53l5cx(ToFConfig cfg) : impl_(std::make_unique<Impl>()), cfg_(std::move(cfg)) {
    impl_->dev.platform.fd = -1;
    int r = vl53l5cx_platform_open(&impl_->dev.platform, cfg_.device.c_str(), cfg_.address, cfg_.max_chunk);
    if (r) throw std::runtime_error("open " + cfg_.device + " failed: errno " + std::to_string(-r));
}

Vl53l5cx::~Vl53l5cx() {
    if (ranging_) {
        try { stop(); } catch (...) {}
    }
    vl53l5cx_platform_close(&impl_->dev.platform);
}

bool Vl53l5cx::is_alive() {
    uint8_t alive = 0;
    uint8_t st = vl53l5cx_is_alive(&impl_->dev, &alive);
    return st == VL53L5CX_STATUS_OK && alive;
}

void Vl53l5cx::init() {
    const int64_t t0 = monotonic_ns();
    if (!is_alive()) throw std::runtime_error("VL53L5CX not detected at address");
    // Single attempt. Repeated firmware uploads after a failed one left the chip unresponsive
    // on the bus during bring-up (see docs/TOF_SENSOR.md), so we fail fast instead of retrying.
    uint8_t st = vl53l5cx_init(&impl_->dev);
    if (st != VL53L5CX_STATUS_OK) fail("init", st);
    if ((st = vl53l5cx_set_resolution(&impl_->dev, VL53L5CX_RESOLUTION_8X8))) fail("set_resolution", st);
    if ((st = vl53l5cx_set_ranging_frequency_hz(&impl_->dev, cfg_.frequency_hz))) fail("set_ranging_frequency_hz", st);
    const uint8_t mode = cfg_.autonomous ? VL53L5CX_RANGING_MODE_AUTONOMOUS : VL53L5CX_RANGING_MODE_CONTINUOUS;
    if ((st = vl53l5cx_set_ranging_mode(&impl_->dev, mode))) fail("set_ranging_mode", st);
    if (cfg_.autonomous) {
        if ((st = vl53l5cx_set_integration_time_ms(&impl_->dev, cfg_.integration_ms))) fail("set_integration_time_ms", st);
    }
    uint8_t freq = 0;
    vl53l5cx_get_ranging_frequency_hz(&impl_->dev, &freq);
    cfg_.frequency_hz = freq;
    if (cfg_.autonomous) {
        uint32_t it = 0;
        vl53l5cx_get_integration_time_ms(&impl_->dev, &it);
        cfg_.integration_ms = it;
    } else {
        // Continuous mode: integration spans (almost) the whole period.
        cfg_.integration_ms = freq ? 1000u / freq : 0u;
    }
    init_ms_ = (monotonic_ns() - t0) / 1000000;
}

void Vl53l5cx::start() {
    uint8_t st = vl53l5cx_start_ranging(&impl_->dev);
    if (st) fail("start_ranging", st);
    ranging_ = true;
}

void Vl53l5cx::stop() {
    uint8_t st = vl53l5cx_stop_ranging(&impl_->dev);
    ranging_ = false;
    if (st) fail("stop_ranging", st);
}

bool Vl53l5cx::wait_data_ready(int timeout_ms, int poll_us) {
    const int64_t deadline = monotonic_ns() + int64_t(timeout_ms) * 1000000LL;
    for (;;) {
        uint8_t ready = 0;
        uint8_t st = vl53l5cx_check_data_ready(&impl_->dev, &ready);
        const int64_t now = monotonic_ns();
        if (st == VL53L5CX_STATUS_OK && ready) {
            last_ready_ns_ = now;
            return true;
        }
        if (now >= deadline) return false;
        std::this_thread::sleep_for(std::chrono::microseconds(poll_us));
    }
}

ToFFrame Vl53l5cx::read() {
    uint8_t st = vl53l5cx_get_ranging_data(&impl_->dev, &impl_->res);
    const int64_t now = monotonic_ns();
    if (st) fail("get_ranging_data", st);
    ToFFrame f;
    const auto &r = impl_->res;
    for (int i = 0; i < kZones; ++i) {
        const int k = i * VL53L5CX_NB_TARGET_PER_ZONE;
        f.distance_mm[i] = r.distance_mm[k];
        f.target_status[i] = r.target_status[k];
        f.range_sigma_mm[i] = r.range_sigma_mm[k];
        f.nb_target_detected[i] = r.nb_target_detected[i];
        const uint8_t s = r.target_status[k];
        f.valid[i] = r.nb_target_detected[i] > 0 &&
                     (s == 5 || (cfg_.accept_status_6_9 && (s == 6 || s == 9)));
    }
    f.silicon_temp_degc = r.silicon_temp_degc;
    f.data_ready_ns = last_ready_ns_;
    f.receive_timestamp_ns = now;
    f.read_latency_ns = now - last_ready_ns_;
    // No hardware timestamp: the frame becomes ready after integration + processing.
    // We take the midpoint of integration as "measurement time": data_ready - integration/2.
    // Processing delay inside the sensor and the polling granularity are NOT modelled.
    f.measurement_timestamp_ns = last_ready_ns_ - int64_t(cfg_.integration_ms) * 1000000LL / 2;
    return f;
}

uint32_t Vl53l5cx::i2c_errors() const { return impl_->dev.platform.error_count; }
uint32_t Vl53l5cx::effective_chunk() const { return impl_->dev.platform.max_chunk; }
std::string Vl53l5cx::uld_version() const { return VL53L5CX_API_REVISION; }

}  // namespace rpm::sensor
