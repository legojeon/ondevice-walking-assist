#include "qnn/qnn_runtime.hpp"

#include <QNN/HTP/QnnHtpDevice.h>
#include <QNN/HTP/QnnHtpPerfInfrastructure.h>
#include <QNN/QnnSdkBuildId.h>
#include <dlfcn.h>

#include <cstdarg>
#include <cstdio>
#include <cstring>
#include <fstream>
#include <iterator>

#include "common/clock.hpp"

namespace rpm {

namespace {
int g_log_level = 2;
void log_cb(const char* fmt, QnnLog_Level_t level, uint64_t, va_list args) {
    if (int(level) > g_log_level) return;
    std::fprintf(stderr, "[qnn %d] ", int(level));
    std::vfprintf(stderr, fmt, args);
    std::fprintf(stderr, "\n");
}

template <class F>
auto with_tensor(Qnn_Tensor_t& t, F f) {
    if (t.version == QNN_TENSOR_VERSION_2) return f(t.v2);
    return f(t.v1);
}
template <class F>
auto with_tensor(const Qnn_Tensor_t& t, F f) {
    if (t.version == QNN_TENSOR_VERSION_2) return f(t.v2);
    return f(t.v1);
}

size_t dtype_bytes(Qnn_DataType_t d) {
    switch (d) {
        case QNN_DATATYPE_INT_8: case QNN_DATATYPE_UINT_8: case QNN_DATATYPE_UFIXED_POINT_8:
        case QNN_DATATYPE_SFIXED_POINT_8: case QNN_DATATYPE_BOOL_8: return 1;
        case QNN_DATATYPE_INT_16: case QNN_DATATYPE_UINT_16: case QNN_DATATYPE_UFIXED_POINT_16:
        case QNN_DATATYPE_SFIXED_POINT_16: case QNN_DATATYPE_FLOAT_16: return 2;
        case QNN_DATATYPE_INT_32: case QNN_DATATYPE_UINT_32: case QNN_DATATYPE_UFIXED_POINT_32:
        case QNN_DATATYPE_SFIXED_POINT_32: case QNN_DATATYPE_FLOAT_32: return 4;
        case QNN_DATATYPE_INT_64: case QNN_DATATYPE_UINT_64: case QNN_DATATYPE_FLOAT_64: return 8;
        default: throw std::runtime_error("unsupported qnn dtype " + std::to_string(int(d)));
    }
}

#define QNN_CHECK(expr, what)                                  \
    do {                                                       \
        Qnn_ErrorHandle_t _e = (expr);                         \
        if (_e != QNN_SUCCESS) throw QnnError((what), _e);     \
    } while (0)
}  // namespace

const char* to_string(BindMode m) {
    switch (m) {
        case BindMode::Raw: return "raw";
        case BindMode::MemHandleIon: return "memhandle_ion";
        case BindMode::MemHandleDmaBuf: return "memhandle_dmabuf";
    }
    return "?";
}

// ---------------------------------------------------------------- QnnBackend
std::shared_ptr<QnnBackend> QnnBackend::create(const std::string& backend_lib, const std::string& system_lib,
                                               int log_level) {
    g_log_level = log_level;
    std::shared_ptr<QnnBackend> b(new QnnBackend());
    b->lib_ = dlopen(backend_lib.c_str(), RTLD_NOW | RTLD_LOCAL);
    if (!b->lib_) throw std::runtime_error("dlopen " + backend_lib + ": " + dlerror());
    using GetProviders = Qnn_ErrorHandle_t (*)(const QnnInterface_t***, uint32_t*);
    auto gp = reinterpret_cast<GetProviders>(dlsym(b->lib_, "QnnInterface_getProviders"));
    if (!gp) throw std::runtime_error("QnnInterface_getProviders missing");
    const QnnInterface_t** prov = nullptr;
    uint32_t n = 0;
    QNN_CHECK(gp(&prov, &n), "getProviders");
    bool found = false;
    for (uint32_t i = 0; i < n; ++i) {
        if (prov[i]->apiVersion.coreApiVersion.major == QNN_API_VERSION_MAJOR &&
            prov[i]->apiVersion.coreApiVersion.minor >= QNN_API_VERSION_MINOR) {
            b->api_ = prov[i]->QNN_INTERFACE_VER_NAME;
            found = true;
            break;
        }
    }
    if (!found) throw std::runtime_error("no compatible QNN interface provider");

    b->syslib_ = dlopen(system_lib.c_str(), RTLD_NOW | RTLD_LOCAL);
    if (!b->syslib_) throw std::runtime_error("dlopen " + system_lib + ": " + dlerror());
    using GetSysProviders = Qnn_ErrorHandle_t (*)(const QnnSystemInterface_t***, uint32_t*);
    auto gsp = reinterpret_cast<GetSysProviders>(dlsym(b->syslib_, "QnnSystemInterface_getProviders"));
    const QnnSystemInterface_t** sprov = nullptr;
    QNN_CHECK(gsp(&sprov, &n), "getSystemProviders");
    if (n == 0) throw std::runtime_error("no QNN system interface");
    b->sys_ = sprov[0]->QNN_SYSTEM_INTERFACE_VER_NAME;

    QNN_CHECK(b->api_.logCreate(log_cb, QnnLog_Level_t(log_level), &b->log_), "logCreate");
    QNN_CHECK(b->api_.backendCreate(b->log_, nullptr, &b->backend_), "backendCreate");
    if (b->api_.deviceCreate) QNN_CHECK(b->api_.deviceCreate(b->log_, nullptr, &b->device_), "deviceCreate");
    return b;
}

QnnBackend::~QnnBackend() {
    if (perf_set_ && device_) {
        QnnDevice_Infrastructure_t infra = nullptr;
        if (api_.deviceGetInfrastructure(&infra) == QNN_SUCCESS && infra) {
            auto* htp = reinterpret_cast<QnnHtpDevice_Infrastructure_t*>(infra);
            htp->perfInfra.destroyPowerConfigId(power_config_id_);
        }
    }
    if (device_ && api_.deviceFree) api_.deviceFree(device_);
    if (backend_) api_.backendFree(backend_);
    if (log_) api_.logFree(log_);
    // dlclose 생략: FastRPC 스레드가 남아 있을 수 있어 프로세스 종료 시 정리에 맡김
}

std::string QnnBackend::build_id() const {
    const char* id = nullptr;
    if (api_.backendGetBuildId && api_.backendGetBuildId(&id) == QNN_SUCCESS && id) return id;
    return "?";
}

bool QnnBackend::set_perf_burst() {
    QnnDevice_Infrastructure_t infra = nullptr;
    if (!api_.deviceGetInfrastructure || api_.deviceGetInfrastructure(&infra) != QNN_SUCCESS || !infra) return false;
    auto* htp = reinterpret_cast<QnnHtpDevice_Infrastructure_t*>(infra);
    if (htp->infraType != QNN_HTP_DEVICE_INFRASTRUCTURE_TYPE_PERF) return false;
    auto& p = htp->perfInfra;
    if (p.createPowerConfigId(0, 0, &power_config_id_) != QNN_SUCCESS) return false;
    QnnHtpPerfInfrastructure_PowerConfig_t c{};
    c.option = QNN_HTP_PERF_INFRASTRUCTURE_POWER_CONFIGOPTION_DCVS_V3;
    auto& d = c.dcvsV3Config;
    d.contextId = power_config_id_;
    d.setDcvsEnable = 1; d.dcvsEnable = 0;
    d.powerMode = QNN_HTP_PERF_INFRASTRUCTURE_POWERMODE_PERFORMANCE_MODE;
    d.setSleepLatency = 1; d.sleepLatency = 40;
    d.setSleepDisable = 1; d.sleepDisable = 1;
    d.setBusParams = 1;
    d.busVoltageCornerMin = d.busVoltageCornerTarget = d.busVoltageCornerMax = DCVS_VOLTAGE_VCORNER_MAX_VOLTAGE_CORNER;
    d.setCoreParams = 1;
    d.coreVoltageCornerMin = d.coreVoltageCornerTarget = d.coreVoltageCornerMax = DCVS_VOLTAGE_VCORNER_MAX_VOLTAGE_CORNER;
    const QnnHtpPerfInfrastructure_PowerConfig_t* cfgs[] = {&c, nullptr};
    perf_set_ = p.setPowerConfig(power_config_id_, cfgs) == QNN_SUCCESS;
    return perf_set_;
}

// ---------------------------------------------------------------- QnnModel
QnnModel::QnnModel(std::shared_ptr<QnnBackend> be, const std::string& context_path, std::string name, uint32_t async_queue_depth)
    : be_(std::move(be)), name_(std::move(name)) {
    std::ifstream f(context_path, std::ios::binary);
    if (!f) throw std::runtime_error("cannot open " + context_path);
    std::vector<uint8_t> blob((std::istreambuf_iterator<char>(f)), {});

    const auto& sys = be_->sys();
    QnnSystemContext_Handle_t sctx = nullptr;
    QNN_CHECK(sys.systemContextCreate(&sctx), "systemContextCreate");
    const QnnSystemContext_BinaryInfo_t* info = nullptr;
    Qnn_ContextBinarySize_t info_size = 0;
    QNN_CHECK(sys.systemContextGetBinaryInfo(sctx, blob.data(), blob.size(), &info, &info_size), "getBinaryInfo");

    uint32_t ngraphs = 0;
    QnnSystemContext_GraphInfo_t* graphs = nullptr;
    switch (info->version) {
        case QNN_SYSTEM_CONTEXT_BINARY_INFO_VERSION_1: ngraphs = info->contextBinaryInfoV1.numGraphs; graphs = info->contextBinaryInfoV1.graphs; break;
        case QNN_SYSTEM_CONTEXT_BINARY_INFO_VERSION_2: ngraphs = info->contextBinaryInfoV2.numGraphs; graphs = info->contextBinaryInfoV2.graphs; break;
        case QNN_SYSTEM_CONTEXT_BINARY_INFO_VERSION_3: ngraphs = info->contextBinaryInfoV3.numGraphs; graphs = info->contextBinaryInfoV3.graphs; break;
        default: throw std::runtime_error("unknown binary info version");
    }
    if (ngraphs != 1) throw std::runtime_error(name_ + ": expected 1 graph, got " + std::to_string(ngraphs));
    const char* gname = nullptr;
    uint32_t nin = 0, nout = 0;
    Qnn_Tensor_t *gin = nullptr, *gout = nullptr;
    auto take = [&](auto& g) { gname = g.graphName; nin = g.numGraphInputs; gin = g.graphInputs; nout = g.numGraphOutputs; gout = g.graphOutputs; };
    switch (graphs[0].version) {
        case QNN_SYSTEM_CONTEXT_GRAPH_INFO_VERSION_1: take(graphs[0].graphInfoV1); break;
        case QNN_SYSTEM_CONTEXT_GRAPH_INFO_VERSION_2: take(graphs[0].graphInfoV2); break;
        case QNN_SYSTEM_CONTEXT_GRAPH_INFO_VERSION_3: take(graphs[0].graphInfoV3); break;
        default: throw std::runtime_error("unknown graph info version");
    }
    std::string graph_name = gname;

    names_store_.reserve(nin + nout);
    dims_store_.reserve(nin + nout);
    auto copy = [&](Qnn_Tensor_t* src, uint32_t n, std::vector<Qnn_Tensor_t>& tmpl, std::vector<TensorSpec>& specs) {
        for (uint32_t i = 0; i < n; ++i) {
            Qnn_Tensor_t t = src[i];
            TensorSpec s;
            with_tensor(t, [&](auto& v) {
                names_store_.emplace_back(v.name);
                dims_store_.emplace_back(v.dimensions, v.dimensions + v.rank);
                v.name = names_store_.back().c_str();
                v.dimensions = dims_store_.back().data();
                s.name = names_store_.back();
                s.dims = dims_store_.back();
                s.dtype = v.dataType;
                if (v.quantizeParams.encodingDefinition == QNN_DEFINITION_DEFINED &&
                    v.quantizeParams.quantizationEncoding == QNN_QUANTIZATION_ENCODING_SCALE_OFFSET) {
                    s.quantized = true;
                    s.scale = v.quantizeParams.scaleOffsetEncoding.scale;
                    s.offset = v.quantizeParams.scaleOffsetEncoding.offset;
                }
                size_t e = 1;
                for (auto d : s.dims) e *= d;
                s.bytes = e * dtype_bytes(s.dtype);
                v.memType = QNN_TENSORMEMTYPE_RAW;
                v.clientBuf = {nullptr, 0};
                if constexpr (std::is_same_v<std::decay_t<decltype(v)>, Qnn_TensorV2_t>) {
                    v.isDynamicDimensions = nullptr;
                    v.sparseParams = QNN_SPARSE_PARAMS_INIT;
                }
                return 0;
            });
            tmpl.push_back(t);
            specs.push_back(std::move(s));
        }
    };
    copy(gin, nin, in_tmpl_, in_specs_);
    copy(gout, nout, out_tmpl_, out_specs_);
    sys.systemContextFree(sctx);

    QnnContext_Config_t qcfg = QNN_CONTEXT_CONFIG_INIT;
    const QnnContext_Config_t* cfgs[] = {nullptr, nullptr};
    if (async_queue_depth > 0) {
        qcfg.option = QNN_CONTEXT_CONFIG_ASYNC_EXECUTION_QUEUE_DEPTH;
        qcfg.asyncExeQueueDepth.type = QNN_CONTEXT_ASYNC_EXECUTION_QUEUE_DEPTH_TYPE_NUMERIC;
        qcfg.asyncExeQueueDepth.depth = async_queue_depth;
        cfgs[0] = &qcfg;
    }
    QNN_CHECK(api().contextCreateFromBinary(be_->backend(), be_->device(), async_queue_depth ? cfgs : nullptr, blob.data(), blob.size(), &ctx_, nullptr),
              name_ + ": contextCreateFromBinary");
    QNN_CHECK(api().graphRetrieve(ctx_, graph_name.c_str(), &graph_), name_ + ": graphRetrieve");
}

QnnModel::~QnnModel() {
    for (auto& s : sets_)
        for (auto h : s.handles) api().memDeRegister(&h, 1);
    if (ctx_) api().contextFree(ctx_, nullptr);
}

int QnnModel::add_binding_set(const std::vector<SharedBuffer*>& in, const std::vector<SharedBuffer*>& out, BindMode mode,
                              int64_t* register_ns) {
    if (in.size() != in_tmpl_.size() || out.size() != out_tmpl_.size())
        throw std::runtime_error(name_ + ": binding count mismatch");
    Binding b{in_tmpl_, out_tmpl_, {}};
    int64_t t0 = now_ns();
    auto bind = [&](Qnn_Tensor_t& t, const TensorSpec& s, SharedBuffer* buf) {
        if (buf->size() < s.bytes) throw std::runtime_error(name_ + ": buffer too small for " + s.name);
        with_tensor(t, [&](auto& v) {
            if (mode == BindMode::Raw) {
                v.memType = QNN_TENSORMEMTYPE_RAW;
                v.clientBuf = {buf->data(), uint32_t(s.bytes)};
                return 0;
            }
            if (buf->fd() < 0) throw std::runtime_error(name_ + ": memhandle needs fd-backed buffer");
            Qnn_MemDescriptor_t d = QNN_MEM_DESCRIPTOR_INIT;
            d.memShape = {uint32_t(s.dims.size()), const_cast<uint32_t*>(s.dims.data()), nullptr};
            d.dataType = s.dtype;
            if (mode == BindMode::MemHandleIon) {
                d.memType = QNN_MEM_TYPE_ION;
                d.ionInfo.fd = buf->fd();
            } else {
                d.memType = QNN_MEM_TYPE_DMA_BUF;
                d.dmaBufInfo.fd = buf->fd();
                d.dmaBufInfo.data = buf->data();
            }
            Qnn_MemHandle_t h = nullptr;
            QNN_CHECK(api().memRegister(ctx_, &d, 1, &h), name_ + ": memRegister(" + to_string(mode) + ") " + s.name);
            b.handles.push_back(h);
            v.memType = QNN_TENSORMEMTYPE_MEMHANDLE;
            v.memHandle = h;
            return 0;
        });
    };
    for (size_t i = 0; i < in.size(); ++i) bind(b.in[i], in_specs_[i], in[i]);
    for (size_t i = 0; i < out.size(); ++i) bind(b.out[i], out_specs_[i], out[i]);
    if (register_ns) *register_ns = now_ns() - t0;
    std::lock_guard<std::mutex> lk(sets_mu_);
    sets_.push_back(std::move(b));
    return int(sets_.size()) - 1;
}

void QnnModel::release_binding_set(int set) {
    std::lock_guard<std::mutex> lk(sets_mu_);
    Binding& b = sets_.at(size_t(set));
    for (auto h : b.handles) api().memDeRegister(&h, 1);
    b.handles.clear();
    b.in.clear();
    b.out.clear();
}

void QnnModel::execute(int set) {
    Binding& b = sets_.at(size_t(set));
    if (b.in.empty()) throw std::runtime_error(name_ + ": binding set released");
    QNN_CHECK(api().graphExecute(graph_, b.in.data(), uint32_t(b.in.size()), b.out.data(), uint32_t(b.out.size()),
                                 nullptr, nullptr),
              name_ + ": graphExecute");
}

namespace {
void async_trampoline(void* param, Qnn_NotifyStatus_t st) {
    auto* fn = static_cast<std::function<void(Qnn_ErrorHandle_t)>*>(param);
    (*fn)(st.error);
    delete fn;
}
}  // namespace

void QnnModel::execute_async(int set, std::function<void(Qnn_ErrorHandle_t)> cb) {
    if (!api().graphExecuteAsync) throw QnnError(name_ + ": graphExecuteAsync not provided", QNN_COMMON_ERROR_NOT_SUPPORTED);
    Binding& b = sets_.at(size_t(set));
    auto* fn = new std::function<void(Qnn_ErrorHandle_t)>(std::move(cb));
    Qnn_ErrorHandle_t e = api().graphExecuteAsync(graph_, b.in.data(), uint32_t(b.in.size()), b.out.data(),
                                                  uint32_t(b.out.size()), nullptr, nullptr, async_trampoline, fn);
    if (e != QNN_SUCCESS) {
        delete fn;  // 실패한 호출은 notify를 부르지 않음 (헤더 문서)
        throw QnnError(name_ + ": graphExecuteAsync", e);
    }
}

}  // namespace rpm
