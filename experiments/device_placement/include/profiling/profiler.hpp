#pragma once
// JSONL 이벤트 로그 + 분포 요약(mean/p50/p95/p99)
#include <cstdio>
#include <map>
#include <mutex>
#include <nlohmann/json.hpp>
#include <string>
#include <vector>

namespace rpm {

class Profiler {
public:
    explicit Profiler(const std::string& jsonl_path);
    ~Profiler();
    void log(const nlohmann::json& rec);                 // 한 줄 기록
    void sample(const std::string& metric, double v);    // 분포 수집
    nlohmann::json summary() const;                      // metric → {n, mean, p50, p95, p99, max}
private:
    FILE* f_ = nullptr;
    mutable std::mutex mu_;
    std::map<std::string, std::vector<double>> samples_;
};

}  // namespace rpm
