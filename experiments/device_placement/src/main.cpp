// Rubik Pi 3 — NPU 3모델(비동기) + ToF/레이더 정렬 + 객체 추적·움직임 + CPU 긴급 경고 + GPU SLM 안내
// 사용: rpm_pipeline configs/pipeline.json [key=value ...]   (예: run.duration_s=60 visualization.enabled=true)
#include <unistd.h>

#include <atomic>
#include <condition_variable>
#include <csignal>
#include <cstdio>
#include <deque>
#include <fstream>
#include <nlohmann/json.hpp>
#include <thread>

#include "alert/emergency.hpp"
#include "alignment/aligner.hpp"
#include "camera/camera_source.hpp"
#include "common/affinity.hpp"
#include "common/clock.hpp"
#include "profiling/profiler.hpp"
#include "qnn/npu_pipeline.hpp"
#include "radar/radar.hpp"
#include "sensor/tof_worker.hpp"
#include "slm/slm.hpp"
#include "temporal/temporal.hpp"
#include "tflite/tflite_model.hpp"
#include "viewer/preview.hpp"

using namespace rpm;
using json = nlohmann::json;

static std::atomic<bool> g_stop{false};

static json load_config(int argc, char** argv) {
    std::ifstream f(argc > 1 ? argv[1] : "configs/pipeline.json");
    json c = json::parse(f);
    for (int i = 2; i < argc; ++i) {  // dotted override: a.b=value (JSON literal 또는 문자열)
        std::string kv = argv[i];
        auto eq = kv.find('=');
        std::string key = kv.substr(0, eq), val = kv.substr(eq + 1);
        json* node = &c;
        size_t p = 0, d;
        while ((d = key.find('.', p)) != std::string::npos) { node = &(*node)[key.substr(p, d - p)]; p = d + 1; }
        try { (*node)[key.substr(p)] = json::parse(val); } catch (...) { (*node)[key.substr(p)] = val; }
    }
    return c;
}

