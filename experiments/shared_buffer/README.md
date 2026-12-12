# 공유 버퍼 사용 / 미사용 지연 비교

파이프라인이 카메라 프레임과 NPU 입출력에 공유 메모리(rpcmem + QNN memhandle)를 쓰는 것이 지연을 얼마나 줄이는지 확인한 실험이다.
공유 버퍼를 끈 경우와 비교했다. 발표자료의 `latency_shared_buffer.png`가 이 실험 결과다.

- 코드는 `pipeline/`(rubikpi-multimodel-v2)을 복사한 뒤 공유 버퍼를 끄는 경로와 단계별 시간 기록만 더했다.
  파이프라인 구조와 처리 순서는 같다.
- 비전은 NPU(YOLOX-S, MiDaS, W8A8), SLM은 GPU(llama.cpp, Qwen3-0.6B Q8_0)다. `pipeline/` 기본 배치와 같다.
- 측정일: 2026-12-06. 환경은 맨 위 `ENVIRONMENT.md` 참고.

## 두 방식

| | 공유 버퍼 사용 (`--shared on`, Ours) | 공유 버퍼 미사용 (`--shared off`) |
|---|---|---|
| 모델 입출력 메모리 | rpcmem (CPU와 NPU가 같은 메모리 사용) | 일반 힙 |
| QNN 텐서 등록 | memhandle (실행할 때 복사 없음) | RAW (실행마다 QNN이 입출력 복사) |
| 전처리 입력 | NV12에서 입력 텐서로 바로 씀 | 프레임 전체를 NV12에서 RGB로 바꾼 뒤 입력 텐서로 씀 |

두 방식 모두 카메라 버퍼를 캐시 메모리로 한 번 복사한다. 카메라 dma-buf의 CPU 매핑은 캐시가 안 돼서, 바로 읽으면 전처리가 30배 이상 느려지기 때문이다.

`pipeline/`에서 바뀐 곳:
- `src/qnn/npu_pipeline.cpp`: `shared_buffers=false` 경로를 넣고 단계별 시간을 기록한다.
- `src/main.cpp`: 아래 지표를 `summary.json`에 넣는다.
  - `frame.staging_ms`: 버퍼 복사. 미사용 시 RGB 변환을 포함한다.
  - `frame.wait_and_preprocess_ms`
  - `model.<이름>.preprocess_ms`, `model.<이름>.exec_ms`
  - `frame.camera_to_models_done_ms`
- `run.py`: `--shared on|off`, `--video`, `--no-tof`, `--out`, 그리고 `key=value` 덮어쓰기.
- `configs/pipeline.json`: `pipeline.shared_buffers` (이 복사본의 기본값은 false).

## 실험 방법

- **입력:** 장치 배치 비교와 같은 MOT17 영상(1280×720, 원래 fps)을 썼다.
  - 30 fps: MOT17-02, 04, 09
  - 14 fps: MOT17-05
  - 영상은 제출본 맨 위의 `scripts/setup_datasets.sh mot17`로 만든다 (`DATASETS.md`).
- **회차:** 방식마다 3회, 회차당 60 s이고, 앞 10 s는 뺐다. 두 방식을 회차마다 번갈아 돌렸다. ToF는 껐다.
- **같은 조건:** 같은 빌드에서 설정값 하나만 바꿨다.
- **온도:** `scripts/thermal_log.py`가 1초 간격으로 온도와 클럭 상한을 기록했다.

## 실행 방법

```bash
cmake -S . -B build -G Ninja && cmake --build build -j4
(cd ../.. && scripts/setup_datasets.sh mot17 && scripts/link_experiments.sh)   # MOT17 → datasets/mot17_720p, data/mot17 링크
python3 run.py --video data/mot17/MOT17-09.mp4 --no-tof --duration 30 --shared off input.fps=30   # 한 번 실행
scripts/bench_shared_mot17.sh 02 04 05 09                     # 시퀀스 × 2방식 × 3회 (약 30분)
python3 scripts/bench_shared.py --report-only --out results/shared/MOT17-02   # 표 다시 만들기
python3 scripts/plot_shared_stacked.py <출력 png>              # 발표용 누적 막대 (평균)
python3 scripts/plot_shared.py <출력 png>                      # 단계별 묶음 막대 (p50)
```

