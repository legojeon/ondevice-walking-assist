#pragma once
// QAIRT 2.46 QNN HTP 런타임 (설치된 /usr/include/QNN 헤더 기준)
//  - QnnBackend : libQnnHtp.so / libQnnSystem.so dlopen, backend·device·log 핸들 (모델 간 공유)
//  - QnnModel   : context binary 1개 = graph 1개. 입출력 TensorSpec, 바인딩 세트(슬롯별 memhandle) 관리
#include <QNN/QnnInterface.h>
#include <QNN/System/QnnSystemInterface.h>

#include <functional>
#include <memory>
#include <mutex>
#include <stdexcept>
#include <string>
#include <vector>

#include "memory/shared_buffer.hpp"

namespace rpm {

class QnnError : public std::runtime_error {
public:
    QnnError(const std::string& what, Qnn_ErrorHandle_t code)
        : std::runtime_error(what + " (qnn error " + std::to_string(code) + ")"), code(code) {}
    Qnn_ErrorHandle_t code;
};

class QnnBackend {
public:
    static std::shared_ptr<QnnBackend> create(const std::string& backend_lib = "libQnnHtp.so",
                                              const std::string& system_lib = "libQnnSystem.so",
                                              int log_level = 2 /*WARN*/);
    ~QnnBackend();
    const QNN_INTERFACE_VER_TYPE& api() const { return api_; }
    const QNN_SYSTEM_INTERFACE_VER_TYPE& sys() const { return sys_; }
    Qnn_BackendHandle_t backend() const { return backend_; }
    Qnn_DeviceHandle_t device() const { return device_; }
    std::string build_id() const;
    // HTP 성능 모드 (DCVS 고정 burst). 실패해도 예외 없이 false 반환.
    bool set_perf_burst();

private:
    QnnBackend() = default;
    void* lib_ = nullptr;
    void* syslib_ = nullptr;
    QNN_INTERFACE_VER_TYPE api_{};
    QNN_SYSTEM_INTERFACE_VER_TYPE sys_{};
    Qnn_LogHandle_t log_ = nullptr;
    Qnn_BackendHandle_t backend_ = nullptr;
    Qnn_DeviceHandle_t device_ = nullptr;
    uint32_t power_config_id_ = 0;
    bool perf_set_ = false;
};

struct TensorSpec {
    std::string name;
    std::vector<uint32_t> dims;
    Qnn_DataType_t dtype{};
    float scale = 1.f;   // real = (q + offset) * scale  (QNN 규약)
    int32_t offset = 0;
    bool quantized = false;
    size_t bytes = 0;
};

enum class BindMode { Raw, MemHandleIon, MemHandleDmaBuf };
const char* to_string(BindMode m);

// 비전 모델 공통 인터페이스: QNN(NPU) 과 TFLite(CPU/GPU) 가 같은 슬롯·워커 구조에 꽂힌다
class VisionModel {
public:
    virtual ~VisionModel() = default;
    virtual const std::string& name() const = 0;
    virtual const char* device() const = 0;   // "npu" | "gpu" | "cpu"
    virtual const std::vector<TensorSpec>& inputs() const = 0;
    virtual const std::vector<TensorSpec>& outputs() const = 0;
    virtual int add_binding_set(const std::vector<SharedBuffer*>& in, const std::vector<SharedBuffer*>& out, BindMode mode,
                                int64_t* register_ns = nullptr) = 0;
    virtual void release_binding_set(int set) = 0;
    virtual void execute(int set) = 0;
    // 런타임이 입출력 메모리를 직접 소유하면(TFLite) 그 주소. nullptr 이면 파이프라인이 슬롯별로 할당
    virtual void* tensor_data(bool /*input*/, size_t /*index*/) { return nullptr; }
};

class QnnModel : public VisionModel {
public:
    // async_queue_depth > 0 이면 QNN_CONTEXT_CONFIG_ASYNC_EXECUTION_QUEUE_DEPTH 설정 (executeAsync 사용 시)
    QnnModel(std::shared_ptr<QnnBackend> be, const std::string& context_path, std::string name, uint32_t async_queue_depth = 0);
    ~QnnModel();
    QnnModel(const QnnModel&) = delete;
    QnnModel& operator=(const QnnModel&) = delete;

    const std::string& name() const override { return name_; }
    const char* device() const override { return "npu"; }
    const std::vector<TensorSpec>& inputs() const override { return in_specs_; }
    const std::vector<TensorSpec>& outputs() const override { return out_specs_; }

    // 바인딩 세트: 입력·출력 버퍼 묶음 1개 (예: 더블 버퍼 슬롯 A/B). memhandle은 한 번만 등록해 재사용.
    // 반환: set id. 등록 실패 시 QnnError.
    int add_binding_set(const std::vector<SharedBuffer*>& in, const std::vector<SharedBuffer*>& out, BindMode mode,
                        int64_t* register_ns = nullptr) override;
    // memhandle 등록 해제. 버퍼를 해제하기 전에 반드시 호출 (fd 재사용 시 ALREADY_REGISTERED 방지)
    void release_binding_set(int set) override;
    void execute(int set) override;  // 동기
    // 비동기: QnnGraph_executeAsync. 완료 시 cb(error) 가 backend 스레드에서 호출됨.
    void execute_async(int set, std::function<void(Qnn_ErrorHandle_t)> cb);
    bool async_supported() const { return api().graphExecuteAsync != nullptr; }

private:
    struct Binding {
        std::vector<Qnn_Tensor_t> in, out;
        std::vector<Qnn_MemHandle_t> handles;
    };
    const QNN_INTERFACE_VER_TYPE& api() const { return be_->api(); }
    std::shared_ptr<QnnBackend> be_;
    std::string name_;
    Qnn_ContextHandle_t ctx_ = nullptr;
    Qnn_GraphHandle_t graph_ = nullptr;
    std::vector<TensorSpec> in_specs_, out_specs_;
    std::vector<Qnn_Tensor_t> in_tmpl_, out_tmpl_;      // 이름/dims 는 아래 저장소를 가리킴
    std::vector<std::string> names_store_;
    std::vector<std::vector<uint32_t>> dims_store_;
    std::vector<Binding> sets_;
    std::mutex sets_mu_;
};

}  // namespace rpm
