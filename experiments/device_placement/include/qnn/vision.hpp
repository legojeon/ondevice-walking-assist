#pragma once
// 세 Vision 모델의 전처리(NV12 → 모델 입력 텐서, 중간 버퍼 없음)와 후처리(CPU 요약)
#include <array>
#include <cstdint>
#include <vector>

#include "qnn/qnn_runtime.hpp"
#include "scene/scene.hpp"

namespace rpm {

enum ModelIdx { kFFNet = 0, kYolox = 1, kMidas = 2, kNumModels = 3 };
extern const char* kModelNames[kNumModels];

// AI Hub resize_pad 규칙: 비율 유지, 중앙 정렬, pad 값 0 (정규화 전 픽셀 0)
struct Letterbox {
    int src_w = 0, src_h = 0, dst_w = 0, dst_h = 0;
    float scale = 1;
    int new_w = 0, new_h = 0, left = 0, top = 0;
    static Letterbox make(int sw, int sh, int dw, int dh);
};

struct NV12View {
    const uint8_t* y; const uint8_t* uv; int y_stride, uv_stride, w, h;
};

// 입력 텐서 1개(NHWC, uint8 양자화 또는 float32 0..1)에 대한 전처리 계획: 열/행 매핑 테이블과 양자화 LUT를 미리 계산
class Preprocessor {
public:
    Preprocessor(const TensorSpec& in, int src_w, int src_h);
    // dst: 모델 입력 텐서 메모리 (rpcmem, heap 또는 TFLite 텐서). 반환: 처리 ns
    int64_t run(const NV12View& src, void* dst) const;
    // conventional 경로: 전체 해상도 RGB 중간 버퍼에서 리사이즈·양자화
    int64_t run_rgb(const uint8_t* rgb, uint8_t* dst) const;
    const Letterbox& lb() const { return lb_; }
private:
    Letterbox lb_;
    uint8_t lut_[256];     // 0..255 픽셀 → 양자화 입력값
    uint8_t pad_q_;
    bool float_ = false;   // float32 입력: 값 = pixel / 255
    float flut_[256];
    template <class T> void fill(const NV12View& src, T* dst, const T* lut) const;
    std::vector<int32_t> x0_, y0_;      // 원본 Y 좌표 (bilinear 좌상단)
    std::vector<uint16_t> wx_, wy_;     // 8bit 가중치 (0..256)
};

// conventional 경로의 전체 프레임 색 변환 (NV12 → RGB888, 중간 버퍼). 반환: ns
int64_t nv12_to_rgb(const NV12View& src, uint8_t* rgb);

// ---- 후처리 결과
struct YoloxParams { float score_thr = 0.70f; float nms_iou = 0.45f; int max_det = 32; };
std::vector<Detection> postprocess_yolox(const VisionModel& m, const SharedBuffer* const* outs, const Letterbox& lb,
                                         const YoloxParams& p);

// FFNet: 출력 logits(1x128x256x19) → 영상 영역 argmax 라벨맵 (Cityscapes trainId)
struct LabelMap { int w = 0, h = 0; std::vector<uint8_t> label; };
LabelMap postprocess_ffnet(const VisionModel& m, const SharedBuffer* out, const Letterbox& lb);
SegSummary summarize_seg(const LabelMap& lm);
bool label_walkable(uint8_t l);

// MiDaS: 출력(1x256x256x1) → 영상 영역 상대 역깊이 맵 (float, 클수록 가까움)
struct DepthMap { int w = 0, h = 0; std::vector<float> v; };
DepthMap postprocess_midas(const VisionModel& m, const SharedBuffer* out, const Letterbox& lb);
float depth_box_p90(const DepthMap& d, const std::array<float, 4>& box_norm);
float depth_rect_p50(const DepthMap& d, float x0, float y0, float x1, float y1);  // 정규화 좌표

extern const char* kCoco80[80];

}  // namespace rpm
