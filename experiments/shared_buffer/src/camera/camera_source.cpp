#include "camera/camera_source.hpp"

#include <gst/allocators/allocators.h>
#include <gst/app/gstappsink.h>
#include <gst/gst.h>
#include <gst/video/video.h>

#include <mutex>
#include <stdexcept>

#include "common/clock.hpp"

namespace rpm {

CameraFrame::~CameraFrame() {
    if (map_info_) {
        auto* mi = static_cast<GstMapInfo*>(map_info_);
        gst_buffer_unmap(gst_sample_get_buffer(sample_), mi);
        delete mi;
    }
    if (sample_) gst_sample_unref(sample_);
}

CameraSource::CameraSource(CameraConfig cfg) : cfg_(std::move(cfg)) {
    static std::once_flag once;
    std::call_once(once, [] { gst_init(nullptr, nullptr); });
    char caps[160];
    snprintf(caps, sizeof caps, "video/x-raw,format=NV12,width=%d,height=%d,framerate=%d/1", cfg_.width, cfg_.height, cfg_.fps);
    char sink[160];
    snprintf(sink, sizeof sink, "appsink name=sink max-buffers=%d drop=true sync=%s emit-signals=false", cfg_.appsink_max_buffers,
             cfg_.source == "file" ? "true" : "false");
    if (cfg_.source == "camera") {
        desc_ = std::string("qtiqmmfsrc name=src camera=0 ! ") + caps + " ! " + sink;
    } else if (cfg_.source == "file") {
        // 하드웨어 디코딩(dma-buf) → 카메라와 같은 fps로 재생 (sync=true: 실시간 페이스)
        desc_ = "filesrc location=\"" + cfg_.file + "\" ! qtdemux ! h264parse ! v4l2h264dec capture-io-mode=dmabuf ! "
                "video/x-raw,format=NV12 ! videorate drop-only=true ! video/x-raw,framerate=" + std::to_string(cfg_.fps) + "/1 ! " + sink;
    } else {
        throw std::runtime_error("unknown camera source " + cfg_.source);
    }
    GError* err = nullptr;
    pipe_ = gst_parse_launch(desc_.c_str(), &err);
    if (!pipe_) throw std::runtime_error(std::string("gst_parse_launch: ") + (err ? err->message : "?"));
    sink_ = GST_APP_SINK(gst_bin_get_by_name(GST_BIN(pipe_), "sink"));
    if (cfg_.source == "camera" && cfg_.flush_sink_on_stop)
        g_object_set(sink_, "enable-last-sample", FALSE, "wait-on-eos", FALSE, nullptr);
}

CameraSource::~CameraSource() {
    stop();
    if (sink_) gst_object_unref(sink_);
    if (pipe_) gst_object_unref(pipe_);
}

void CameraSource::start() {
    if (gst_element_set_state(pipe_, GST_STATE_PLAYING) == GST_STATE_CHANGE_FAILURE ||
        gst_element_get_state(pipe_, nullptr, nullptr, 10 * GST_SECOND) == GST_STATE_CHANGE_FAILURE) {
        gst_element_set_state(pipe_, GST_STATE_NULL);  // 재시도할 수 있게 되돌림
        throw std::runtime_error("camera pipeline failed to start: " + desc_);
    }
    started_ = true;
}

CameraFramePtr CameraSource::pull(int timeout_ms) {
    GstSample* s = gst_app_sink_try_pull_sample(sink_, GstClockTime(timeout_ms) * GST_MSECOND);
    int64_t now = now_ns();
    if (!s) {
        if (gst_app_sink_is_eos(sink_)) {
            if (cfg_.source == "file" && cfg_.loop) {
                gst_element_seek_simple(pipe_, GST_FORMAT_TIME, GstSeekFlags(GST_SEEK_FLAG_FLUSH | GST_SEEK_FLAG_KEY_UNIT), 0);
                cfg_.loops++;
                return nullptr;
            }
            eos_ = true;
        }
        return nullptr;
    }
    auto f = std::shared_ptr<CameraFrame>(new CameraFrame());
    f->sample_ = s;
    GstBuffer* b = gst_sample_get_buffer(s);
    GstClockTime base = gst_element_get_base_time(pipe_);
    f->meta.frame_id = next_id_++;
    // camera: qmmf 버퍼 PTS + base_time = CLOCK_MONOTONIC 촬영 시각 (camera_probe 로 도메인 확인)
    // file  : 촬영 시각이 없으므로 appsink 수신 시각을 사용
    f->has_capture_pts = cfg_.source == "camera" && GST_BUFFER_PTS_IS_VALID(b);
    f->meta.has_capture_pts = f->has_capture_pts;
    f->meta.capture_timestamp_ns = f->has_capture_pts ? int64_t(GST_BUFFER_PTS(b) + base) : now;
    f->meta.receive_timestamp_ns = now;
    GstVideoInfo vi;
    gst_video_info_from_caps(&vi, gst_sample_get_caps(s));
    f->meta.width = uint32_t(GST_VIDEO_INFO_WIDTH(&vi));
    f->meta.height = uint32_t(GST_VIDEO_INFO_HEIGHT(&vi));
    GstMemory* m = gst_buffer_peek_memory(b, 0);
    f->dmabuf_fd = gst_is_dmabuf_memory(m) ? gst_dmabuf_memory_get_fd(m) : -1;
    int64_t t0 = now_ns();
    auto* mi = new GstMapInfo;
    if (!gst_buffer_map(b, mi, GST_MAP_READ)) { delete mi; throw std::runtime_error("gst_buffer_map failed"); }
    f->map_info_ = mi;
    f->map_ns = now_ns() - t0;
    f->bytes = mi->size;
    // plane offset/stride: GstVideoMeta(있으면) 우선, 없으면 caps 기본값
    GstVideoMeta* vm = gst_buffer_get_video_meta(b);
    size_t off0 = vm ? vm->offset[0] : GST_VIDEO_INFO_PLANE_OFFSET(&vi, 0);
    size_t off1 = vm ? vm->offset[1] : GST_VIDEO_INFO_PLANE_OFFSET(&vi, 1);
    f->y_stride = vm ? vm->stride[0] : GST_VIDEO_INFO_PLANE_STRIDE(&vi, 0);
    f->uv_stride = vm ? vm->stride[1] : GST_VIDEO_INFO_PLANE_STRIDE(&vi, 1);
    f->y = mi->data + off0;
    f->uv = mi->data + off1;
    return f;
}

void CameraSource::stop() {
    if (!started_ || !pipe_) return;
    started_ = false;
    if (cfg_.source == "camera" && cfg_.flush_sink_on_stop) {
        // Appsink retains its last pulled sample internally even after the client
        // releases it. Clear the sink before the QMMF source waits for buffers.
        GstElement* element = GST_ELEMENT(sink_);
        gst_element_set_locked_state(element, TRUE);
        gst_element_set_state(element, GST_STATE_NULL);
        gst_element_set_state(pipe_, GST_STATE_NULL);
        gst_element_set_locked_state(element, FALSE);
        return;
    }
    // appsink 에 남은 샘플을 비워 카메라 버퍼를 qmmf 로 돌려준다. 남아 있으면 EOS 가 처리되지 않고
    // NULL 전환에서 qmmf 정지가 멈춘다 (순차 모드처럼 프레임을 드물게 꺼낼 때 실측으로 확인)
    auto drain = [&] { while (GstSample* s = gst_app_sink_try_pull_sample(sink_, 0)) gst_sample_unref(s); };
    drain();
    if (!eos_) {
        gst_element_send_event(pipe_, gst_event_new_eos());
        GstBus* bus = gst_element_get_bus(pipe_);
        for (int i = 0; i < 60; ++i) {  // 최대 3 s, 그동안 계속 비움
            drain();
            GstMessage* msg = gst_bus_timed_pop_filtered(bus, 50 * GST_MSECOND, GstMessageType(GST_MESSAGE_EOS | GST_MESSAGE_ERROR));
            if (msg) { gst_message_unref(msg); break; }
            if (gst_app_sink_is_eos(sink_)) break;
        }
        gst_object_unref(bus);
    }
    drain();
    gst_element_set_state(pipe_, GST_STATE_NULL);
}

}  // namespace rpm
