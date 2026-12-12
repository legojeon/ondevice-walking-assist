#include "tflite/tflite_model.hpp"

#include <cstdint>
#include <stdexcept>

// TFLite 2.16 C API 중 쓰는 부분만 선언 (보드에 개발 헤더 패키지가 없음)
extern "C" {
struct TfLiteModel;
struct TfLiteInterpreterOptions;
struct TfLiteInterpreter;
struct TfLiteTensor;
struct TfLiteDelegate;
TfLiteModel* TfLiteModelCreateFromFile(const char*);
void TfLiteModelDelete(TfLiteModel*);
TfLiteInterpreterOptions* TfLiteInterpreterOptionsCreate();
void TfLiteInterpreterOptionsDelete(TfLiteInterpreterOptions*);
void TfLiteInterpreterOptionsSetNumThreads(TfLiteInterpreterOptions*, int32_t);
void TfLiteInterpreterOptionsAddDelegate(TfLiteInterpreterOptions*, TfLiteDelegate*);
TfLiteInterpreter* TfLiteInterpreterCreate(const TfLiteModel*, const TfLiteInterpreterOptions*);
void TfLiteInterpreterDelete(TfLiteInterpreter*);
int TfLiteInterpreterAllocateTensors(TfLiteInterpreter*);
int TfLiteInterpreterInvoke(TfLiteInterpreter*);
int32_t TfLiteInterpreterGetInputTensorCount(const TfLiteInterpreter*);
TfLiteTensor* TfLiteInterpreterGetInputTensor(const TfLiteInterpreter*, int32_t);
int32_t TfLiteInterpreterGetOutputTensorCount(const TfLiteInterpreter*);
const TfLiteTensor* TfLiteInterpreterGetOutputTensor(const TfLiteInterpreter*, int32_t);
void* TfLiteTensorData(const TfLiteTensor*);
size_t TfLiteTensorByteSize(const TfLiteTensor*);
const char* TfLiteTensorName(const TfLiteTensor*);
int TfLiteTensorType(const TfLiteTensor*);
int32_t TfLiteTensorNumDims(const TfLiteTensor*);
int32_t TfLiteTensorDim(const TfLiteTensor*, int32_t);
// TfLiteGpuDelegateOptionsV2 (앞 필드 순서는 2.16 delegate.h 와 동일, 뒤는 여유 공간)
struct GpuDelegateOptions {
    int32_t is_precision_loss_allowed, inference_preference, inference_priority1, inference_priority2, inference_priority3;
    int64_t experimental_flags;
    int32_t max_delegated_partitions;
    const char* serialization_dir;
    const char* model_token;
    char reserved[256];
};
GpuDelegateOptions TfLiteGpuDelegateOptionsV2Default();
TfLiteDelegate* TfLiteGpuDelegateV2Create(const GpuDelegateOptions*);
void TfLiteGpuDelegateV2Delete(TfLiteDelegate*);
struct XnnpackDelegateOptions { int32_t num_threads; uint32_t flags; char reserved[256]; };
XnnpackDelegateOptions TfLiteXNNPackDelegateOptionsDefault();
TfLiteDelegate* TfLiteXNNPackDelegateCreate(const XnnpackDelegateOptions*);
void TfLiteXNNPackDelegateDelete(TfLiteDelegate*);
}