int main(int argc, char** argv) {
    json C = load_config(argc, argv);
    auto sec = [&](const char* k) { return C.contains(k) && C[k].is_object() ? C[k] : json::object(); };
    std::signal(SIGINT, [](int) { g_stop = true; });
    std::signal(SIGTERM, [](int) { g_stop = true; });
    setvbuf(stdout, nullptr, _IOLBF, 0);
    // stdout 은 [SLM]/[CPU] 출력 전용: 초기화 중 라이브러리(QNN·llama)가 찍는 메시지는 stderr 로
    const int stdout_fd = dup(1);
    dup2(2, 1);
    const std::string out_dir = sec("run").value("out_dir", "results/run");
    if (std::system(("mkdir -p " + out_dir).c_str()) != 0) return 1;
    std::ofstream(out_dir + "/config.json") << C.dump(2);
    Profiler prof(out_dir + "/events.jsonl");
    const double duration_s = sec("run").value("duration_s", 0.0), warmup_s = sec("run").value("warmup_s", 3.0);  // 0 = Ctrl+C 까지

    // ---- 장치 배치: vision = npu(QNN HTP, W8A8) | gpu(TFLite GPU delegate) | cpu(TFLite XNNPACK), slm = gpu | cpu
    const json DV = sec("devices");
    const std::string vision_dev = DV.value("vision", "npu"), slm_dev = DV.value("slm", "gpu");
    std::shared_ptr<QnnBackend> be;
    if (vision_dev == "npu") {
        be = QnnBackend::create();
        if (sec("npu").value("perf_burst", true)) be->set_perf_burst();
    } else if (vision_dev != "gpu" && vision_dev != "cpu") {
        fprintf(stderr, "[init] devices.vision must be npu, gpu or cpu\n");
        return 1;
    }
    TfliteConfig tfc;
    tfc.device = vision_dev;
    tfc.threads = DV.value("tflite_threads", 4);
    tfc.cache_dir = sec("tflite").value("gpu_cache_dir", "");
    if (!tfc.cache_dir.empty() && std::system(("mkdir -p " + tfc.cache_dir).c_str()) != 0) tfc.cache_dir.clear();
    std::vector<std::unique_ptr<VisionModel>> models;
    const bool use_ffnet = sec("npu").value("use_ffnet", false);  // FFNet 분할: 구현은 유지, 기본은 끔
    for (int m = 0; m < kNumModels; ++m) {
        if (m == kFFNet && !use_ffnet) models.push_back(nullptr);
        else if (vision_dev == "npu")
            models.push_back(std::make_unique<QnnModel>(be, C["npu"]["models"][kModelNames[m]].get<std::string>(), kModelNames[m]));
        else
            models.push_back(std::make_unique<TfliteModel>(C["tflite"]["models"][kModelNames[m]].get<std::string>(), kModelNames[m], tfc));
    }

    // ---- 입력·센서
    CameraConfig cc;
    cc.source = sec("input").value("source", "camera");
    cc.file = sec("input").value("file", "");
    cc.width = sec("input").value("width", 1280);
    cc.height = sec("input").value("height", 720);
    cc.fps = sec("input").value("fps", 14);
    cc.loop = sec("input").value("loop", false);
    CameraSource cam(cc);

    std::unique_ptr<RadarReceiver> radar;
    if (cc.source == "camera" && sec("radar").value("enabled", false)) {
        try { radar = std::make_unique<RadarReceiver>(C["radar"].at("demo_dir"), C["radar"].at("config")); }
        catch (const std::exception& e) { fprintf(stderr, "[init] radar unavailable: %s\n", e.what()); }
    }
    std::unique_ptr<sensor::ToFWorker> tof;
    if (sec("tof").value("enabled", true)) {
        sensor::ToFConfig tc;
        tc.accept_status_6_9 = sec("tof").value("accept_status_6_9", false);
        tc.frequency_hz = uint8_t(sec("tof").value("frequency_hz", 10));
        try { tof = std::make_unique<sensor::ToFWorker>(tc); tof->start(); }
        catch (const std::exception& e) { fprintf(stderr, "[init] ToF unavailable: %s\n", e.what()); tof.reset(); }
    }
    const bool slm_on = sec("slm").value("enabled", true);
    std::unique_ptr<PreviewServer> preview;  // --demo: 웹 시각화만 추가 (추론 경로는 동일)
    if (sec("visualization").value("enabled", false)) {
        const json vc = sec("visualization");
        try { preview = std::make_unique<PreviewServer>(vc.value("port", 8991), vc.value("fps", 5), slm_on); }
        catch (const std::exception& e) { fprintf(stderr, "[init] preview unavailable: %s\n", e.what()); }
    }

    // ---- 정렬·시간 설정
    AlignConfig ac;
    const json A = sec("align");
    ac.cam_hfov_deg = A.value("cam_hfov_deg", 66.0f);
    ac.cam_vfov_deg = A.value("cam_vfov_deg", 41.0f);
    ac.tof_fov_deg = A.value("tof_fov_deg", 60.0f);
    ac.max_tof_skew_ns = int64_t(A.value("max_tof_skew_ms", 150.0) * 1e6);
    ac.tof_flip_x = A.value("tof_flip_x", false);
    ac.tof_flip_y = A.value("tof_flip_y", false);
    if (A.contains("tof_roi")) {
        const auto& r = A["tof_roi"];
        ac.tof_roi = ToFRoi{r.at("center_x"), r.at("center_y"), r.at("width"), r.at("height"), r.at("rotate_ccw_deg")};
        if (ac.tof_roi->rotate_ccw_deg % 90) throw std::invalid_argument("align.tof_roi.rotate_ccw_deg must be a multiple of 90");
    }
    TemporalConfig tcfg;
    tcfg.baseline_ns = int64_t(sec("temporal").value("baseline_s", 0.7) * 1e9);
    EmergencyConfig ecfg;
    ecfg.near_m = sec("emergency").value("near_m", ecfg.near_m);
    ecfg.tof_near_m = sec("emergency").value("tof_near_m", ecfg.tof_near_m);
    ecfg.sudden_drop_m = sec("emergency").value("sudden_drop_m", ecfg.sudden_drop_m);
    const int64_t max_scene_age_ns = int64_t(sec("slm").value("max_scene_age_s", 3.0) * 1e9);
    const int64_t repeat_ns = int64_t(sec("slm").value("repeat_s", 3.0) * 1e9);

    SnapshotRing ring;
    Tracker tracker(tcfg);
    Emergency emergency(ecfg);
    LatestOnlyQueue<TemporalWindow> slm_q;
    std::atomic<uint64_t> window_id{0};
    std::atomic<int64_t> last_emergency_capture{0}, measure_start{0};
    uint64_t last_frame = 0;

    auto emit = [&](const Alert& a) {
        const double lat = ms(a.emit_ns - a.capture_ns);
        printf("[%s] %s  (frame %llu, camera→out %.0f ms)\n", a.source == "cpu" ? "CPU" : "SLM", a.message.c_str(),
               (unsigned long long)a.frame_id, lat);
        if (preview) preview->log_alert(a);
        prof.log({{"type", "alert"}, {"source", a.source}, {"message", a.message}, {"frame", a.frame_id}, {"camera_to_out_ms", lat}});
        if (a.capture_ns > measure_start) prof.sample("alert." + a.source + ".camera_to_out_ms", lat);
    };

    // ---- 정렬 스레드: FrameOutputs → Snapshot(추적·움직임) → Ring → 긴급 경고 / Latest-Only → SLM
    auto handle_frame = [&](FrameOutputs&& fo) {
        if (fo.meta.frame_id < last_frame) return;  // 완료 순서 역전
        last_frame = fo.meta.frame_id;
        std::optional<sensor::ToFResult> ts;
        if (tof) ts = tof->nearest(fo.meta.capture_timestamp_ns, ac.max_tof_skew_ns);
        auto s = align_and_fuse(fo, ts, ac, radar.get());
        tracker.assign(*s);
        SnapshotPtr base = ring.baseline(s->capture_timestamp_ns, tcfg);
        annotate_motion(*s, base.get(), tcfg);
        SnapshotPtr snap = std::move(s);  // 이후 불변
        ring.push(snap);
        TemporalWindow w{++window_id, base, snap};
        if (auto a = emergency.check(w, now_ns())) { last_emergency_capture = snap->capture_timestamp_ns; emit(*a); }
        if (slm_on && !snap->objects.empty()) slm_q.publish(w);  // 객체가 없으면 추론 안 함 (ToF 장애물은 CPU 긴급 경로)
        if (fo.preview) preview->publish(*fo.preview, fo.depth, fo.seg, *snap, bool(radar), bool(tof), ac);

        json objs = json::array();
        for (const auto& o : snap->objects)
            objs.push_back({{"id", o.track_id}, {"class", o.label}, {"score", o.score}, {"dir", o.direction}, {"dist_m", o.distance_m},
                            {"src", o.dist_source}, {"tof_zones", o.tof_zones}, {"motion", to_string(o.approach)}, {"moving", o.lateral}});
        const double c2a = ms(snap->alignment_complete_ns - snap->times.capture);
        if (snap->capture_timestamp_ns > measure_start) {  // 장치 비교용: 모델별 실행 시간과 단계별 지연
            const auto& t = snap->times;
            for (int m = 0; m < kNumModels; ++m) {
                if (!fo.ok[m]) continue;
                prof.sample(std::string("model.") + kModelNames[m] + ".preprocess_ms", ms(t.preprocess_ns[size_t(m)]));
                prof.sample(std::string("model.") + kModelNames[m] + ".exec_ms", ms(t.npu_end[m] - t.npu_start[m]));
            }
            prof.sample("frame.wait_and_preprocess_ms", ms(t.preprocess_end - t.preprocess_start));  // 워커 대기 포함
            prof.sample("frame.camera_to_models_done_ms", ms(t.npu_all_done - t.capture));
        }
        prof.log({{"type", "frame"}, {"frame", snap->frame_id}, {"base_frame", base ? (long long)base->frame_id : -1},
                  {"tof", snap->tof.present}, {"front_m", snap->tof.center_min_m}, {"camera_to_alignment_ms", c2a},
                  {"objects", std::move(objs)}});
        if (snap->capture_timestamp_ns > measure_start) prof.sample("frame.camera_to_alignment_ms", c2a);
    };
    // ---- 첫 프레임으로 실제 입력 해상도 확인
    for (int attempt = 1;; ++attempt) {  // cam-server 가 재시작 중이면 잠시 후 다시 시도
        try { cam.start(); break; }
        catch (const std::exception& e) {
            if (attempt == 5 || g_stop) { fprintf(stderr, "[init] %s\n", e.what()); return 1; }
            fprintf(stderr, "[init] camera not ready (attempt %d/5), retrying in 3 s\n", attempt);
            std::this_thread::sleep_for(std::chrono::seconds(3));
        }
    }
    CameraFramePtr first;
    for (int i = 0; i < 10 && !first; ++i) first = cam.pull(2000);
    if (!first) {
        fprintf(stderr, "[init] no camera frame. cam-server 가 죽었는지 확인: journalctl -u cam-server | grep LRME "
                        "(\"Acquire Device failure ... CSLHwLRME\" 이면 재부팅 필요)\n");
        return 1;
    }
    cc.width = int(first->meta.width);
    cc.height = int(first->meta.height);
    first.reset();
    std::mutex aq_mu;
    std::condition_variable aq_cv;
    std::deque<FrameOutputs> aq;
    std::atomic<uint64_t> align_drops{0};
    bool aq_stop = false;
    std::thread align_th([&] {
        for (;;) {
            FrameOutputs fo;
            {
                std::unique_lock<std::mutex> lk(aq_mu);
                aq_cv.wait(lk, [&] { return aq_stop || !aq.empty(); });
                if (aq.empty()) return;
                fo = std::move(aq.front());
                aq.pop_front();
            }
            handle_frame(std::move(fo));
        }
    });
    auto to_align = [&](FrameOutputs&& fo) {
        {
            std::lock_guard<std::mutex> lk(aq_mu);
            if (aq.size() >= 4) { aq.pop_front(); ++align_drops; }
            aq.push_back(std::move(fo));
        }
        aq_cv.notify_one();
    };

    PipelineConfig pc;
    pc.preview = preview.get();
    pc.num_slots = sec("pipeline").value("num_slots", 2);
    pc.shared_buffers = sec("pipeline").value("shared_buffers", true);
    NpuPipeline npu(pc, be, models, cc.width, cc.height, to_align);

    // ---- SLM 워커: 최신 Window 만 처리. 판단·문장은 SLM 이 정하고, 오래된 장면과 같은 문장 반복만 걸러낸다
    std::unique_ptr<SlmEngine> slm;
    std::thread slm_th;
    if (slm_on) {
        SlmConfig sc;
        sc.model_path = sec("slm").value("model", "models/slm/Qwen3-0.6B-Q8_0.gguf");
        sc.max_new_tokens = sec("slm").value("max_new_tokens", 24);
        sc.device = slm_dev;
        if (slm_dev == "cpu") sc.threads = DV.value("slm_cpu_threads", 4);
        sc.npu_bundle = sec("slm").value("npu_bundle", "models/slm_npu/qwen3-0.6b");  // slm=npu: Genie 번들
        slm = std::make_unique<SlmEngine>(sc);
        const auto warm = slm->infer(R"({"objects":[{"id":0,"class":"chair","dir":"left"}]})");  // 고정 앞부분 KV 미리 채움
        fprintf(stderr, "[init] SLM ready on %s (warm-up prefill %.0f ms, %d tokens)\n", slm->device_desc().empty() ? slm_dev.c_str() : slm->device_desc().c_str(), warm.prefill_ms, warm.prompt_tokens);
        slm_th = std::thread([&] {
            std::string last_text;
            int64_t last_text_ns = 0;
            while (auto w = slm_q.wait_and_take_latest()) {
                const auto& s = *w->current;
                const std::string input = slm_scene_json(s);
                SlmResult r;
                try { r = slm->infer(input); }
                catch (const std::exception& e) { fprintf(stderr, "[slm] %s\n", e.what()); continue; }
                const int64_t end = now_ns();
                std::string decision = "silent";
                if (!r.text.empty()) {
                    if (end - s.capture_timestamp_ns > max_scene_age_ns) decision = "stale";
                    else if (s.capture_timestamp_ns < last_emergency_capture) decision = "superseded_by_cpu";
                    else if (r.text == last_text && end - last_text_ns < repeat_ns) decision = "repeat";
                    else decision = "emitted";
                }
                if (decision == "emitted") {
                    last_text = r.text;
                    last_text_ns = end;
                    if (preview) preview->set_slm_answer(s.frame_id, r.text);
                    emit({"slm", r.text, s.frame_id, s.capture_timestamp_ns, end});
                }
                prof.log({{"type", "slm"}, {"frame", s.frame_id}, {"input", input}, {"raw", r.raw}, {"decision", decision},
                          {"prompt_tokens", r.prompt_tokens}, {"reused_tokens", r.reused_tokens}, {"gen_tokens", r.gen_tokens},
                          {"prefill_ms", r.prefill_ms}, {"decode_ms", r.decode_ms}, {"total_ms", r.total_ms},
                          {"camera_to_end_ms", ms(end - s.capture_timestamp_ns)}});
                if (s.capture_timestamp_ns > measure_start) {
                    prof.sample("slm.prefill_ms", r.prefill_ms);
                    prof.sample("slm.decode_ms", r.decode_ms);
                    prof.sample("slm.total_ms", r.total_ms);
                    prof.sample("slm.camera_to_end_ms", ms(end - s.capture_timestamp_ns));
                }
            }
        });
    }

    // ---- 실행: 카메라 루프를 big core 에 고정
    pin_current_thread({4, 5, 6, 7});
    const int64_t t_begin = now_ns();
    measure_start = t_begin + int64_t(warmup_s * 1e9);
    fflush(stdout);
    dup2(stdout_fd, 1);
    close(stdout_fd);
    npu.start();
    fprintf(stderr, "[init] devices: vision=%s, slm=%s\n", vision_dev.c_str(), slm_on ? slm_dev.c_str() : "off");
    fprintf(stderr, "[init] running %s %dx%d, ToF=%s, radar=%s, SLM=%s, demo=%s%s\n", cc.source.c_str(), cc.width, cc.height,
            tof ? "on" : "off", radar ? "on" : "off", slm_on ? "on" : "off", preview ? "on" : "off",
            duration_s > 0 ? "" : " (Ctrl+C to stop)");
    uint64_t frames = 0;
    while (!g_stop && (duration_s <= 0 || ms(now_ns() - t_begin) < duration_s * 1000)) {
        CameraFramePtr f = cam.pull(1000);
        if (!f) { if (cam.eos()) break; continue; }
        if (f->meta.capture_timestamp_ns > measure_start) ++frames;
        npu.offer(std::move(f));
    }
    const int64_t t_end = now_ns();
    fprintf(stderr, "[stop] npu\n");
    npu.stop();  // 슬롯이 잡고 있던 카메라 버퍼를 먼저 반환해야 cam-server 가 정상 종료된다
    fprintf(stderr, "[stop] camera\n");
    cam.stop();
    fprintf(stderr, "[stop] align/slm\n");
    { std::lock_guard<std::mutex> lk(aq_mu); aq_stop = true; }
    aq_cv.notify_all();
    align_th.join();
    fprintf(stderr, "[stop] slm queue\n");
    slm_q.shutdown();
    fprintf(stderr, "[stop] slm thread\n");
    if (slm_th.joinable()) slm_th.join();
    fprintf(stderr, "[stop] tof\n");
    if (tof) tof->stop();
    fprintf(stderr, "[stop] summary\n");

    // ---- 요약
    const double meas_s = std::max(1e-3, ms(t_end - measure_start) / 1000.0);
    json S = prof.summary();
    auto count = [&](const char* k) { return S.contains(k) ? S[k]["n"].get<double>() : 0.0; };
    const auto& st = npu.stats();
    json R = {{"config", C}, {"devices", {{"vision", vision_dev}, {"slm", slm_on ? slm_dev : "off"}}}, {"measure_seconds", meas_s}, {"camera_fps", frames / meas_s},
              {"aligned_fps", count("frame.camera_to_alignment_ms") / meas_s}, {"slm_calls_per_s", count("slm.total_ms") / meas_s},
              {"pipeline", {{"offered", st.offered.load()}, {"completed", st.completed.load()},
                            {"dropped", st.dropped_replaced.load() + st.dropped_busy.load()}, {"align_queue_drops", align_drops.load()}}},
              {"latest_only", {{"published", slm_q.published()}, {"replaced", slm_q.replaced()}}},
              {"metrics", S}};
    if (tof) { auto t = tof->stats(); R["tof"] = {{"samples", t.samples}, {"rate_hz", t.sample_rate_hz}, {"errors", t.read_errors}}; }
    std::ofstream(out_dir + "/summary.json") << R.dump(2);
    fprintf(stderr, "[done] %.1fs, camera %.1f fps, aligned %.1f fps, SLM %.2f calls/s → %s/summary.json\n", meas_s,
            R["camera_fps"].get<double>(), R["aligned_fps"].get<double>(), R["slm_calls_per_s"].get<double>(), out_dir.c_str());
    return 0;
}
