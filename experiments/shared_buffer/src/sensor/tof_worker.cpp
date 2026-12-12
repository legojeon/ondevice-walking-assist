#include "sensor/tof_worker.hpp"

#include <algorithm>
#include <pthread.h>

namespace rpm::sensor {

namespace {
double pct(std::vector<double> v, double p) {
    if (v.empty()) return 0;
    std::sort(v.begin(), v.end());
    size_t i = size_t(p * double(v.size() - 1) + 0.5);
    return v[std::min(i, v.size() - 1)];
}
constexpr size_t kStatWindow = 4096;  // bounded stats history
}  // namespace

ToFWorker::ToFWorker(ToFConfig cfg, size_t ring_capacity) : cfg_(std::move(cfg)), ring_(ring_capacity) {}

ToFWorker::~ToFWorker() { stop(); }

void ToFWorker::start() {
    if (running_) return;
    dev_ = std::make_unique<Vl53l5cx>(cfg_);
    dev_->init();
    cfg_ = dev_->config();  // effective frequency / integration time
    init_ms_ = dev_->init_time_ms();
    dev_->start();
    stop_ = false;
    running_ = true;
    th_ = std::thread([this] { loop(); });
    pthread_setname_np(th_.native_handle(), "tof_worker");
}

void ToFWorker::stop() {
    if (!running_) return;
    stop_ = true;
    if (th_.joinable()) th_.join();
    try { dev_->stop(); } catch (...) {}
    dev_.reset();
    running_ = false;
}

void ToFWorker::loop() {
    uint64_t id = 0;
    int64_t prev_ready = 0;
    const int period_ms = cfg_.frequency_hz ? 1000 / cfg_.frequency_hz : 100;
    while (!stop_) {
        if (!dev_->wait_data_ready(period_ms * 3, 1000)) {
            std::lock_guard<std::mutex> lk(stats_m_);
            ++timeouts_;
            continue;
        }
        ToFFrame f;
        try {
            f = dev_->read();
        } catch (const std::exception &e) {
            std::lock_guard<std::mutex> lk(stats_m_);
            ++read_errors_;
            last_error_ = e.what();
            continue;
        }
        ToFResult r;
        r.sample_id = id++;
        r.measurement_timestamp_ns = f.measurement_timestamp_ns;
        r.receive_timestamp_ns = f.receive_timestamp_ns;
        r.read_latency_ns = f.read_latency_ns;
        r.silicon_temp_degc = f.silicon_temp_degc;
        int nvalid = 0;
        for (int i = 0; i < kZones; ++i) {
            r.valid[i] = f.valid[i];
            // Invalid zones keep their raw value but must not be used (valid[i] == false).
            r.distance_mm[i] = float(f.distance_mm[i]);
            r.range_sigma_mm[i] = f.range_sigma_mm[i];
            r.target_status[i] = f.target_status[i];
            r.nb_target_detected[i] = f.nb_target_detected[i];
            nvalid += f.valid[i];
        }
        ring_.push(r);
        std::lock_guard<std::mutex> lk(stats_m_);
        ++samples_;
        if (!first_ns_) first_ns_ = f.data_ready_ns;
        last_ns_ = f.data_ready_ns;
        auto keep = [](std::vector<double> &v, double x) {
            if (v.size() >= kStatWindow) v.erase(v.begin(), v.begin() + kStatWindow / 2);
            v.push_back(x);
        };
        keep(read_ms_, double(f.read_latency_ns) / 1e6);
        keep(valid_frac_, double(nvalid) / kZones);
        if (prev_ready) keep(interval_ms_, double(f.data_ready_ns - prev_ready) / 1e6);
        prev_ready = f.data_ready_ns;
    }
}

ToFStats ToFWorker::stats() const {
    std::lock_guard<std::mutex> lk(stats_m_);
    ToFStats s;
    s.samples = samples_;
    s.timeouts = timeouts_;
    s.read_errors = read_errors_;
    if (samples_ > 1 && last_ns_ > first_ns_) s.sample_rate_hz = double(samples_ - 1) * 1e9 / double(last_ns_ - first_ns_);
    s.read_latency_p50_ms = pct(read_ms_, 0.5);
    s.read_latency_p95_ms = pct(read_ms_, 0.95);
    s.interval_p50_ms = pct(interval_ms_, 0.5);
    s.interval_p95_ms = pct(interval_ms_, 0.95);
    double acc = 0;
    for (double v : valid_frac_) acc += v;
    s.valid_fraction = valid_frac_.empty() ? 0 : acc / double(valid_frac_.size());
    return s;
}

std::string ToFWorker::last_error() const {
    std::lock_guard<std::mutex> lk(stats_m_);
    return last_error_;
}

}  // namespace rpm::sensor