## 결과 (`results/shared/README.md`, 시퀀스별 `results/shared/MOT17-XX/comparison.md`)

카메라→정렬 지연(p50):

| 시퀀스 | 사용 → 미사용 | 버퍼 복사 단계 | YOLOX / MiDaS 실행 |
|---|---|---|---|
| MOT17-02 | 16.9 → 23.0 ms (+36%) | 1.5 → 7.0 ms | 9.5 → 9.9 / 5.4 → 5.5 ms |
| MOT17-04 | 17.1 → 23.9 ms (+40%) | 1.3 → 7.8 ms | 8.9 → 9.7 / 5.4 → 5.5 ms |
| MOT17-05 (14 fps) | 18.0 → 23.8 ms (+32%) | 1.4 → 7.1 ms | 10.0 → 10.0 / 5.5 → 5.5 ms |
| MOT17-09 | 16.9 → 23.4 ms (+38%) | 1.4 → 7.2 ms | 9.3 → 9.7 / 5.4 → 5.5 ms |

단계별 평균(4개 시퀀스 회차 12번의 모든 프레임). 평균은 단계별 값을 더하면 전체와 맞는다:

| 단계 | 사용 | 미사용 |
|---|---|---|
| 정렬 | 1.0 ms | 1.0 ms |
| NPU 실행 (YOLOX + MiDaS, 후처리와 프레임 전달 포함) | 10.1 ms | 10.2 ms |
| 전처리 (YOLOX와 MiDaS 병렬) | 4.8 ms | 4.7 ms |
| **버퍼 복사 (미사용 시 + NV12→RGB)** | **1.4 ms** | **7.5 ms** |
| 카메라→정렬 합계 | 17.3 ms | 23.4 ms |

- **공유 버퍼를 끄면 카메라→정렬이 5.8–6.8 ms(32–40%) 늘어난다.** 늘어난 시간은 거의 다 버퍼 복사 단계에서 나온다(+6.0 ms).
- **QNN이 실행마다 복사하는 비용은 작다.** NPU 실행 시간은 YOLOX가 약 0.3 ms 늘었고, MiDaS는 차이가 없었다.
- **처리 fps에는 영향이 없다.** 두 방식 모두 입력 fps(30 / 14)를 그대로 처리했다.
- **SLM까지 포함한 지연(약 1.4–1.8 s)에서는 차이가 보이지 않는다.**
- **쓰로틀링은 없었다.** 최고 CPU 온도는 74°C였다.

## 폴더 구성

| 경로 | 내용 |
|---|---|
| `src/`, `include/`, `CMakeLists.txt`, `run.py`, `configs/` | 파이프라인 (위의 변경 포함) |
| `scripts/bench_shared.py` | 두 방식을 번갈아 반복 실행, 온도 기록, 표 |
| `scripts/bench_shared_mot17.sh` | MOT17 시퀀스 전체 측정 |
| `scripts/plot_shared_stacked.py`, `scripts/plot_shared.py` | 발표용 그래프 |
| `results/shared/MOT17-XX/<shared|noshared>/trial<N>/` | 회차별 `summary.json`, `timing.json` (회차별 원본 기록 `events.jsonl`, `stdout/stderr.log`, `config.json`은 `experiments/raw_logs.tar.xz`에 압축해 두었다. 저장소 맨 위에서 `tar -xJf experiments/raw_logs.tar.xz`로 풀면 이 자리에 생긴다). 그래프 스크립트는 `summary.json`만 읽는다 |
| `results/shared/MOT17-XX/comparison.md/csv` | 시퀀스별 비교표 |
| `results/shared/smoke_on`, `smoke_off` | 본 측정 전 동작 확인 (MOT17-09, 1회) |
| `results/shared/thermal_all_*.csv` | 온도, 클럭 기록 |
| `results/shared/build.log`, `unit_tests.log`, `chain.sh`, `run_resume.log`, `smoke_*.log` | 빌드, 단위 테스트, 실행 기록 (`experiments/raw_logs.tar.xz` 안) |

## 제출본에서 뺀 것

- `data/mot17/`, `models/`, `third_party/`는 제출본 맨 위의 `scripts/link_experiments.sh`가 `datasets/mot17_720p`와 `pipeline/`으로 링크한다.
- `build/`는 빌드하면 생긴다.
