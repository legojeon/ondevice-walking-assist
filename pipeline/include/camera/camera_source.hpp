#pragma once
// GStreamer 기반 프레임 입력
//  - camera: qtiqmmfsrc (QMMF, dma-buf NV12). 이 보드에서 확인된 모드는 14 fps
//  - file  : filesrc → v4l2h264dec(dma-buf) → videorate (재현 가능한 실험 입력)
// 프레임은 GstSample 참조를 쥔 CameraFrame(shared_ptr)로 전달되며, 마지막 참조가 사라질 때 버퍼가 반환된다.
#include <atomic>
#include <cstdint>
#include <memory>
#include <string>

#include "scene/scene.hpp"

typedef struct _GstElement GstElement;
typedef struct _GstSample GstSample;
typedef struct _GstAppSink GstAppSink;

namespace rpm {

struct CameraConfig {
    std::string source = "camera";   // camera | file
    std::string file;                // source=file 일 때 mp4(H.264) 경로
    int width = 1280, height = 720, fps = 14;
    int appsink_max_buffers = 2;
    bool loop = false;               // source=file: EOS 에서 처음으로 되감기 (긴 실험용)
    uint64_t loops = 0;
    bool flush_sink_on_stop = false;  // Live consumer can release retained samples before QMMF stops.
};

class CameraFrame {
public:
    ~CameraFrame();
    FrameMetadata meta;
    const uint8_t* y = nullptr;
    const uint8_t* uv = nullptr;
    int y_stride = 0, uv_stride = 0;
    int dmabuf_fd = -1;            // -1 이면 dma-buf 아님
    size_t bytes = 0;
    int64_t map_ns = 0;            // gst_buffer_map 소요 (CPU 매핑, 복사 아님)
    bool has_capture_pts = false;
private:
    friend class CameraSource;
    GstSample* sample_ = nullptr;
    void* map_info_ = nullptr;     // GstMapInfo*
};
using CameraFramePtr = std::shared_ptr<CameraFrame>;

class CameraSource {
public:
    explicit CameraSource(CameraConfig cfg);
    ~CameraSource();
    void start();
    // timeout_ms 동안 다음 프레임 대기. EOS/오류/시간 초과 시 nullptr
    CameraFramePtr pull(int timeout_ms);
    void stop();          // EOS → 대기 → NULL (qmmf 정상 종료)
    bool eos() const { return eos_; }
    uint64_t frames() const { return next_id_; }
    std::string pipeline_desc() const { return desc_; }
private:
    CameraConfig cfg_;
    std::string desc_;
    GstElement* pipe_ = nullptr;
    GstAppSink* sink_ = nullptr;
    std::atomic<uint64_t> next_id_{0};
    std::atomic<bool> eos_{false};
    bool started_ = false;
};

}  // namespace rpm