namespace rpm {
namespace {
constexpr int kTfLiteFloat32 = 1, kTfLiteInt32 = 2, kTfLiteUInt8 = 3;
constexpr int64_t kGpuFlagSerialization = 1 << 3;  // TFLITE_GPU_EXPERIMENTAL_FLAGS_ENABLE_SERIALIZATION

TensorSpec spec_of(const TfLiteTensor* t) {
    TensorSpec s;
    s.name = TfLiteTensorName(t);
    for (int i = 0; i < TfLiteTensorNumDims(t); ++i) s.dims.push_back(uint32_t(TfLiteTensorDim(t, i)));
    s.bytes = TfLiteTensorByteSize(t);
    switch (TfLiteTensorType(t)) {
        case kTfLiteFloat32: s.dtype = QNN_DATATYPE_FLOAT_32; break;
        case kTfLiteUInt8: s.dtype = QNN_DATATYPE_UINT_8; break;
        case kTfLiteInt32: s.dtype = QNN_DATATYPE_INT_32; break;
        default: throw std::runtime_error("tflite: unsupported tensor type for " + s.name);
    }
    return s;  // quantized=false, scale 1, offset 0
}
}  // namespace

TfliteModel::TfliteModel(const std::string& path, std::string name, const TfliteConfig& cfg)
    : name_(std::move(name)), gpu_(cfg.device == "gpu") {
    if (cfg.device != "gpu" && cfg.device != "cpu") throw std::invalid_argument("tflite device must be gpu or cpu: " + cfg.device);
    auto* model = TfLiteModelCreateFromFile(path.c_str());
    if (!model) throw std::runtime_error("tflite: cannot load " + path);
    model_ = model;
    auto* opts = TfLiteInterpreterOptionsCreate();
    opts_ = opts;
    if (gpu_) {
        GpuDelegateOptions g = TfLiteGpuDelegateOptionsV2Default();
        g.is_precision_loss_allowed = 1;  // fp16 (모바일 GPU 일반 설정)
        g.inference_preference = 1;       // SUSTAINED_SPEED: 같은 모델을 반복 실행
        g.inference_priority1 = 2;        // MIN_LATENCY
        g.inference_priority2 = g.inference_priority3 = 0;
        if (!cfg.cache_dir.empty()) {
            g.experimental_flags |= kGpuFlagSerialization;
            g.serialization_dir = cfg.cache_dir.c_str();
            g.model_token = name_.c_str();
        }
        delegate_ = TfLiteGpuDelegateV2Create(&g);
    } else {
        XnnpackDelegateOptions x = TfLiteXNNPackDelegateOptionsDefault();
        x.num_threads = cfg.threads;
        delegate_ = TfLiteXNNPackDelegateCreate(&x);
    }
    if (!delegate_) throw std::runtime_error("tflite: delegate creation failed (" + cfg.device + ")");
    TfLiteInterpreterOptionsAddDelegate(opts, static_cast<TfLiteDelegate*>(delegate_));
    TfLiteInterpreterOptionsSetNumThreads(opts, cfg.threads);
    auto* it = TfLiteInterpreterCreate(model, opts);
    if (!it || TfLiteInterpreterAllocateTensors(it) != 0) throw std::runtime_error("tflite: interpreter init failed for " + path);
    interp_ = it;
    for (int i = 0; i < TfLiteInterpreterGetInputTensorCount(it); ++i) in_.push_back(spec_of(TfLiteInterpreterGetInputTensor(it, i)));
    for (int i = 0; i < TfLiteInterpreterGetOutputTensorCount(it); ++i) out_.push_back(spec_of(TfLiteInterpreterGetOutputTensor(it, i)));
}

TfliteModel::~TfliteModel() {
    if (interp_) TfLiteInterpreterDelete(static_cast<TfLiteInterpreter*>(interp_));
    if (opts_) TfLiteInterpreterOptionsDelete(static_cast<TfLiteInterpreterOptions*>(opts_));
    if (delegate_) {
        if (gpu_) TfLiteGpuDelegateV2Delete(static_cast<TfLiteDelegate*>(delegate_));
        else TfLiteXNNPackDelegateDelete(static_cast<TfLiteDelegate*>(delegate_));
    }
    if (model_) TfLiteModelDelete(static_cast<TfLiteModel*>(model_));
}

void* TfliteModel::tensor_data(bool input, size_t index) {
    auto* it = static_cast<TfLiteInterpreter*>(interp_);
    return input ? TfLiteTensorData(TfLiteInterpreterGetInputTensor(it, int32_t(index)))
                 : TfLiteTensorData(TfLiteInterpreterGetOutputTensor(it, int32_t(index)));
}

void TfliteModel::execute(int) {
    if (TfLiteInterpreterInvoke(static_cast<TfLiteInterpreter*>(interp_)) != 0) throw std::runtime_error("tflite: invoke failed for " + name_);
}

}  // namespace rpm
