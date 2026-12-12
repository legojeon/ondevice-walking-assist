#pragma once
// Scene 데이터 구조: 정렬·추적·움직임 계산이 끝난 뒤에는 변경하지 않는다 (shared_ptr<const SceneSnapshot>로 공유)
#include <array>
#include <cstdint>
#include <memory>
#include <optional>
#include <string>
#include <vector>

namespace rpm {

struct FrameMetadata {
    uint64_t frame_id = 0;
    int64_t capture_timestamp_ns = 0;   // CLOCK_MONOTONIC
    int64_t receive_timestamp_ns = 0;
    uint32_t width = 0, height = 0;
    uint32_t buffer_slot = 0;
    uint64_t generation = 0;
    bool has_capture_pts = false;
};

struct Detection {
    float x0, y0, x1, y1;  // 카메라 프레임 픽셀 좌표
    float score;
    int cls;               // COCO80
};

struct RadarDepthPoint {
    float u, v;  // normalized camera coordinates
    double z_m;  // depth along the camera optical axis
    bool grid_anchor = false;
};

struct RadarMotion {
    uint32_t track_id;
    std::optional<double> speed_mps;
    std::optional<std::string> lateral_motion;
    std::optional<RadarDepthPoint> depth_point;
    bool nominal_mount = false;
    double skew_ms = 0;
};

// 프레임 차이(기준 프레임 ≈ temporal.baseline_s 전)로 본 객체 움직임
enum class Approach { Unknown, New, Approaching, Receding, Steady };
const char* to_string(Approach a);

struct AlignedObject {
    int local_id = 0;               // 이 Snapshot 안 번호 (= 검출 순서)
    int track_id = -1;              // 프레임 간 유지되는 객체 번호 (Tracker)
    int64_t first_seen_ns = 0;      // 이 track 이 처음 보인 촬영 시각
    std::string label;
    int cls = -1;
    float score = 0;
    std::array<float, 4> box{};     // 정규화 xyxy [0,1]
    std::string direction;          // left / ahead / right
    float rel_inv_depth = -1;       // MiDaS 상대 역깊이 (박스 p90), 없으면 -1
    // 거리: 박스에 걸친 ToF 블록 평균 → 레이더 → MiDaS 환산 순. 없으면 -1
    float distance_m = -1;
    const char* dist_source = "none";
    int tof_zones = 0;
    std::optional<RadarMotion> radar;
    // ---- 움직임 (annotate_motion 이 채움)
    Approach approach = Approach::Unknown;
    std::string lateral;            // left / right (가로 이동 방향), 없으면 ""
    float prev_distance_m = -1;     // 기준 프레임에서의 같은 track 거리
};

struct SegSummary {
    std::array<float, 3> walkable{};
    float center_free_rows = 0;
    std::array<float, 3> obstacle{};
    bool valid = false;
};

struct GridDepthFit {
    double scale = 0, shift = 0;
    int radar_count = 0;
};

struct DepthSummary {
    GridDepthFit grid_fit;
    float scale = 0, shift = 0;       // ToF 피팅: 1/d ≈ scale*x + shift (fit_ok일 때만 사용)
    bool fit_ok = false;
    std::optional<double> preview_scale;  // 웹 표시용 (피팅 실패 시 shift=0 배율)
    int fit_zones = 0;
    float fit_rmse = 0, fit_corr = 0;
    bool valid = false;
};

struct ToFSummary {
    bool present = false;
    uint64_t sample_id = 0;
    int64_t measurement_timestamp_ns = 0;
    int64_t skew_ns = 0;               // measurement - capture
    float center_min_m = -1;           // 중앙 4x4 zone 최소 유효 거리
    int valid_zones = 0;
    float distance_m[64] = {};
    bool valid[64] = {};
};

struct StageTimes {  // 모두 CLOCK_MONOTONIC ns
    int64_t capture = 0, dequeue = 0, preprocess_start = 0, preprocess_end = 0;
    int64_t npu_submit = 0;
    std::array<int64_t, 3> npu_start{}, npu_end{};  // ffnet, yolox, midas
    int64_t npu_all_done = 0, postprocess_end = 0, alignment_end = 0;
    int64_t staging_ns = 0;                          // 카메라 버퍼 복사 (+ 공유 버퍼 미사용 시 프레임 전체 RGB 변환)
    std::array<int64_t, 3> preprocess_ns{};          // 모델별 순수 전처리 시간 (워커 대기 제외)
};

struct SceneSnapshot {
    uint64_t frame_id = 0;
    int64_t capture_timestamp_ns = 0;
    int64_t alignment_complete_ns = 0;
    std::vector<AlignedObject> objects;
    DepthSummary depth;
    ToFSummary tof;
    StageTimes times;
    bool degraded = false;
};
using SnapshotPtr = std::shared_ptr<const SceneSnapshot>;

}  // namespace rpm
