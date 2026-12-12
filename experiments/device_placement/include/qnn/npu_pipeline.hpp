#pragma once
// Camera/NPU 입력 버퍼 풀(슬롯) + 모델별 워커(전처리→HTP 실행→후처리) + 프레임 결과 Aggregator
#include <atomic>
#include <condition_variable>
#include <deque>
#include <functional>
#include <memory>
#include <mutex>
#include <optional>
#include <thread>
#include <vector>

#include "alignment/aligner.hpp"
#include "camera/camera_source.hpp"
#include "qnn/vision.hpp"

namespace rpm {

enum class SlotState { Free, Capturing, Ready, Preprocessing, InFlight, Releasable };
const char* to_string(SlotState s);

class PreviewServer;

struct PipelineConfig {
    int num_slots = 2;              // 2 = double buffer, 3+ = ring
    bool shared_buffers = true;     // true: rpcmem + ION memhandle, false: heap + RAW + 명시적 NV12 복사 (conventional)
    bool async = true;              // true: 모델별 워커 3개 (application-level async), false: 단일 스레드 순차
    YoloxParams yolox;
    PreviewServer* preview = nullptr;
    int64_t slot_timeout_ns = 3000000000LL;
    int test_delay_ms[3] = {0, 0, 0};   // 테스트 훅: 모델별 실행 후 인위 지연 (완료 순서 교란)
};

struct CopyCounters {
    std::atomic<uint64_t> camera_frames{0}, camera_map_ns{0};               // dma-buf CPU 매핑 (복사 아님)
    std::atomic<uint64_t> staging_copy_count{0}, staging_copy_bytes{0}, staging_copy_ns{0};   // dma-buf(비캐시 매핑) → 캐시 메모리 순차 복사
    std::atomic<uint64_t> intermediate_rgb_bytes{0}, intermediate_rgb_ns{0};                   // conventional: 전체 프레임 RGB 중간 버퍼
    std::atomic<uint64_t> preprocess_bytes{0}, preprocess_ns{0};            // 필수 변환 (리사이즈·색변환·양자화) 쓰기
    std::atomic<uint64_t> raw_bind_input_bytes{0};                          // RAW 바인딩: QNN 내부 복사 대상 (직접 측정 불가)
    std::atomic<uint64_t> output_read_bytes{0};                             // 후처리가 공유 메모리에서 직접 읽은 바이트
    std::atomic<uint64_t> cache_sync_ns{0};
};

struct PipelineStats {
    std::atomic<uint64_t> offered{0}, dropped_replaced{0}, dropped_busy{0}, completed{0}, failed_models{0}, timeouts{0};
    std::atomic<int> in_flight{0}, max_in_flight{0};
    std::atomic<uint64_t> consistency_errors{0};   // 결합 시 frame/generation 불일치, 사용 중 슬롯 재할당
};

class NpuPipeline {
public:
    using OnFrame = std::function<void(FrameOutputs&&)>;
    // models[m] 가 nullptr 이면 그 모델은 실행하지 않는다 (예: FFNet 끔)
    NpuPipeline(const PipelineConfig& cfg, std::shared_ptr<QnnBackend> be, std::vector<std::unique_ptr<VisionModel>>& models,
                int src_w, int src_h, OnFrame on_frame);
    ~NpuPipeline();
    void start();
    void stop();
    // 카메라 스레드가 호출. 버퍼 부족 시 backpressure 정책 적용 (블로킹 없음)
    void offer(CameraFramePtr f);
    // 순차(Baseline A) 모드: 호출 스레드에서 한 프레임을 끝까지 처리
    FrameOutputs process_sync(CameraFramePtr f);
    const PipelineStats& stats() const { return stats_; }
    const CopyCounters& copies() const { return copies_; }
    size_t shared_bytes() const { return shared_bytes_; }
    std::vector<std::string> drop_log();  // 버린 frame_id 기록

private:
    struct Slot {
        int index = 0;
        uint64_t generation = 0;
        SlotState state = SlotState::Free;
        CameraFramePtr frame;
        std::vector<uint8_t> nv12_copy;  // dma-buf → 캐시 메모리 staging 복사본 (CPU 전처리용)
        std::vector<uint8_t> rgb;        // conventional: 전체 해상도 RGB 중간 버퍼
        NV12View view{};
        std::unique_ptr<SharedBuffer> in[kNumModels];
        std::vector<std::unique_ptr<SharedBuffer>> out[kNumModels];
        int set[kNumModels] = {-1, -1, -1};
        FrameOutputs fo;
        std::atomic<int> pending{0};
        std::atomic<int> preprocess_pending{0};
        uint64_t dispatch_frame = 0, dispatch_gen = 0;     // dispatch 시점 기록 (결합 시 검증)
        uint64_t model_frame[kNumModels] = {0, 0, 0};       // 각 모델이 실제로 처리한 frame
        int64_t acquired_ns = 0;
    };
    void model_worker(int m);
    void run_model(Slot& s, int m);
    void finish_slot(Slot& s);
    void prepare_view(Slot& s);

    PipelineConfig cfg_;
    std::shared_ptr<QnnBackend> be_;
    std::vector<std::unique_ptr<VisionModel>>& models_;
    std::vector<std::optional<Preprocessor>> pre_;  // 꺼진 모델은 nullopt
    std::vector<int> active_;                      // 실행할 모델 (models_[m] != nullptr)
    OnFrame on_frame_;
    std::vector<std::unique_ptr<Slot>> slots_;
    std::mutex mu_;
    std::condition_variable cv_;
    std::deque<int> ready_;                  // dispatch 대기 슬롯 (frame 순서)
    std::deque<int> model_q_[kNumModels];    // 모델별 작업 큐 (슬롯 인덱스)
    std::vector<std::thread> workers_;
    std::thread dispatcher_;
    bool stop_ = false;
    PipelineStats stats_;
    CopyCounters copies_;
    size_t shared_bytes_ = 0;
    std::mutex drop_mu_;
    std::vector<std::string> drops_;
    void dispatcher();
};

}  // namespace rpm
