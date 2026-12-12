#include "qnn/vision.hpp"

#include <algorithm>
#include <cmath>
#include <cstring>

#include "common/clock.hpp"

namespace rpm {

const char* kModelNames[kNumModels] = {"ffnet", "yolox", "midas"};

const char* kCoco80[80] = {
    "person", "bicycle", "car", "motorcycle", "airplane", "bus", "train", "truck", "boat", "traffic light",
    "fire hydrant", "stop sign", "parking meter", "bench", "bird", "cat", "dog", "horse", "sheep", "cow",
    "elephant", "bear", "zebra", "giraffe", "backpack", "umbrella", "handbag", "tie", "suitcase", "frisbee",
    "skis", "snowboard", "sports ball", "kite", "baseball bat", "baseball glove", "skateboard", "surfboard", "tennis racket", "bottle",
    "wine glass", "cup", "fork", "knife", "spoon", "bowl", "banana", "apple", "sandwich", "orange",
    "broccoli", "carrot", "hot dog", "pizza", "donut", "cake", "chair", "couch", "potted plant", "bed",
    "dining table", "toilet", "tv", "laptop", "mouse", "remote", "keyboard", "cell phone", "microwave", "oven",
    "toaster", "sink", "refrigerator", "book", "clock", "vase", "scissors", "teddy bear", "hair drier", "toothbrush"};

Letterbox Letterbox::make(int sw, int sh, int dw, int dh) {
    Letterbox l;
    l.src_w = sw; l.src_h = sh; l.dst_w = dw; l.dst_h = dh;
    l.scale = std::min(float(dw) / sw, float(dh) / sh);
    l.new_w = int(sw * l.scale);   // floor (AI Hub)
    l.new_h = int(sh * l.scale);
    l.left = (dw - l.new_w) / 2;
    l.top = (dh - l.new_h) / 2;
    return l;
}

Preprocessor::Preprocessor(const TensorSpec& in, int src_w, int src_h) {
    if (in.dims.size() != 4 || in.dims[3] != 3) throw std::runtime_error("preprocess expects NHWC RGB input: " + in.name);
    lb_ = Letterbox::make(src_w, src_h, int(in.dims[2]), int(in.dims[1]));
    // real = (q + offset) * scale  ⇔  q = round(real/scale) - offset,  real = pixel/255
    for (int p = 0; p < 256; ++p) {
        long q = std::lround(p / 255.0 / in.scale) - in.offset;
        lut_[p] = uint8_t(std::clamp(q, 0L, 255L));
    }
    pad_q_ = lut_[0];
    x0_.resize(size_t(lb_.new_w)); wx_.resize(size_t(lb_.new_w));
    y0_.resize(size_t(lb_.new_h)); wy_.resize(size_t(lb_.new_h));
    auto map = [](int i, float scale, int src, int32_t& p0, uint16_t& w) {
        float s = (i + 0.5f) / scale - 0.5f;   // half-pixel center (cv2/PIL bilinear 와 같은 정렬)
        s = std::clamp(s, 0.f, float(src - 1));
        int a = std::min(int(s), src - 2);
        p0 = a;
        w = uint16_t(std::lround((s - a) * 256));
    };
    for (int x = 0; x < lb_.new_w; ++x) map(x, lb_.scale, src_w, x0_[size_t(x)], wx_[size_t(x)]);
    for (int y = 0; y < lb_.new_h; ++y) map(y, lb_.scale, src_h, y0_[size_t(y)], wy_[size_t(y)]);
}

static inline uint8_t clamp8(int v) { return uint8_t(v < 0 ? 0 : v > 255 ? 255 : v); }

int64_t Preprocessor::run(const NV12View& s, uint8_t* dst) const {
    int64_t t0 = now_ns();
    const int W = lb_.dst_w, H = lb_.dst_h;
    // padding 영역 (top/bottom 행, left/right 열)
    const size_t row_bytes = size_t(W) * 3;
    for (int y = 0; y < lb_.top; ++y) std::memset(dst + size_t(y) * row_bytes, pad_q_, row_bytes);
    for (int y = lb_.top + lb_.new_h; y < H; ++y) std::memset(dst + size_t(y) * row_bytes, pad_q_, row_bytes);
    for (int yy = 0; yy < lb_.new_h; ++yy) {
        uint8_t* row = dst + size_t(yy + lb_.top) * row_bytes;
        if (lb_.left > 0) {
            std::memset(row, pad_q_, size_t(lb_.left) * 3);
            std::memset(row + size_t(lb_.left + lb_.new_w) * 3, pad_q_, size_t(W - lb_.left - lb_.new_w) * 3);
        }
        const int sy = y0_[size_t(yy)];
        const int wy = wy_[size_t(yy)];
        const uint8_t* r0 = s.y + size_t(sy) * size_t(s.y_stride);
        const uint8_t* r1 = r0 + s.y_stride;
        const uint8_t* uvr = s.uv + size_t((sy + (wy >= 128)) >> 1) * size_t(s.uv_stride);
        uint8_t* o = row + size_t(lb_.left) * 3;
        for (int xx = 0; xx < lb_.new_w; ++xx) {
            const int sx = x0_[size_t(xx)];
            const int wx = wx_[size_t(xx)];
            // Y bilinear (8.8 fixed)
            int top = r0[sx] * (256 - wx) + r0[sx + 1] * wx;
            int bot = r1[sx] * (256 - wx) + r1[sx + 1] * wx;
            int Y = (top * (256 - wy) + bot * wy + (1 << 15)) >> 16;
            // UV nearest (4:2:0)
            int cxp = ((sx + (wx >= 128)) >> 1) << 1;
            int U = uvr[cxp] - 128, V = uvr[cxp + 1] - 128;
            // BT.601 limited range → RGB (정수 근사)
            int c = (Y - 16) * 298;
            int R = (c + 409 * V + 128) >> 8;
            int G = (c - 100 * U - 208 * V + 128) >> 8;
            int B = (c + 516 * U + 128) >> 8;
            o[0] = lut_[clamp8(R)];
            o[1] = lut_[clamp8(G)];
            o[2] = lut_[clamp8(B)];
            o += 3;
        }
    }
    return now_ns() - t0;
}

int64_t nv12_to_rgb(const NV12View& s, uint8_t* rgb) {
    int64_t t0 = now_ns();
    for (int y = 0; y < s.h; ++y) {
        const uint8_t* yr = s.y + size_t(y) * size_t(s.y_stride);
        const uint8_t* uvr = s.uv + size_t(y >> 1) * size_t(s.uv_stride);
        uint8_t* o = rgb + size_t(y) * size_t(s.w) * 3;
        for (int x = 0; x < s.w; ++x) {
            int U = uvr[x & ~1] - 128, V = uvr[(x & ~1) + 1] - 128, c = (yr[x] - 16) * 298;
            o[0] = clamp8((c + 409 * V + 128) >> 8);
            o[1] = clamp8((c - 100 * U - 208 * V + 128) >> 8);
            o[2] = clamp8((c + 516 * U + 128) >> 8);
            o += 3;
        }
    }
    return now_ns() - t0;
}

int64_t Preprocessor::run_rgb(const uint8_t* rgb, uint8_t* dst) const {
    int64_t t0 = now_ns();
    const int W = lb_.dst_w, H = lb_.dst_h, sw = lb_.src_w;
    const size_t row_bytes = size_t(W) * 3;
    std::memset(dst, pad_q_, size_t(H) * row_bytes);
    for (int yy = 0; yy < lb_.new_h; ++yy) {
        const int sy = y0_[size_t(yy)], wy = wy_[size_t(yy)];
        const uint8_t* r0 = rgb + size_t(sy) * size_t(sw) * 3;
        const uint8_t* r1 = r0 + size_t(sw) * 3;
        uint8_t* o = dst + size_t(yy + lb_.top) * row_bytes + size_t(lb_.left) * 3;
        for (int xx = 0; xx < lb_.new_w; ++xx) {
            const int sx = x0_[size_t(xx)] * 3, wx = wx_[size_t(xx)];
            for (int c = 0; c < 3; ++c) {
                int top = r0[sx + c] * (256 - wx) + r0[sx + 3 + c] * wx;
                int bot = r1[sx + c] * (256 - wx) + r1[sx + 3 + c] * wx;
                o[c] = lut_[(top * (256 - wy) + bot * wy + (1 << 15)) >> 16];
            }
            o += 3;
        }
    }
    return now_ns() - t0;
}

// ------------------------------------------------------------- YOLOX
std::vector<Detection> postprocess_yolox(const QnnModel& m, const SharedBuffer* const* outs, const Letterbox& lb,
                                         const YoloxParams& p) {
    // AI Hub YOLOX 출력: boxes[1,N,4] xyxy(입력 픽셀), scores[1,N], class_idx[1,N]
    const auto& sb = m.outputs()[0];
    const auto& ss = m.outputs()[1];
    const uint8_t* bq = outs[0]->as<uint8_t>();
    const uint8_t* sq = outs[1]->as<uint8_t>();
    const uint8_t* cq = outs[2]->as<uint8_t>();
    const size_t n = ss.bytes;
    std::vector<Detection> cand;
    for (size_t i = 0; i < n; ++i) {
        const float score = (float(sq[i]) + ss.offset) * ss.scale;
        if (score <= p.score_thr) continue;
        Detection d;
        float v[4];
        for (int k = 0; k < 4; ++k) v[k] = (float(bq[i * 4 + size_t(k)]) + sb.offset) * sb.scale;
        d.x0 = (v[0] - lb.left) / lb.scale; d.y0 = (v[1] - lb.top) / lb.scale;
        d.x1 = (v[2] - lb.left) / lb.scale; d.y1 = (v[3] - lb.top) / lb.scale;
        d.x0 = std::clamp(d.x0, 0.f, float(lb.src_w)); d.x1 = std::clamp(d.x1, 0.f, float(lb.src_w));
        d.y0 = std::clamp(d.y0, 0.f, float(lb.src_h)); d.y1 = std::clamp(d.y1, 0.f, float(lb.src_h));
        if (d.x1 - d.x0 < 2 || d.y1 - d.y0 < 2) continue;
        d.score = score;
        d.cls = cq[i];
        cand.push_back(d);
    }
    std::sort(cand.begin(), cand.end(), [](const Detection& a, const Detection& b) { return a.score > b.score; });
    std::vector<Detection> keep;
    for (auto& c : cand) {
        bool sup = false;
        for (auto& k : keep) {
            if (k.cls != c.cls) continue;
            float ix = std::max(0.f, std::min(k.x1, c.x1) - std::max(k.x0, c.x0));
            float iy = std::max(0.f, std::min(k.y1, c.y1) - std::max(k.y0, c.y0));
            float in = ix * iy, u = (k.x1 - k.x0) * (k.y1 - k.y0) + (c.x1 - c.x0) * (c.y1 - c.y0) - in;
            if (u > 0 && in / u > p.nms_iou) { sup = true; break; }
        }
        if (!sup) keep.push_back(c);
        if (int(keep.size()) >= p.max_det) break;
    }
    return keep;
}

// ------------------------------------------------------------- FFNet
// Cityscapes trainId: 0 road, 1 sidewalk, 11 person, 12 rider, 13 car, 14 truck, 15 bus, 16 train, 17 motorcycle, 18 bicycle
bool label_walkable(uint8_t l) { return l == 0 || l == 1; }
static bool label_obstacle(uint8_t l) { return l >= 11 || l == 4 /*fence*/ || l == 5 /*pole*/; }

LabelMap postprocess_ffnet(const QnnModel& m, const SharedBuffer* out, const Letterbox& lb) {
    const auto& s = m.outputs()[0];  // [1,h,w,C]
    const int oh = int(s.dims[1]), ow = int(s.dims[2]), C = int(s.dims[3]);
    const float sy = float(oh) / lb.dst_h, sx = float(ow) / lb.dst_w;
    const int y0 = int(std::round(lb.top * sy)), y1 = int(std::round((lb.top + lb.new_h) * sy));
    const int x0 = int(std::round(lb.left * sx)), x1 = int(std::round((lb.left + lb.new_w) * sx));
    LabelMap lm;
    lm.w = x1 - x0; lm.h = y1 - y0;
    lm.label.resize(size_t(lm.w) * size_t(lm.h));
    const uint8_t* q = out->as<uint8_t>();
    for (int y = y0; y < y1; ++y)
        for (int x = x0; x < x1; ++x) {
            const uint8_t* px = q + (size_t(y) * size_t(ow) + size_t(x)) * size_t(C);
            int best = 0;
            for (int c = 1; c < C; ++c) if (px[c] > px[best]) best = c;  // per-tensor 양자화: uint8 argmax = float argmax
            lm.label[size_t(y - y0) * size_t(lm.w) + size_t(x - x0)] = uint8_t(best);
        }
    return lm;
}

SegSummary summarize_seg(const LabelMap& lm) {
    SegSummary s;
    if (lm.w <= 0 || lm.h <= 0) return s;
    const int ys = int(lm.h * 0.6);
    for (int k = 0; k < 3; ++k) {
        int xa = lm.w * k / 3, xb = lm.w * (k + 1) / 3, tot = 0, wk = 0, ob = 0;
        for (int y = ys; y < lm.h; ++y)
            for (int x = xa; x < xb; ++x) {
                uint8_t l = lm.label[size_t(y) * size_t(lm.w) + size_t(x)];
                ++tot; wk += label_walkable(l); ob += label_obstacle(l);
            }
        s.walkable[size_t(k)] = tot ? float(wk) / tot : 0;
        s.obstacle[size_t(k)] = tot ? float(ob) / tot : 0;
    }
    // 중앙 열 띠에서 바닥부터 위로 '대부분 보행 가능' 인 행이 연속되는 비율
    int xa = lm.w / 3, xb = 2 * lm.w / 3, free_rows = 0;
    for (int y = lm.h - 1; y >= 0; --y) {
        int wk = 0;
        for (int x = xa; x < xb; ++x) wk += label_walkable(lm.label[size_t(y) * size_t(lm.w) + size_t(x)]);
        if (wk * 10 < (xb - xa) * 6) break;
        ++free_rows;
    }
    s.center_free_rows = float(free_rows) / lm.h;
    s.valid = true;
    return s;
}

// ------------------------------------------------------------- MiDaS
DepthMap postprocess_midas(const QnnModel& m, const SharedBuffer* out, const Letterbox& lb) {
    const auto& s = m.outputs()[0];  // [1,256,256,1]
    const int oh = int(s.dims[1]), ow = int(s.dims[2]);
    const float sy = float(oh) / lb.dst_h, sx = float(ow) / lb.dst_w;
    const int y0 = int(std::round(lb.top * sy)), y1 = int(std::round((lb.top + lb.new_h) * sy));
    const int x0 = int(std::round(lb.left * sx)), x1 = int(std::round((lb.left + lb.new_w) * sx));
    DepthMap d;
    d.w = x1 - x0; d.h = y1 - y0;
    d.v.resize(size_t(d.w) * size_t(d.h));
    const uint8_t* q = out->as<uint8_t>();
    for (int y = y0; y < y1; ++y)
        for (int x = x0; x < x1; ++x)
            d.v[size_t(y - y0) * size_t(d.w) + size_t(x - x0)] = (float(q[size_t(y) * size_t(ow) + size_t(x)]) + s.offset) * s.scale;
    return d;
}

static float quantile(std::vector<float>& v, float q) {
    if (v.empty()) return -1;
    size_t k = size_t(q * (v.size() - 1));
    std::nth_element(v.begin(), v.begin() + long(k), v.end());
    return v[k];
}

float depth_box_p90(const DepthMap& d, const std::array<float, 4>& b) {
    return depth_rect_p50(d, b[0], b[1], b[2], b[3]) < 0 ? -1 : [&] {
        int xa = std::clamp(int(b[0] * d.w), 0, d.w - 1), xb = std::clamp(int(std::ceil(b[2] * d.w)), xa + 1, d.w);
        int ya = std::clamp(int(b[1] * d.h), 0, d.h - 1), yb = std::clamp(int(std::ceil(b[3] * d.h)), ya + 1, d.h);
        std::vector<float> v;
        for (int y = ya; y < yb; ++y) for (int x = xa; x < xb; ++x) v.push_back(d.v[size_t(y) * size_t(d.w) + size_t(x)]);
        return quantile(v, 0.9f);
    }();
}

float depth_rect_p50(const DepthMap& d, float x0, float y0, float x1, float y1) {
    if (d.w <= 0 || d.h <= 0) return -1;
    int xa = std::clamp(int(x0 * d.w), 0, d.w - 1), xb = std::clamp(int(std::ceil(x1 * d.w)), xa + 1, d.w);
    int ya = std::clamp(int(y0 * d.h), 0, d.h - 1), yb = std::clamp(int(std::ceil(y1 * d.h)), ya + 1, d.h);
    std::vector<float> v;
    for (int y = ya; y < yb; ++y) for (int x = xa; x < xb; ++x) v.push_back(d.v[size_t(y) * size_t(d.w) + size_t(x)]);
    return quantile(v, 0.5f);
}

}  // namespace rpm
