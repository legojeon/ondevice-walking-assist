// 하드웨어 없이: 추적 번호 유지, 프레임 차이 움직임, CPU 긴급 경고, SLM 입력 JSON
// unit_tests --slm [model.gguf] : 실제 GPU SLM 으로 예시 장면의 응답·지연 확인
#include <cstdio>
#include <cstring>

#include "alert/emergency.hpp"
#include "slm/slm.hpp"
#include "temporal/temporal.hpp"

using namespace rpm;

static int g_pass = 0, g_fail = 0;
#define CHECK(c) do { if (c) ++g_pass; else { ++g_fail; std::printf("FAIL %s:%d %s\n", __FILE__, __LINE__, #c); } } while (0)

static AlignedObject obj(const char* label, int cls, float x0, float x1, float h, float dist, const char* src = "tof") {
    AlignedObject o;
    o.label = label; o.cls = cls; o.score = 0.9f;
    o.box = {x0, 0.9f - h, x1, 0.9f};
    float cx = 0.5f * (x0 + x1);
    o.direction = cx < 1.f / 3 ? "left" : cx > 2.f / 3 ? "right" : "ahead";
    o.distance_m = dist;
    o.dist_source = dist > 0 ? src : "none";
    return o;
}

struct Seq {  // 실제 정렬 스레드와 같은 순서: assign → baseline → annotate → ring
    TemporalConfig cfg;
    SnapshotRing ring;
    Tracker tracker{cfg};
    uint64_t frame = 0;
    TemporalWindow step(int64_t t_ms, std::vector<AlignedObject> objs, float front_m = -1) {
        auto s = std::make_shared<SceneSnapshot>();
        s->frame_id = ++frame;
        s->capture_timestamp_ns = t_ms * 1000000LL;
        s->objects = std::move(objs);
        if (front_m > 0) { s->tof.present = true; s->tof.center_min_m = front_m; }
        tracker.assign(*s);
        SnapshotPtr base = ring.baseline(s->capture_timestamp_ns, cfg);
        annotate_motion(*s, base.get(), cfg);
        SnapshotPtr snap = s;
        ring.push(snap);
        return {frame, base, snap};
    }
};

static void test_tracking_and_motion() {
    Seq q;
    TemporalWindow w;
    // 사람이 3.0 m → 1.9 m 로 다가오며 오른쪽으로 이동, 의자는 그대로
    for (int i = 0; i <= 10; ++i)
        w = q.step(i * 100, {obj("person", 0, 0.40f + 0.02f * i, 0.55f + 0.02f * i, 0.5f, 3.0f - 0.11f * i),
                             obj("chair", 56, 0.05f, 0.20f, 0.2f, 2.5f)});
    const auto& p = w.current->objects[0];
    const auto& c = w.current->objects[1];
    CHECK(p.track_id == 1 && c.track_id == 2);           // 번호 유지
    CHECK(w.previous && w.previous->frame_id == 4);      // 0.7 s 전 기준 프레임
    CHECK(p.approach == Approach::Approaching);
    CHECK(p.lateral == "right");
    CHECK(c.approach == Approach::Steady && c.lateral.empty());

    // 거리 없음: 박스 높이 변화로 판단. 멀어지며 왼쪽으로
    Seq r;
    for (int i = 0; i <= 10; ++i) w = r.step(i * 100, {obj("dog", 16, 0.6f - 0.02f * i, 0.8f - 0.02f * i, 0.5f - 0.02f * i, -1)});
    CHECK(w.current->objects[0].approach == Approach::Receding);
    CHECK(w.current->objects[0].lateral == "left");

    // 거리 출처가 바뀌면(ToF→MiDaS) 거리 차이 대신 박스 높이 사용 → steady
    Seq m;
    for (int i = 0; i <= 10; ++i) w = m.step(i * 100, {obj("person", 0, 0.4f, 0.6f, 0.5f, i < 5 ? 3.0f : 1.5f, i < 5 ? "tof" : "midas")});
    CHECK(w.current->objects[0].approach == Approach::Steady);
}

