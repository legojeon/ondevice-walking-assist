// Adapted from the team QNN bridge. Persistent native-dtype IO; no per-frame FP32 copy.
// ABI definitions come from target SDK headers.
#include <QnnInterface.h>
#include <System/QnnSystemInterface.h>
#include <algorithm>
#include <cmath>
#include <cstdarg>
#include <cstdio>
#include <cstring>
#include <dlfcn.h>
#include <fcntl.h>
#include <map>
#include <iomanip>
#include <limits>
#include <memory>
#include <mutex>
#include <sstream>
#include <stdexcept>
#include <string>
#include <sys/mman.h>
#include <sys/stat.h>
#include <unistd.h>
#include <vector>

static thread_local std::string last_error;
static void check(Qnn_ErrorHandle_t e, const char *op) {
    if (e != QNN_SUCCESS) throw std::runtime_error(std::string(op)+" status="+std::to_string(e));
}
static void log_message(const char *fmt, QnnLog_Level_t level, uint64_t, va_list args) {
    if (level <= QNN_LOG_LEVEL_WARN) { vfprintf(stderr,fmt,args); fputc('\n',stderr); }
}
template<class T> static T symbol(void *lib, const char *name) {
    auto p = reinterpret_cast<T>(dlsym(lib,name));
    if (!p) throw std::runtime_error(std::string("missing symbol ")+name);
    return p;
}
struct Backend {
    void *lib=nullptr;
    QNN_INTERFACE_VER_TYPE api;
    Qnn_BackendHandle_t backend=nullptr;
    Qnn_DeviceHandle_t device=nullptr;
    Qnn_LogHandle_t log=nullptr;
    std::mutex execution;
    explicit Backend(const std::string &path) { try {
        lib=dlopen(path.c_str(),RTLD_NOW|RTLD_LOCAL);
        if (!lib) throw std::runtime_error(dlerror());
        const QnnInterface_t **providers=nullptr; uint32_t count=0;
        check(symbol<decltype(&QnnInterface_getProviders)>(lib,"QnnInterface_getProviders")(&providers,&count),"providers");
        bool found=false;
        for (uint32_t i=0;i<count;i++) if (providers[i]->apiVersion.coreApiVersion.major==QNN_API_VERSION_MAJOR && providers[i]->apiVersion.coreApiVersion.minor>=QNN_API_VERSION_MINOR) {
            api=providers[i]->QNN_INTERFACE_VER_NAME; found=true; break;
        }
        if (!found) throw std::runtime_error("compatible QNN provider not found");
        check(api.logCreate(log_message,QNN_LOG_LEVEL_DEBUG,&log),"logCreate");
        check(api.backendCreate(log,nullptr,&backend),"backendCreate");
        check(api.deviceCreate(log,nullptr,&device),"deviceCreate");
    } catch (...) { release(); throw; }
    }
    void release() {
        if(device) api.deviceFree(device);
        if(backend) api.backendFree(backend);
        if(log) api.logFree(log);
        if(lib) dlclose(lib);
    }
    ~Backend() { release(); }
};
static std::map<std::string,std::weak_ptr<Backend>> backends;
static std::mutex backend_mutex;
static std::shared_ptr<Backend> get_backend(const std::string &path) {
    std::lock_guard<std::mutex> guard(backend_mutex);
    auto b=backends[path].lock();
    if(!b) { b=std::make_shared<Backend>(path); backends[path]=b; }
    return b;
}
#define GETTER(NAME,TYPE,FIELD) static TYPE NAME(const Qnn_Tensor_t &t) { if(t.version==QNN_TENSOR_VERSION_1) return t.v1.FIELD; if(t.version==QNN_TENSOR_VERSION_2) return t.v2.FIELD; throw std::runtime_error("tensor version"); }
GETTER(rank,uint32_t,rank)
GETTER(dimensions,uint32_t*,dimensions)
GETTER(datatype,Qnn_DataType_t,dataType)
GETTER(quant,Qnn_QuantizeParams_t,quantizeParams)
GETTER(tensor_name,const char*,name)
static size_t elements(const Qnn_Tensor_t &t) { size_t n=1; for(uint32_t i=0;i<rank(t);i++) n*=dimensions(t)[i]; return n; }
static size_t width(Qnn_DataType_t d) {
    switch(d) {
    case QNN_DATATYPE_FLOAT_32: case QNN_DATATYPE_INT_32: case QNN_DATATYPE_UINT_32: return 4;
    case QNN_DATATYPE_FLOAT_16: case QNN_DATATYPE_UFIXED_POINT_16: case QNN_DATATYPE_SFIXED_POINT_16: return 2;
    case QNN_DATATYPE_UFIXED_POINT_8: case QNN_DATATYPE_SFIXED_POINT_8: case QNN_DATATYPE_UINT_8: case QNN_DATATYPE_INT_8: return 1;
    default: throw std::runtime_error("unsupported datatype "+std::to_string(d));
    }
}
static const char *dtype_name(Qnn_DataType_t d) {
    switch(d) {
    case QNN_DATATYPE_FLOAT_32: return "float32";
    case QNN_DATATYPE_FLOAT_16: return "float16";
    case QNN_DATATYPE_UFIXED_POINT_8: case QNN_DATATYPE_UINT_8: return "uint8";
    case QNN_DATATYPE_SFIXED_POINT_8: case QNN_DATATYPE_INT_8: return "int8";
    case QNN_DATATYPE_UFIXED_POINT_16: return "uint16";
    case QNN_DATATYPE_SFIXED_POINT_16: return "int16";
    case QNN_DATATYPE_UINT_32: return "uint32";
    case QNN_DATATYPE_INT_32: return "int32";
    default: throw std::runtime_error("unsupported dtype");
    }
}
struct Tensor {
    Qnn_Tensor_t tensor;
    std::string name;
    std::vector<uint32_t> dims;
    std::vector<uint8_t> bytes;
    void initialize(const Qnn_Tensor_t &source) {
        tensor=source; name=tensor_name(source); dims.assign(dimensions(source),dimensions(source)+rank(source));
        auto q=quant(source);
        if(q.quantizationEncoding!=QNN_QUANTIZATION_ENCODING_UNDEFINED && q.quantizationEncoding!=QNN_QUANTIZATION_ENCODING_SCALE_OFFSET)
            throw std::runtime_error("unsupported IO quantization encoding");
        bytes.resize(elements(source)*width(datatype(source)));
        refresh();
    }
    void refresh() {
        if(tensor.version==QNN_TENSOR_VERSION_1) {
            tensor.v1.name=name.c_str(); tensor.v1.dimensions=dims.data();
            tensor.v1.memType=QNN_TENSORMEMTYPE_RAW; tensor.v1.clientBuf={bytes.data(),uint32_t(bytes.size())};
        } else {
            tensor.v2.name=name.c_str(); tensor.v2.dimensions=dims.data();
            tensor.v2.isDynamicDimensions=nullptr;
            tensor.v2.memType=QNN_TENSORMEMTYPE_RAW; tensor.v2.clientBuf={bytes.data(),uint32_t(bytes.size())};
        }
    }

};
struct Model {
    std::shared_ptr<Backend> b;
    Qnn_ContextHandle_t context=nullptr;
    Qnn_GraphHandle_t graph=nullptr;
    void *mapping=MAP_FAILED; size_t length=0;
    void *system_lib=nullptr; QNN_SYSTEM_INTERFACE_VER_TYPE system_api;
    QnnSystemContext_Handle_t system_context=nullptr;
    std::string graph_name, metadata;
    std::vector<Tensor> inputs,outputs;
    std::vector<Qnn_Tensor_t> in_tensors,out_tensors;
    template<class G> void copy_graph(const G &g) {
        graph_name=g.graphName; inputs.resize(g.numGraphInputs); outputs.resize(g.numGraphOutputs);
        for(uint32_t i=0;i<g.numGraphInputs;i++) inputs[i].initialize(g.graphInputs[i]);
        for(uint32_t i=0;i<g.numGraphOutputs;i++) outputs[i].initialize(g.graphOutputs[i]);
    }
    template<class B> void copy_binary_info(const B &info) {
        if(info.numGraphs!=1) throw std::runtime_error("one graph per context required");
        const auto &g=info.graphs[0];
        if(g.version==QNN_SYSTEM_CONTEXT_GRAPH_INFO_VERSION_1) copy_graph(g.graphInfoV1);
        else if(g.version==QNN_SYSTEM_CONTEXT_GRAPH_INFO_VERSION_2) copy_graph(g.graphInfoV2);
        else if(g.version==QNN_SYSTEM_CONTEXT_GRAPH_INFO_VERSION_3) copy_graph(g.graphInfoV3);
        else throw std::runtime_error("graph info version");
    }
    void open(const std::string &path,const std::string &backend) {
        b=get_backend(backend);
        int fd=::open(path.c_str(),O_RDONLY); if(fd<0) throw std::runtime_error("open context "+path);
        struct stat st; if(fstat(fd,&st)) { close(fd); throw std::runtime_error("fstat context"); }
        length=st.st_size; mapping=mmap(nullptr,length,PROT_READ,MAP_PRIVATE,fd,0); close(fd);
        if(mapping==MAP_FAILED) throw std::runtime_error("mmap context");
        system_lib=dlopen("libQnnSystem.so",RTLD_NOW|RTLD_LOCAL);
        if(!system_lib) throw std::runtime_error(dlerror());
        const QnnSystemInterface_t **providers=nullptr; uint32_t n=0;
        check(symbol<decltype(&QnnSystemInterface_getProviders)>(system_lib,"QnnSystemInterface_getProviders")(&providers,&n),"system providers");
        if(!n) throw std::runtime_error("no system provider");
        system_api=providers[0]->QNN_SYSTEM_INTERFACE_VER_NAME;
        check(system_api.systemContextCreate(&system_context),"systemContextCreate");
        const QnnSystemContext_BinaryInfo_t *info=nullptr; Qnn_ContextBinarySize_t size=0;
        check(system_api.systemContextGetBinaryInfo(system_context,mapping,length,&info,&size),"systemContextGetBinaryInfo");
        if(info->version==QNN_SYSTEM_CONTEXT_BINARY_INFO_VERSION_1) copy_binary_info(info->contextBinaryInfoV1);
        else if(info->version==QNN_SYSTEM_CONTEXT_BINARY_INFO_VERSION_2) copy_binary_info(info->contextBinaryInfoV2);
        else if(info->version==QNN_SYSTEM_CONTEXT_BINARY_INFO_VERSION_3) copy_binary_info(info->contextBinaryInfoV3);
        else throw std::runtime_error("binary info version");
        check(b->api.contextCreateFromBinary(b->backend,b->device,nullptr,mapping,length,&context,nullptr),"contextCreateFromBinary");
        check(b->api.graphRetrieve(context,graph_name.c_str(),&graph),"graphRetrieve");
        for(auto &t:inputs) { t.refresh(); in_tensors.push_back(t.tensor); }
        for(auto &t:outputs) { t.refresh(); out_tensors.push_back(t.tensor); }
        std::ostringstream s; s<<std::setprecision(std::numeric_limits<float>::max_digits10);
        s<<"{\"graph\":\""<<graph_name<<"\",\"inputs\":"; append_info(s,inputs); s<<",\"outputs\":"; append_info(s,outputs); s<<"}"; metadata=s.str();
    }
    static void append_info(std::ostringstream &s,const std::vector<Tensor> &tensors) {
        s<<"["; bool first=true;
        for(auto &t:tensors) {
            if(!first)s<<",";first=false;
            auto q=quant(t.tensor);s<<"{\"name\":\""<<t.name<<"\",\"dtype\":"<<"\""<<dtype_name(datatype(t.tensor))<<"\",\"shape\":[";
            for(size_t i=0;i<t.dims.size();i++) { if(i)s<<",";s<<t.dims[i]; }
            s<<"],\"quant_encoding\":"<<q.quantizationEncoding;
            if(q.quantizationEncoding==QNN_QUANTIZATION_ENCODING_SCALE_OFFSET)s<<",\"scale\":"<<q.scaleOffsetEncoding.scale<<",\"offset\":"<<q.scaleOffsetEncoding.offset;
            s<<"}";
        }s<<"]";
    }
    void execute() {
        std::lock_guard<std::mutex> guard(b->execution);
        check(b->api.graphExecute(graph,in_tensors.data(),in_tensors.size(),out_tensors.data(),out_tensors.size(),nullptr,nullptr),"graphExecute");
    }
    ~Model() {
        if(context && b) b->api.contextFree(context,nullptr);
        if(system_context) system_api.systemContextFree(system_context);
        if(system_lib) dlclose(system_lib);
        if(mapping!=MAP_FAILED) munmap(mapping,length);
    }
};
extern "C" {
const char *va_error() { return last_error.c_str(); }
void *va_open(const char *path,const char *backend) {
    try { auto m=std::make_unique<Model>(); m->open(path,backend); return m.release(); }
    catch(const std::exception &e) { last_error=e.what(); return nullptr; }
}
const char *va_info(void *p) { return static_cast<Model*>(p)->metadata.c_str(); }
int va_execute(void *p) {
    try { static_cast<Model*>(p)->execute(); return 0; }
    catch(const std::exception &e) { last_error=e.what(); return -1; }
}
void *va_input(void *p,uint32_t i) { auto m=static_cast<Model*>(p); return i<m->inputs.size()?m->inputs[i].bytes.data():nullptr; }
void *va_output(void *p,uint32_t i) { auto m=static_cast<Model*>(p); return i<m->outputs.size()?m->outputs[i].bytes.data():nullptr; }
void va_close(void *p) { delete static_cast<Model*>(p); }
}
