#pragma once
// TFLite(2.16 C API) 비전 모델: device "gpu" = GPU delegate(OpenCL, fp16), "cpu" = XNNPACK.
// 입출력 메모리는 인터프리터가 소유하고, 파이프라인은 그 주소를 감싸서 쓴다 (모델당 워커 1개라 슬롯 간 충돌 없음).
#include <string>
#include <vector>

#include "qnn/qnn_runtime.hpp"

namespace rpm {

struct TfliteConfig {
    std::string device = "gpu";   // "gpu" | "cpu"
    int threads = 4;              // CPU(XNNPACK) 스레드. GPU 에서는 delegate 밖 연산용
    std::string cache_dir;        // GPU 커널 직렬화 캐시 (비우면 끔)
};

class TfliteModel : public VisionModel {
public:
    TfliteModel(const std::string& path, std::string name, const TfliteConfig& cfg);
    ~TfliteModel() override;
    TfliteModel(const TfliteModel&) = delete;
    TfliteModel& operator=(const TfliteModel&) = delete;

    const std::string& name() const override { return name_; }
    const char* device() const override { return gpu_ ? "gpu" : "cpu"; }
    const std::vector<TensorSpec>& inputs() const override { return in_; }
    const std::vector<TensorSpec>& outputs() const override { return out_; }
    int add_binding_set(const std::vector<SharedBuffer*>&, const std::vector<SharedBuffer*>&, BindMode, int64_t*) override { return 0; }
    void release_binding_set(int) override {}
    void execute(int set) override;
    void* tensor_data(bool input, size_t index) override;

private:
    std::string name_;
    bool gpu_ = false;
    void* model_ = nullptr;
    void* opts_ = nullptr;
    void* interp_ = nullptr;
    void* delegate_ = nullptr;
    std::vector<TensorSpec> in_, out_;
};

}  // namespace rpm
