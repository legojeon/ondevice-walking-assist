#include "profiling/profiler.hpp"

#include <algorithm>
#include <numeric>
#include <stdexcept>

namespace rpm {

Profiler::Profiler(const std::string& path) {
    f_ = std::fopen(path.c_str(), "w");
    if (!f_) throw std::runtime_error("cannot open " + path);
}

Profiler::~Profiler() {
    if (f_) std::fclose(f_);
}

void Profiler::log(const nlohmann::json& rec) {
    std::string s = rec.dump();
    std::lock_guard<std::mutex> lk(mu_);
    std::fputs(s.c_str(), f_);
    std::fputc('\n', f_);
    std::fflush(f_);  // 중단돼도 기록이 남도록
}

void Profiler::sample(const std::string& metric, double v) {
    std::lock_guard<std::mutex> lk(mu_);
    samples_[metric].push_back(v);
}

nlohmann::json Profiler::summary() const {
    std::lock_guard<std::mutex> lk(mu_);
    nlohmann::json out = nlohmann::json::object();
    for (auto& [k, v0] : samples_) {
        if (v0.empty()) continue;
        auto v = v0;
        std::sort(v.begin(), v.end());
        auto q = [&](double p) { return v[std::min(v.size() - 1, size_t(p * double(v.size() - 1) + 0.5))]; };
        double mean = std::accumulate(v.begin(), v.end(), 0.0) / double(v.size());
        out[k] = {{"n", v.size()}, {"mean", mean}, {"p50", q(0.5)}, {"p95", q(0.95)}, {"p99", q(0.99)}, {"max", v.back()}};
    }
    return out;
}

}  // namespace rpm
