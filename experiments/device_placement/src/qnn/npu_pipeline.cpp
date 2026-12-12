#include "qnn/npu_pipeline.hpp"

#include <chrono>
#include <cstring>

#include "common/affinity.hpp"
#include "common/clock.hpp"
#include "viewer/preview.hpp"

namespace rpm {

const char* to_string(SlotState s) {
    switch (s) {
        case SlotState::Free: return "FREE";
        case SlotState::Capturing: return "CAPTURING";
        case SlotState::Ready: return "READY";
        case SlotState::Preprocessing: return "PREPROCESSING";
        case SlotState::InFlight: return "IN_FLIGHT";
        case SlotState::Releasable: return "RELEASABLE";
    }
    return "?";
}

NpuPipeline::NpuPipeline(const PipelineConfig& cfg, std::shared_ptr<QnnBackend> be, std::vector<std::unique_ptr<VisionModel>>& models,
                         int src_w, int src_h, OnFrame on_frame)
    : cfg_(cfg), be_(std::move(be)), models_(models), on_frame_(std::move(on_frame)) {
    for (int m = 0; m < kNumModels; ++m) {
        pre_.emplace_back();
        if (!models_[size_t(m)]) continue;
        pre_.back().emplace(models_[size_t(m)]->inputs()[0], src_w, src_h);
        active_.push_back(m);
    }
    BufferKind kind = cfg_.shared_buffers ? BufferKind::RpcMem : BufferKind::Heap;
    BindMode mode = cfg_.shared_buffers ? BindMode::MemHandleIon : BindMode::Raw;
    for (int i = 0; i < cfg_.num_slots; ++i) {
        auto s = std::make_unique<Slot>();
        s->index = i;
        for (int m : active_) {
            auto& md = *models_[size_t(m)];
            const std::string tag = kModelNames[m];
            if (md.tensor_data(true, 0)) {
                // TFLite: 인터프리터가 입출력 메모리를 소유 → 그 주소를 감싼다 (모델당 워커 1개라 슬롯이 같은 메모리를 써도 안전)
                s->in[m] = SharedBuffer::wrap(md.tensor_data(true, 0), md.inputs()[0].bytes, tag + "/in");
                for (size_t k = 0; k < md.outputs().size(); ++k)
                    s->out[m].push_back(SharedBuffer::wrap(md.tensor_data(false, k), md.outputs()[k].bytes, tag + "/out/" + md.outputs()[k].name));
                continue;
            }
            s->in[m] = SharedBuffer::allocate(kind, md.inputs()[0].bytes, tag + "/in/slot" + std::to_string(i));
            shared_bytes_ += md.inputs()[0].bytes;
            for (auto& o : md.outputs()) {
                s->out[m].push_back(SharedBuffer::allocate(kind, o.bytes, tag + "/out/" + o.name));
                shared_bytes_ += o.bytes;
            }
            std::vector<SharedBuffer*> outs;
            for (auto& o : s->out[m]) outs.push_back(o.get());
            s->set[m] = md.add_binding_set({s->in[m].get()}, outs, mode);  // 슬롯당 1회 등록, 이후 재사용
        }
        slots_.push_back(std::move(s));
    }
}

NpuPipeline::~NpuPipeline() {
    stop();
    for (auto& s : slots_)
        for (int m : active_) models_[size_t(m)]->release_binding_set(s->set[m]);  // 버퍼 해제 전 등록 해제
}

void NpuPipeline::start() {
    if (!cfg_.async) return;
    stop_ = false;
    for (int m : active_) workers_.emplace_back(&NpuPipeline::model_worker, this, m);
    dispatcher_ = std::thread(&NpuPipeline::dispatcher, this);
}

void NpuPipeline::stop() {
    {
        std::lock_guard<std::mutex> lk(mu_);
        if (stop_ && workers_.empty()) return;
        stop_ = true;
    }
    cv_.notify_all();
    if (dispatcher_.joinable()) dispatcher_.join();
    for (auto& w : workers_) if (w.joinable()) w.join();
    workers_.clear();
    for (auto& s : slots_) s->frame.reset();  // 아직 처리 전인 슬롯의 카메라 버퍼 반환
}

std::vector<std::string> NpuPipeline::drop_log() {
    std::lock_guard<std::mutex> lk(drop_mu_);
    return drops_;
}

void NpuPipeline::offer(CameraFramePtr f) {
    stats_.offered++;
    copies_.camera_frames++;
    copies_.camera_map_ns += uint64_t(f->map_ns);
    std::unique_lock<std::mutex> lk(mu_);
    Slot* target = nullptr;
    for (auto& s : slots_) if (s->state == SlotState::Free) { target = s.get(); break; }
    if (target && target->pending.load() != 0) stats_.consistency_errors++;
    if (!target) {
        // 아직 시작하지 않은 가장 오래된 프레임(READY)을 최신 프레임으로 교체
        for (int idx : ready_) {
            Slot& s = *slots_[size_t(idx)];
            if (s.state == SlotState::Ready) {
                std::lock_guard<std::mutex> dl(drop_mu_);
                drops_.push_back("replaced frame " + std::to_string(s.fo.meta.frame_id) + " by " + std::to_string(f->meta.frame_id));
                stats_.dropped_replaced++;
                target = &s;
                break;
            }
        }
        if (target) {
            target->frame = f;
            target->fo = FrameOutputs{};
            target->fo.meta = f->meta;
            target->fo.meta.buffer_slot = uint32_t(target->index);
            target->fo.meta.generation = ++target->generation;
            target->fo.times.capture = f->meta.capture_timestamp_ns;
            target->fo.times.dequeue = f->meta.receive_timestamp_ns;
            return;  // 이미 ready_ 큐에 있음
        }
        std::lock_guard<std::mutex> dl(drop_mu_);
        drops_.push_back("busy drop frame " + std::to_string(f->meta.frame_id));
        stats_.dropped_busy++;
        return;
    }
    target->state = SlotState::Capturing;
    target->frame = f;
    target->fo = FrameOutputs{};
    target->fo.meta = f->meta;
    target->fo.meta.buffer_slot = uint32_t(target->index);
    target->fo.meta.generation = ++target->generation;
    target->fo.times.capture = f->meta.capture_timestamp_ns;
    target->fo.times.dequeue = f->meta.receive_timestamp_ns;
    target->acquired_ns = now_ns();
    target->state = SlotState::Ready;
    ready_.push_back(target->index);
    lk.unlock();
    cv_.notify_all();
}

void NpuPipeline::prepare_view(Slot& s) {
    // 측정 결과: 카메라·디코더 dma-buf 의 CPU 매핑은 비캐시라 전처리(무작위 읽기)가 30배 이상 느리다.
    // → 순차 복사 1회로 캐시 메모리에 옮긴 뒤 전처리 (두 모드 공통, 필수 복사로 계정)
    auto& f = *s.frame;
    int64_t t0 = now_ns();
    size_t ybytes = size_t(f.y_stride) * f.meta.height, uvbytes = size_t(f.uv_stride) * (f.meta.height / 2);
    s.nv12_copy.resize(ybytes + uvbytes);
    std::memcpy(s.nv12_copy.data(), f.y, ybytes);
    std::memcpy(s.nv12_copy.data() + ybytes, f.uv, uvbytes);
    copies_.staging_copy_count++;
    copies_.staging_copy_bytes += ybytes + uvbytes;
    copies_.staging_copy_ns += uint64_t(now_ns() - t0);
    s.view = {s.nv12_copy.data(), s.nv12_copy.data() + ybytes, f.y_stride, f.uv_stride, int(f.meta.width), int(f.meta.height)};
    if (cfg_.preview) s.fo.preview = cfg_.preview->capture_if_requested(s.view);
    s.frame.reset();  // 카메라 버퍼는 복사 직후 반환 (이후 f 는 쓰지 않는다: 크기는 s.view 에서)
    if (!cfg_.shared_buffers) {
        s.rgb.resize(size_t(s.view.w) * s.view.h * 3);
        copies_.intermediate_rgb_ns += uint64_t(nv12_to_rgb(s.view, s.rgb.data()));
        copies_.intermediate_rgb_bytes += s.rgb.size();
    }
}

void NpuPipeline::dispatcher() {
    pin_current_thread({4, 5, 6, 7});
    for (;;) {
        int idx;
        {
            std::unique_lock<std::mutex> lk(mu_);
            cv_.wait(lk, [&] { return stop_ || !ready_.empty(); });
            if (stop_) return;
            idx = ready_.front();
            ready_.pop_front();
            Slot& s = *slots_[size_t(idx)];
            if (s.pending.load() != 0) stats_.consistency_errors++;  // 이전 작업이 남은 슬롯을 재사용하려 함
            s.state = SlotState::Preprocessing;
            s.dispatch_frame = s.fo.meta.frame_id;
            s.dispatch_gen = s.fo.meta.generation;
            s.pending = int(active_.size());
            s.preprocess_pending = int(active_.size());
            int inf = ++stats_.in_flight;
            if (inf > stats_.max_in_flight) stats_.max_in_flight = inf;
        }
        Slot& s = *slots_[size_t(idx)];
        prepare_view(s);
        s.fo.times.preprocess_start = s.fo.times.npu_submit = now_ns();  // staging 이후 모델별 전처리 시작
        {
            std::lock_guard<std::mutex> lk(mu_);
            for (int m : active_) model_q_[m].push_back(idx);
        }
        cv_.notify_all();
    }
}

void NpuPipeline::run_model(Slot& s, int m) {
    auto& md = *models_[size_t(m)];
    try {
        // 1) 전처리: 카메라 NV12 → 모델 입력 텐서에 직접 기록

        const Preprocessor& pre = *pre_[size_t(m)];
        int64_t pre_ns = cfg_.shared_buffers ? pre.run(s.view, s.in[m]->data())
                                             : pre.run_rgb(s.rgb.data(), s.in[m]->as<uint8_t>());
        copies_.cache_sync_ns += uint64_t(s.in[m]->end_cpu_access(true));  // CPU 쓰기 → device 가시화
        copies_.preprocess_ns += uint64_t(pre_ns);
        s.fo.times.preprocess_ns[size_t(m)] = pre_ns;
        copies_.preprocess_bytes += md.inputs()[0].bytes;
        if (!cfg_.shared_buffers) copies_.raw_bind_input_bytes += md.inputs()[0].bytes;
        if (--s.preprocess_pending == 0) {
            s.fo.times.preprocess_end = now_ns();
            std::lock_guard<std::mutex> lk(mu_);
            if (s.state == SlotState::Preprocessing) s.state = SlotState::InFlight;
        }
        // 2) HTP 실행 (동기 API; 비동기 API는 이 SoC/SDK에서 NOT_SUPPORTED)
        s.fo.times.npu_start[size_t(m)] = now_ns();
        s.model_frame[m] = s.fo.meta.frame_id;
        md.execute(s.set[m]);
        s.fo.times.npu_end[size_t(m)] = now_ns();
        if (cfg_.test_delay_ms[m] > 0) std::this_thread::sleep_for(std::chrono::milliseconds(cfg_.test_delay_ms[m]));
        // 3) 후처리: 공유 출력 메모리에서 직접 읽음
        for (auto& o : s.out[m]) copies_.cache_sync_ns += uint64_t(o->begin_cpu_access(false));
        if (m == kYolox) {
            const SharedBuffer* outs[3] = {s.out[m][0].get(), s.out[m][1].get(), s.out[m][2].get()};
            s.fo.dets = postprocess_yolox(md, outs, pre.lb(), cfg_.yolox);
        } else if (m == kFFNet) {
            s.fo.seg = postprocess_ffnet(md, s.out[m][0].get(), pre.lb());
        } else {
            s.fo.depth = postprocess_midas(md, s.out[m][0].get(), pre.lb());
        }
        for (auto& o : s.out[m]) { copies_.output_read_bytes += o->size(); copies_.cache_sync_ns += uint64_t(o->end_cpu_access(false)); }
        s.fo.ok[m] = true;
    } catch (const std::exception& e) {
        fprintf(stderr, "[npu] %s frame %llu failed: %s\n", kModelNames[m], (unsigned long long)s.fo.meta.frame_id, e.what());
        stats_.failed_models++;
        s.fo.ok[m] = false;
        --s.preprocess_pending;
    }
}

void NpuPipeline::finish_slot(Slot& s) {
    s.fo.times.npu_all_done = now_ns();
    for (int m : active_)
        if (cfg_.async && (s.model_frame[m] != s.dispatch_frame || s.fo.meta.generation != s.dispatch_gen)) stats_.consistency_errors++;
    {
        std::lock_guard<std::mutex> lk(mu_);
        s.state = SlotState::Releasable;
    }
    s.fo.times.postprocess_end = now_ns();
    FrameOutputs fo = std::move(s.fo);   // 결과는 슬롯 밖으로 이동 → 슬롯 즉시 반환
    s.fo = FrameOutputs{};
    {
        std::lock_guard<std::mutex> lk(mu_);
        s.state = SlotState::Free;
        stats_.in_flight--;
    }
    cv_.notify_all();
    stats_.completed++;
    if (on_frame_) on_frame_(std::move(fo));
}

void NpuPipeline::model_worker(int m) {
    pin_current_thread({4, 5, 6, 7});  // 전처리·후처리는 big core 에서 (little core 대비 3~5배 빠름, depth_model 실험)
    for (;;) {
        int idx;
        {
            std::unique_lock<std::mutex> lk(mu_);
            cv_.wait(lk, [&] { return stop_ || !model_q_[m].empty(); });
            if (stop_) return;
            idx = model_q_[m].front();
            model_q_[m].pop_front();
        }
        Slot& s = *slots_[size_t(idx)];
        run_model(s, m);
        if (--s.pending == 0) finish_slot(s);  // 세 모델 중 마지막으로 끝난 워커가 결합 (완료 순서 무관)
    }
}

FrameOutputs NpuPipeline::process_sync(CameraFramePtr f) {
    stats_.offered++;
    copies_.camera_frames++;
    copies_.camera_map_ns += uint64_t(f->map_ns);
    Slot& s = *slots_[0];
    s.frame = f;
    s.fo = FrameOutputs{};
    s.fo.meta = f->meta;
    s.fo.meta.generation = ++s.generation;
    s.fo.times.capture = f->meta.capture_timestamp_ns;
    s.fo.times.dequeue = f->meta.receive_timestamp_ns;
    s.state = SlotState::Preprocessing;
    s.preprocess_pending = int(active_.size());
    prepare_view(s);
    s.fo.times.preprocess_start = s.fo.times.npu_submit = now_ns();
    for (int m : active_) run_model(s, m);
    s.fo.times.npu_all_done = s.fo.times.postprocess_end = now_ns();
    s.state = SlotState::Free;
    stats_.completed++;
    return std::move(s.fo);
}

}  // namespace rpm
