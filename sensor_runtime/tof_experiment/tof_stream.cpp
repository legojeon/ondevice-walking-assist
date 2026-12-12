// VL53L7CX(칩 ID는 L5CX로 읽힘) 8x8 프레임을 JSON 한 줄씩 stdout 으로 내보낸다.
// rubikpi-multimodel 의 검증된 ToF 드라이버(ToFWorker)를 그대로 링크한다.
//
// 사용: tof_stream [--seconds S] [--frames N] [--freq HZ] [--integration-ms MS] [--continuous]
// 출력 키: frame, t_meas_ns, t_recv_ns, temp_c, distance_mm[64], status[64], nb_target[64], sigma_mm[64]
// 유효 zone 판정(status 5 등)은 측정 스크립트에서 한다. 원시 값을 모두 내보낸다.
#include <chrono>
#include <csignal>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <memory>
#include <string>
#include <thread>

#include "sensor/tof_worker.hpp"

using namespace rpm::sensor;

static volatile std::sig_atomic_t g_stop = 0;
static void on_signal(int) { g_stop = 1; }

template <typename T>
static void put_array(std::string &s, const char *key, const T *v, bool as_float) {
    s += ",\"";
    s += key;
    s += "\":[";
    char b[32];
    for (int i = 0; i < 64; ++i) {
        if (as_float) std::snprintf(b, sizeof b, "%s%.0f", i ? "," : "", double(v[i]));
        else std::snprintf(b, sizeof b, "%s%d", i ? "," : "", int(v[i]));
        s += b;
    }
    s += ']';
}

int main(int argc, char **argv) {
    double seconds = 10;
    long max_frames = 0;
    ToFConfig cfg;
    for (int i = 1; i < argc; ++i) {
        auto next = [&](const char *name) -> const char * {
            if (i + 1 >= argc) { std::fprintf(stderr, "%s requires a value\n", name); std::exit(2); }
            return argv[++i];
        };
        if (!std::strcmp(argv[i], "--seconds")) seconds = std::atof(next("--seconds"));
        else if (!std::strcmp(argv[i], "--frames")) max_frames = std::atol(next("--frames"));
        else if (!std::strcmp(argv[i], "--freq")) cfg.frequency_hz = uint8_t(std::atoi(next("--freq")));
        else if (!std::strcmp(argv[i], "--integration-ms")) cfg.integration_ms = uint32_t(std::atoi(next("--integration-ms")));
        else if (!std::strcmp(argv[i], "--continuous")) cfg.autonomous = false;
        else { std::fprintf(stderr, "unknown argument: %s\n", argv[i]); return 2; }
    }
    if (!(seconds > 0) || cfg.frequency_hz < 1 || cfg.frequency_hz > 15) {
        std::fprintf(stderr, "--seconds must be > 0 and --freq 1..15 (8x8 mode)\n");
        return 2;
    }
    std::signal(SIGINT, on_signal);
    std::signal(SIGTERM, on_signal);
    std::signal(SIGPIPE, on_signal);

    // 직전 세션 종료 직후에는 init 이 가끔 실패한다(실측: status 1, 재시도 시 정상). 최대 3회 시도
    std::unique_ptr<ToFWorker> wp;
    for (int attempt = 1; attempt <= 3 && !g_stop; ++attempt) {
        wp = std::make_unique<ToFWorker>(cfg, 256);
        try {
            wp->start();
            break;
        } catch (const std::exception &e) {
            std::fprintf(stderr, "ToF start failed (attempt %d/3): %s\n", attempt, e.what());
            wp.reset();
            std::this_thread::sleep_for(std::chrono::seconds(1));
        }
    }
    if (!wp) return 1;
    ToFWorker &w = *wp;
    std::fprintf(stderr, "ToF started: %s 0x%02x freq=%d Hz mode=%s init=%lld ms\n", cfg.device.c_str(), cfg.address,
                 int(cfg.frequency_hz), cfg.autonomous ? "autonomous" : "continuous", (long long)w.init_time_ms());

    // 측정 구간은 첫 프레임부터 센다 (펌웨어 업로드 시간 제외)
    const uint64_t first_pushed = w.ring().total_pushed();
    uint64_t last_id = 0, printed = 0, missed = 0;
    bool have_last = false;
    int64_t t_end = 0;
    std::string line;
    line.reserve(4096);
    while (!g_stop) {
        auto r = w.latest();
        if (!r || w.ring().total_pushed() == first_pushed || (have_last && r->sample_id == last_id)) {
            if (!w.running()) break;
            std::this_thread::sleep_for(std::chrono::milliseconds(3));
            continue;
        }
        if (have_last && r->sample_id > last_id + 1) missed += r->sample_id - last_id - 1;
        last_id = r->sample_id;
        have_last = true;
        if (t_end == 0) t_end = r->receive_timestamp_ns + int64_t(seconds * 1e9);

        char head[160];
        std::snprintf(head, sizeof head, "{\"frame\":%llu,\"t_meas_ns\":%lld,\"t_recv_ns\":%lld,\"temp_c\":%d",
                      (unsigned long long)r->sample_id, (long long)r->measurement_timestamp_ns,
                      (long long)r->receive_timestamp_ns, int(r->silicon_temp_degc));
        line = head;
        put_array(line, "distance_mm", r->distance_mm, true);
        put_array(line, "status", r->target_status, false);
        put_array(line, "nb_target", r->nb_target_detected, false);
        put_array(line, "sigma_mm", r->range_sigma_mm, false);
        line += "}\n";
        if (std::fputs(line.c_str(), stdout) < 0 || std::fflush(stdout) != 0) break;
        ++printed;
        if ((max_frames > 0 && long(printed) >= max_frames) || r->receive_timestamp_ns >= t_end) break;
    }
    const ToFStats s = w.stats();
    w.stop();
    std::fprintf(stderr, "frames=%llu missed=%llu sample_rate_hz=%.2f timeouts=%llu read_errors=%llu\n",
                 (unsigned long long)printed, (unsigned long long)missed, s.sample_rate_hz,
                 (unsigned long long)s.timeouts, (unsigned long long)s.read_errors);
    if (!w.last_error().empty()) std::fprintf(stderr, "last_error=%s\n", w.last_error().c_str());
    return printed > 0 ? 0 : 1;
}
