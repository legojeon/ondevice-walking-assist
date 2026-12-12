#include "slm/slm.hpp"

#include <Genie/GenieDialog.h>
#include <Genie/GenieTokenizer.h>
#include <ggml-backend.h>
#include <llama.h>
#include <nlohmann/json.hpp>

#include <algorithm>
#include <cctype>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <filesystem>
#include <fstream>
#include <mutex>
#include <stdexcept>

#include "common/clock.hpp"

namespace rpm {

namespace {
std::mutex g_log_mu;
std::string* g_log_sink = nullptr;
void llama_log_cb(ggml_log_level, const char* text, void*) {
    std::lock_guard<std::mutex> lk(g_log_mu);
    if (g_log_sink && text && (std::strstr(text, "using device") || std::strstr(text, "offloaded")))
        g_log_sink->append(text);
}

// 판단은 SLM 이 한다. 프롬프트는 입력 필드의 뜻과 출력 형식만 알려준다.
constexpr const char* kSystem =
    "You guide a blind pedestrian. Input JSON objects: id = track number, class, dir = left/ahead/right, dist_m = meters (absent if unknown), "
    "motion = new (just appeared) / approaching / receding (absent if not moving toward or away), moving = sideways direction. "
    "Reply with one short English sentence (under 12 words) about what matters most for walking safely: "
    "close, approaching or new objects first, especially ahead. Use only given numbers. "
    "If nothing needs attention, reply exactly: none";

// 고정 예시 (항상 같은 앞부분이라 KV 재사용됨)
constexpr const char* kShots[][2] = {
    {R"({"objects":[{"id":4,"class":"person","dir":"ahead","dist_m":1.6,"motion":"approaching"},{"id":2,"class":"chair","dir":"left","dist_m":3.0}]})",
     "Person ahead, 1.6 meters, coming toward you."},
    {R"({"objects":[{"id":7,"class":"bicycle","dir":"right","motion":"new","moving":"left"}]})",
     "Bicycle appeared on your right, moving left."},
    {R"({"objects":[{"id":2,"class":"bench","dir":"left","dist_m":3.2},{"id":5,"class":"car","dir":"right","dist_m":2.9,"motion":"new","moving":"left"}]})",
     "Car appeared on your right, 2.9 meters, moving left."},
    {R"({"objects":[{"id":3,"class":"chair","dir":"left","dist_m":2.5}]})", "Chair on your left, 2.5 meters."},
    {R"({"objects":[{"id":1,"class":"potted plant","dir":"left","dist_m":4.2}]})", "none"},
};

// llama.cpp 가 Qwen3 GGUF 에 적용하는 것과 같은 ChatML (Genie 는 템플릿을 적용하지 않으므로 직접 만든다)
std::string chatml_prompt(const std::string& scene_json) {
    std::string p = std::string("<|im_start|>system\n") + kSystem + "<|im_end|>\n";
    for (const auto& shot : kShots)
        p += std::string("<|im_start|>user\n") + shot[0] + "<|im_end|>\n<|im_start|>assistant\n" + shot[1] + "<|im_end|>\n";
    return p + "<|im_start|>user\n" + scene_json + "<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n";
}

bool is_none(const std::string& s) {
    std::string a;
    for (char c : s) if (std::isalpha(static_cast<unsigned char>(c))) a += char(std::tolower(static_cast<unsigned char>(c)));
    return a.empty() || a == "none";
}
}  // namespace

std::string slm_scene_json(const SceneSnapshot& s) {
    std::vector<const AlignedObject*> objs;
    for (const auto& o : s.objects) objs.push_back(&o);
    std::stable_sort(objs.begin(), objs.end(), [](auto a, auto b) {
        return (a->distance_m > 0 ? a->distance_m : 1e9f) < (b->distance_m > 0 ? b->distance_m : 1e9f);
    });
    char num[32];
    std::string j = "{";
    j += "\"objects\":[";
    for (size_t i = 0; i < objs.size(); ++i) {
        const auto& o = *objs[i];
        j += (i ? ",{" : "{") + std::string("\"id\":") + std::to_string(o.track_id) + ",\"class\":\"" + o.label + "\",\"dir\":\"" +
             o.direction + "\"";
        if (o.distance_m > 0) { snprintf(num, sizeof num, "%.1f", o.distance_m); j += std::string(",\"dist_m\":") + num; }
        if (o.approach != Approach::Unknown && o.approach != Approach::Steady) j += std::string(",\"motion\":\"") + to_string(o.approach) + "\"";
        if (!o.lateral.empty()) j += ",\"moving\":\"" + o.lateral + "\"";
        j += "}";
    }
    return j + "]}";
}

struct SlmEngine::GenieState {
    GenieDialogConfig_Handle_t config = nullptr;
    GenieDialog_Handle_t dialog = nullptr;
    GenieTokenizer_Handle_t tokenizer = nullptr;
};

namespace {
void genie_alloc(size_t n, const char** p) { *p = static_cast<const char*>(std::malloc(n)); }
void genie_check(Genie_Status_t st, const char* what) {
    if (st != GENIE_STATUS_SUCCESS) throw std::runtime_error(std::string("Genie ") + what + " failed: status " + std::to_string(st));
}
struct GenieQuery {
    std::string text;
    int64_t first_ns = 0;
};
void genie_cb(const char* resp, const GenieDialog_SentenceCode_t, const void* ud) {
    auto* q = static_cast<GenieQuery*>(const_cast<void*>(ud));
    if (resp && *resp) {
        if (!q->first_ns) q->first_ns = now_ns();  // 첫 토큰 = prefill(AR-N) 끝
        q->text += resp;
    }
}
}  // namespace

void SlmEngine::init_genie() {
    namespace fs = std::filesystem;
    const fs::path dir = fs::absolute(cfg_.npu_bundle);
    std::ifstream f(dir / "genie_config.json");
    if (!f) throw std::runtime_error("SLM npu bundle not found: " + (dir / "genie_config.json").string());
    nlohmann::json j = nlohmann::json::parse(f);
    // 설정 안의 상대 경로는 번들 폴더 기준 → 절대 경로로 (파이프라인의 작업 폴더와 무관하게)
    auto abs = [&](nlohmann::json& v) { if (fs::path(v.get<std::string>()).is_relative()) v = (dir / v.get<std::string>()).string(); };
    auto& dlg = j["dialog"];
    abs(dlg["tokenizer"]["path"]);
    auto& eng = dlg["engine"];
    if (eng["backend"].contains("extensions")) abs(eng["backend"]["extensions"]);
    for (auto& b : eng["model"]["binary"]["ctx-bins"]) abs(b);
    const int ctx = dlg["context"].value("size", 0);
    genie_ = std::make_unique<GenieState>();
    genie_check(GenieDialogConfig_createFromJson(j.dump().c_str(), &genie_->config), "config");
    genie_check(GenieDialog_create(genie_->config, &genie_->dialog), "dialog create");
    genie_check(GenieDialog_setMaxNumTokens(genie_->dialog, uint32_t(cfg_.max_new_tokens)), "setMaxNumTokens");
    genie_check(GenieDialog_getTokenizer(genie_->dialog, &genie_->tokenizer), "getTokenizer");
    cfg_.n_ctx = ctx;
    device_desc_ = "Genie QnnHtp, " + dir.filename().string() + ", ctx " + std::to_string(ctx);
}

SlmResult SlmEngine::infer_genie(const std::string& scene_json) {
    SlmResult r;
    const int64_t t_start = now_ns();
    const std::string prompt = chatml_prompt(scene_json);
    const int32_t* ids = nullptr;
    uint32_t n = 0;
    genie_check(GenieTokenizer_encode(genie_->tokenizer, prompt.c_str(), genie_alloc, &ids, &n), "encode");
    const std::vector<int> tok(ids, ids + n);
    std::free(const_cast<int32_t*>(ids));
    r.prompt_tokens = int(tok.size());
    if (tok.size() + size_t(cfg_.max_new_tokens) > size_t(cfg_.n_ctx)) throw std::runtime_error("SLM prompt exceeds context");
    // REWIND: KV 에 남은 직전 토큰(프롬프트 + 생성)과 앞부분이 같은 만큼 재사용하고 나머지만 prefill (llama 경로와 같은 방식)
    size_t keep = 0;
    while (keep < kv_tokens_.size() && keep + 1 < tok.size() && kv_tokens_[keep] == tok[keep]) ++keep;
    r.reused_tokens = int(keep);
    GenieQuery q;
    const Genie_Status_t st = GenieDialog_query(genie_->dialog, prompt.c_str(),
                                                kv_tokens_.empty() ? GENIE_DIALOG_SENTENCE_COMPLETE : GENIE_DIALOG_SENTENCE_REWIND,
                                                genie_cb, &q);
    const int64_t t_end = now_ns();
    if (st != GENIE_STATUS_SUCCESS) {
        GenieDialog_reset(genie_->dialog);
        kv_tokens_.clear();
        throw std::runtime_error("Genie query failed: status " + std::to_string(st));
    }
    r.prefill_ms = ms((q.first_ns ? q.first_ns : t_end) - t_start);
    r.decode_ms = q.first_ns ? ms(t_end - q.first_ns) : 0;
    kv_tokens_ = tok;
    if (!q.text.empty()) {
        genie_check(GenieTokenizer_encode(genie_->tokenizer, q.text.c_str(), genie_alloc, &ids, &n), "encode");
        kv_tokens_.insert(kv_tokens_.end(), ids, ids + n);
        r.gen_tokens = int(n);
        std::free(const_cast<int32_t*>(ids));
    }
    r.raw = q.text;
    bool complete = r.gen_tokens < cfg_.max_new_tokens;
    if (const auto nl = r.raw.find('\n'); nl != std::string::npos) { r.raw.resize(nl); complete = true; }
    if (!complete) {  // 토큰 한도에서 잘림: 끝난 문장까지만
        const auto last = r.raw.find_last_of(".!?");
        if (last != std::string::npos) r.raw.resize(last + 1);
    }
    const auto a = r.raw.find_first_not_of(" \t"), z = r.raw.find_last_not_of(" \t");
    r.raw = a == std::string::npos ? "" : r.raw.substr(a, z - a + 1);
    if (!is_none(r.raw)) r.text = r.raw;
    r.total_ms = ms(now_ns() - t_start);
    return r;
}

SlmEngine::SlmEngine(const SlmConfig& cfg) : cfg_(cfg) {
    if (cfg_.device == "npu") {
        init_genie();
        return;
    }
    { std::lock_guard<std::mutex> lk(g_log_mu); g_log_sink = &device_desc_; }
    llama_log_set(llama_log_cb, nullptr);
    ggml_backend_load_all();
    llama_backend_init();
    if (cfg_.device != "gpu" && cfg_.device != "cpu")
        throw std::invalid_argument("slm.device must be gpu, cpu or npu: " + cfg_.device);
    const bool cpu = cfg_.device == "cpu";
    ggml_backend_dev_t cpu_only[2] = {ggml_backend_dev_by_type(GGML_BACKEND_DEVICE_TYPE_CPU), nullptr};
    auto mp = llama_model_default_params();
    mp.n_gpu_layers = cpu ? 0 : cfg_.n_gpu_layers;
    if (cpu) mp.devices = cpu_only;  // OpenCL 장치를 아예 쓰지 않음
    model_ = llama_model_load_from_file(cfg_.model_path.c_str(), mp);
    if (!model_) throw std::runtime_error("SLM model load failed: " + cfg_.model_path);
    auto cp = llama_context_default_params();
    cp.n_ctx = uint32_t(cfg_.n_ctx);
    cp.n_batch = cp.n_ubatch = uint32_t(cfg_.n_batch);
    cp.n_threads = cp.n_threads_batch = cfg_.threads;
    if (cpu) cp.op_offload = false;  // 큰 배치 연산을 GPU 로 넘기지 않음
    ctx_ = llama_init_from_model(model_, cp);
    if (!ctx_) throw std::runtime_error("SLM context init failed");
    vocab_ = llama_model_get_vocab(model_);
    std::lock_guard<std::mutex> lk(g_log_mu);
    g_log_sink = nullptr;
}

SlmEngine::~SlmEngine() {
    if (genie_) {
        if (genie_->dialog) GenieDialog_free(genie_->dialog);
        if (genie_->config) GenieDialogConfig_free(genie_->config);
        return;
    }
    if (ctx_) llama_free(ctx_);
    if (model_) llama_model_free(model_);
    llama_backend_free();
}

std::vector<int> SlmEngine::tokenize(const std::string& s, bool special) {
    int n = -llama_tokenize(vocab_, s.c_str(), int32_t(s.size()), nullptr, 0, special, special);
    std::vector<llama_token> t(size_t(std::max(n, 0)));
    if (n > 0 && llama_tokenize(vocab_, s.c_str(), int32_t(s.size()), t.data(), n, special, special) < 0) t.clear();
    return std::vector<int>(t.begin(), t.end());
}

SlmResult SlmEngine::infer(const std::string& scene_json) {
    if (genie_) return infer_genie(scene_json);
    SlmResult r;
    const int64_t t_start = now_ns();
    std::vector<llama_chat_message> msgs = {{"system", kSystem}};
    for (const auto& shot : kShots) { msgs.push_back({"user", shot[0]}); msgs.push_back({"assistant", shot[1]}); }
    msgs.push_back({"user", scene_json.c_str()});
    const char* tmpl = llama_model_chat_template(model_, nullptr);
    std::vector<char> buf(8192);
    int n = llama_chat_apply_template(tmpl, msgs.data(), msgs.size(), true, buf.data(), int32_t(buf.size()));
    if (n > int(buf.size())) { buf.resize(size_t(n)); n = llama_chat_apply_template(tmpl, msgs.data(), msgs.size(), true, buf.data(), n); }
    const std::vector<int> tok = tokenize(std::string(buf.data(), size_t(n)) + "<think>\n\n</think>\n\n", true);  // Qwen3 non-thinking
    r.prompt_tokens = int(tok.size());
    if (tok.size() + size_t(cfg_.max_new_tokens) > llama_n_ctx(ctx_)) throw std::runtime_error("SLM prompt exceeds context");

    // 직전 호출과 같은 앞부분(시스템 프롬프트·예시)은 KV 를 그대로 쓰고 나머지만 prefill
    llama_memory_t mem = llama_get_memory(ctx_);
    size_t keep = 0;
    while (keep < kv_tokens_.size() && keep + 1 < tok.size() && kv_tokens_[keep] == tok[keep]) ++keep;
    if (keep == 0) llama_memory_clear(mem, true);
    else llama_memory_seq_rm(mem, 0, llama_pos(keep), -1);
    kv_tokens_.resize(keep);
    r.reused_tokens = int(keep);

    llama_batch_ext* b = llama_batch_ext_init(ctx_);
    auto feed = [&](const std::vector<int>& t, size_t from) {  // 마지막 토큰 logits 출력
        for (size_t i = from; i < t.size(); i += size_t(cfg_.n_batch)) {
            const size_t cnt = std::min(size_t(cfg_.n_batch), t.size() - i);
            llama_batch_ext_clear(b);
            for (size_t j = 0; j < cnt; ++j) {
                int idx = llama_batch_ext_add_token(b, 0, t[i + j]);
                llama_pos p = llama_pos(kv_tokens_.size());
                llama_batch_ext_set_pos(b, idx, &p);
                kv_tokens_.push_back(t[i + j]);
            }
            if (i + cnt == t.size()) llama_batch_ext_set_output_logits(b, int(cnt) - 1, true);
            if (llama_process(ctx_, LLAMA_PROCESS_TYPE_DECODE, b) != 0) throw std::runtime_error("SLM decode failed");
        }
    };
    try {
        int64_t t0 = now_ns();
        feed(tok, keep);
        llama_synchronize(ctx_);
        r.prefill_ms = ms(now_ns() - t0);
        t0 = now_ns();
        bool complete = false;
        const int n_vocab = llama_vocab_n_tokens(vocab_);
        for (int i = 0; i < cfg_.max_new_tokens && !complete; ++i) {  // greedy
            const float* lg = llama_get_logits_ith(ctx_, -1);
            const int id = int(std::max_element(lg, lg + n_vocab) - lg);
            if (llama_vocab_is_eog(vocab_, id)) { complete = true; break; }
            char piece[256];
            const int len = llama_token_to_piece(vocab_, id, piece, sizeof piece, 0, false);
            if (len <= 0) break;
            std::string p(piece, size_t(len));
            if (const auto nl = p.find('\n'); nl != std::string::npos) { p.resize(nl); complete = true; }
            r.raw += p;
            ++r.gen_tokens;
            if (!complete) feed({id}, 0);
        }
        llama_synchronize(ctx_);
        r.decode_ms = ms(now_ns() - t0);
        if (!complete) {  // 토큰 한도에서 잘림: 끝난 문장까지만
            const auto last = r.raw.find_last_of(".!?");
            if (last != std::string::npos) r.raw.resize(last + 1);
        }
    } catch (...) {
        llama_batch_ext_free(b);
        kv_tokens_.clear();
        throw;
    }
    llama_batch_ext_free(b);
    const auto a = r.raw.find_first_not_of(" \t"), z = r.raw.find_last_not_of(" \t");
    r.raw = a == std::string::npos ? "" : r.raw.substr(a, z - a + 1);
    if (!is_none(r.raw)) r.text = r.raw;
    r.total_ms = ms(now_ns() - t_start);
    return r;
}

}  // namespace rpm
