#pragma once
// CPU Temporal/Spatial Alignment: NPU 출력 + ToF + 레이더 → SceneSnapshot (객체별 거리 1개)
#include <optional>

#include "qnn/vision.hpp"
#include "scene/scene.hpp"
#include "sensor/tof_ring.hpp"

namespace rpm {

class RadarReceiver;
struct PreviewFrame;

struct ToFRoi {
    float center_x, center_y, width, height;  // fractions of the whole camera image
    int rotate_ccw_deg;
};

struct AlignConfig {
    std::optional<ToFRoi> tof_roi;
    float cam_hfov_deg = 66.f, cam_vfov_deg = 41.f;
    float tof_fov_deg = 60.f;                        // VL53L7CX 60°x60°
    bool tof_flip_x = false, tof_flip_y = false;
    int64_t max_tof_skew_ns = 150000000;
    int min_fit_zones = 12;
    float max_fit_rel_rmse = 0.20f;
    float min_fit_corr = 0.80f;
    float min_fit_x_spread = 0.25f;
    float min_valid_m = 0.02f, max_valid_m = 3.5f;   // VL53L7CX 2 cm ~ 350 cm
};

struct FrameOutputs {  // 한 프레임의 세 모델 후처리 결과
    FrameMetadata meta;
    std::vector<Detection> dets;
    LabelMap seg;
    DepthMap depth;
    bool ok[kNumModels] = {false, false, false};
    StageTimes times;
    std::shared_ptr<PreviewFrame> preview;  // only allocated for an outstanding viewer request
};

// 반환값은 추적·움직임 주석을 단 뒤 SnapshotPtr(const)로 고정한다.
std::shared_ptr<SceneSnapshot> align_and_fuse(const FrameOutputs& fo, const std::optional<sensor::ToFResult>& tof,
                                              const AlignConfig& cfg, RadarReceiver* radar = nullptr);

int tof_roi_cell(int r, int c, const AlignConfig& cfg);
bool tof_zone_to_image(int r, int c, const AlignConfig& cfg, float& x, float& y, float& half_w, float& half_h);
float tof_zone_midas_p50(int zone, const AlignConfig& cfg, const DepthMap& depth);

}  // namespace rpm