static void test_emergency() {
    Emergency e;
    Seq q;
    TemporalWindow w;
    for (int i = 0; i <= 10; ++i) w = q.step(i * 100, {obj("chair", 56, 0.05f, 0.2f, 0.3f, 1.2f)});
    // 처음부터 가까이 있던 의자는 첫 프레임 이후 반복 경고 안 함
    CHECK(!e.check(w, 1000000000));
    // 사람이 갑자기 1.0 m 정면에 나타남 → 즉시 경고
    w = q.step(1100, {obj("chair", 56, 0.05f, 0.2f, 0.3f, 1.2f), obj("person", 0, 0.4f, 0.6f, 0.6f, 1.0f)});
    CHECK(w.current->objects[1].approach == Approach::New);
    auto a = e.check(w, 1100000000);
    CHECK(a && a->source == "cpu" && std::strstr(a->message.c_str(), "Person ahead, 1.0 meters"));
    // 쿨다운 안에서 같은 대상 반복 안 함
    w = q.step(1200, {obj("chair", 56, 0.05f, 0.2f, 0.3f, 1.2f), obj("person", 0, 0.4f, 0.6f, 0.6f, 0.9f)});
    CHECK(!e.check(w, 1200000000));

    // 검출 없는 정면 장애물: ToF 중앙이 2.5 m → 0.8 m 로 급감
    Emergency e2;
    Seq t;
    for (int i = 0; i <= 7; ++i) w = t.step(i * 100, {}, 2.5f);
    CHECK(!e2.check(w, 700000000));
    w = t.step(800, {}, 0.8f);
    a = e2.check(w, 800000000);
    CHECK(a && std::strstr(a->message.c_str(), "Obstacle directly ahead, 0.8 meters"));
    // 천천히 가까워져 계속 1 m 안에 머무는 벽은 다시 경고하지 않음
    for (int i = 9; i <= 40; ++i) w = t.step(i * 100, {}, 0.8f);
    CHECK(!e2.check(w, 4000000000LL));
}

static void test_slm_json() {
    SceneSnapshot s;
    s.tof.present = true;
    s.tof.center_min_m = 1.23f;
    auto far = obj("car", 2, 0.7f, 0.9f, 0.3f, -1);
    far.track_id = 9;
    auto near = obj("person", 0, 0.4f, 0.6f, 0.5f, 1.84f);
    near.track_id = 3; near.approach = Approach::Approaching; near.lateral = "left";
    s.objects = {far, near};
    const auto j = slm_scene_json(s);
    CHECK(j == R"({"objects":[{"id":3,"class":"person","dir":"ahead","dist_m":1.8,"motion":"approaching","moving":"left"},{"id":9,"class":"car","dir":"right"}]})");
    CHECK(slm_scene_json(SceneSnapshot{}) == R"({"objects":[]})");
}

static int run_slm(const char* model) {
    SlmConfig c;
    c.model_path = model;
    SlmEngine slm(c);
    const char* scenes[] = {
        R"({"objects":[{"id":3,"class":"person","dir":"ahead","dist_m":1.8,"motion":"approaching"}]})",
        R"({"objects":[{"id":5,"class":"car","dir":"right","dist_m":2.9,"motion":"new","moving":"left"},{"id":2,"class":"bench","dir":"left","dist_m":3.2}]})",
        R"({"objects":[{"id":8,"class":"dog","dir":"left","motion":"receding"},{"id":1,"class":"chair","dir":"right","dist_m":3.4}]})",
        R"({"objects":[{"id":2,"class":"chair","dir":"ahead","dist_m":4.5},{"id":7,"class":"tv","dir":"left","dist_m":3.9}]})",
        R"({"objects":[{"id":3,"class":"person","dir":"ahead","dist_m":1.4,"motion":"approaching","moving":"right"},{"id":4,"class":"person","dir":"left","dist_m":2.6},{"id":6,"class":"bicycle","dir":"right","motion":"new"}]})",
    };
    for (int pass = 0; pass < 2; ++pass)  // 첫 바퀴: 고정 앞부분 KV 생성 포함
        for (const char* s : scenes) {
            auto r = slm.infer(s);
            if (pass) std::printf("%-6s %4.0f ms (prefill %3.0f ms %3d new tok, decode %4.0f ms %2d tok) | %s\n  in: %s\n",
                                  r.text.empty() ? "[none]" : "[say]", r.total_ms, r.prefill_ms, r.prompt_tokens - r.reused_tokens,
                                  r.decode_ms, r.gen_tokens, r.raw.c_str(), s);
        }
    return 0;
}

int main(int argc, char** argv) {
    if (argc > 1 && std::strcmp(argv[1], "--slm") == 0) return run_slm(argc > 2 ? argv[2] : "models/slm/Qwen3-0.6B-Q8_0.gguf");
    test_tracking_and_motion();
    test_emergency();
    test_slm_json();
    std::printf("unit tests: %d passed, %d failed\n", g_pass, g_fail);
    return g_fail ? 1 : 0;
}
