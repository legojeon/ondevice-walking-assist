#pragma once
// SLM: 장면 JSON → 영어 안내 한 문장 (또는 none)
//   gpu/cpu = llama.cpp (Q8_0 GGUF), npu = Qualcomm Genie (QNN HTP context binary, W8A16)
#include <memory>
#include <string>
#include <vector>

#include "scene/scene.hpp"

struct llama_model;
struct llama_context;
struct llama_vocab;

namespace rpm {

struct SlmConfig {
    std::string model_path;
    std::string device = "gpu";   // "gpu" = Adreno OpenCL, "cpu" = llama.cpp CPU 백엔드만, "npu" = Genie (HTP)
    std::string npu_bundle;       // device=npu: Genie 번들 폴더 (genie_config.json, tokenizer.json, *.bin)
    int n_gpu_layers = 99;
    int n_ctx = 2048;
    int n_batch = 256;
    int max_new_tokens = 24;
    int threads = 2;
};

struct SlmResult {
    std::string text;    // 안내 문장. SLM 이 none 이라고 답하면 ""
    std::string raw;     // 생성 원문
    int prompt_tokens = 0, reused_tokens = 0, gen_tokens = 0;
    double prefill_ms = 0, decode_ms = 0, total_ms = 0;
};

// SLM 입력: {"objects":[{"id":3,"class":"person","dir":"ahead","dist_m":1.8,"motion":"approaching","moving":"left"}]}
// 객체는 가까운 순 (거리 모름은 뒤). 값이 없는 필드와 motion=steady/unknown 은 넣지 않는다.
std::string slm_scene_json(const SceneSnapshot& s);

class SlmEngine {
public:
    explicit SlmEngine(const SlmConfig& cfg);
    ~SlmEngine();
    SlmEngine(const SlmEngine&) = delete;
    SlmEngine& operator=(const SlmEngine&) = delete;
    SlmResult infer(const std::string& scene_json);
    const std::string& device_desc() const { return device_desc_; }
private:
    struct GenieState;
    std::vector<int> tokenize(const std::string& s, bool special);
    void init_genie();
    SlmResult infer_genie(const std::string& scene_json);
    SlmConfig cfg_;
    std::unique_ptr<GenieState> genie_;
    llama_model* model_ = nullptr;
    llama_context* ctx_ = nullptr;
    const llama_vocab* vocab_ = nullptr;
    std::vector<int> kv_tokens_;   // KV 에 들어 있는 토큰 (앞부분 재사용 판단)
    std::string device_desc_;
};

}  // namespace rpm
