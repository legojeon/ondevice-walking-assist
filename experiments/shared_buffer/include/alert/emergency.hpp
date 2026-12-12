#pragma once
// CPU 긴급 경고: 가까운 객체·장애물이 갑자기 나타나면 SLM 을 기다리지 않고 즉시 출력
#include <map>
#include <optional>
#include <string>

#include "temporal/temporal.hpp"

namespace rpm {

struct Alert {
    std::string source;     // cpu | slm
    std::string message;
    uint64_t frame_id = 0;
    int64_t capture_ns = 0, emit_ns = 0;
};

struct EmergencyConfig {
    float near_m = 1.5f;          // 객체가 이 거리 안에
    float tof_near_m = 1.0f;      // 중앙 ToF 장애물이 이 거리 안에
    float sudden_drop_m = 0.5f;   // 기준 프레임 대비 이만큼 가까워졌거나, 새로 나타났으면 "갑자기"
    int64_t cooldown_ns = 3000000000LL;
};

class Emergency {
public:
    explicit Emergency(EmergencyConfig cfg = {}) : cfg_(cfg) {}
    std::optional<Alert> check(const TemporalWindow& w, int64_t now);
private:
    bool cooled(const std::string& key, int64_t now);
    EmergencyConfig cfg_;
    std::map<std::string, int64_t> last_;
};

}  // namespace rpm
