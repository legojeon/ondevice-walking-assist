#pragma once
#include <cstdint>
#include <ctime>

namespace rpm {

// 모든 파이프라인 Timestamp는 CLOCK_MONOTONIC(ns)을 기준으로 한다.
// (카메라 버퍼 timestamp도 CLOCK_MONOTONIC 도메인인지 camera 모듈에서 별도로 검증한다.)
inline int64_t now_ns() {
    timespec ts{};
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return int64_t(ts.tv_sec) * 1000000000LL + ts.tv_nsec;
}

inline int64_t boottime_ns() {
    timespec ts{};
    clock_gettime(CLOCK_BOOTTIME, &ts);
    return int64_t(ts.tv_sec) * 1000000000LL + ts.tv_nsec;
}

inline double ms(int64_t ns) { return double(ns) / 1e6; }

}  // namespace rpm
