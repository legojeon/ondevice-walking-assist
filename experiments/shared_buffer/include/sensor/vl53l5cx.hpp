// VL53L5CX 8x8 ToF driver (RAII) on top of the ST ULD 1.3.9 and a Linux I2C platform.
// The connected chip was identified as VL53L5CX (device_id 0xF0, revision 0x02).
#pragma once

#include <array>
#include <cstdint>
#include <memory>
#include <string>

namespace rpm::sensor {

constexpr int kZones = 64;

struct ToFFrame {
    // Per-zone data (row-major as delivered by the ULD; see docs/TOF_SENSOR.md for orientation).
    std::array<int16_t, kZones> distance_mm{};
    std::array<uint8_t, kZones> target_status{};
    std::array<uint16_t, kZones> range_sigma_mm{};
    std::array<uint8_t, kZones> nb_target_detected{};
    std::array<bool, kZones> valid{};
    int8_t silicon_temp_degc = 0;
    // Timestamps, CLOCK_MONOTONIC ns.
    int64_t data_ready_ns = 0;            // first poll that reported data ready
    int64_t receive_timestamp_ns = 0;     // ranging data fully read over I2C
    int64_t measurement_timestamp_ns = 0; // ESTIMATE: data_ready_ns - integration_ms/2 (no HW timestamp)
    int64_t read_latency_ns = 0;          // receive - data_ready (I2C read cost)
};

struct ToFConfig {
    std::string device = "/dev/i2c-1";
    uint16_t address = 0x29;
    uint32_t max_chunk = 2048;    // bytes per I2C message (same as the known-good reference driver)
    uint8_t frequency_hz = 15;    // 8x8 max is 15 Hz
    uint32_t integration_ms = 20; // autonomous mode integration time
    bool autonomous = true;       // VL53L5CX_RANGING_MODE_AUTONOMOUS vs CONTINUOUS
    bool accept_status_6_9 = false; // ST: 5 = valid; 6/9 = valid with lower confidence
};

class Vl53l5cx {
public:
    explicit Vl53l5cx(ToFConfig cfg);
    ~Vl53l5cx();
    Vl53l5cx(const Vl53l5cx &) = delete;
    Vl53l5cx &operator=(const Vl53l5cx &) = delete;

    bool is_alive();
    // Uploads firmware and configures 8x8 / frequency / mode. Throws std::runtime_error.
    void init();
    void start();
    void stop();
    // Polls check_data_ready every poll_us until ready or timeout. Returns false on timeout.
    bool wait_data_ready(int timeout_ms, int poll_us = 1000);
    // Reads the frame that wait_data_ready reported. Throws on I2C/ULD error.
    ToFFrame read();

    const ToFConfig &config() const { return cfg_; }
    uint32_t i2c_errors() const;
    uint32_t effective_chunk() const;
    std::string uld_version() const;
    int64_t init_time_ms() const { return init_ms_; }

private:
    struct Impl;
    std::unique_ptr<Impl> impl_;
    ToFConfig cfg_;
    bool ranging_ = false;
    int64_t init_ms_ = 0;
    int64_t last_ready_ns_ = 0;
};

int64_t monotonic_ns();

}  // namespace rpm::sensor
