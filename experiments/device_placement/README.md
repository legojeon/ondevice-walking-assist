# 장치 배치 비교 (CPU / GPU / NPU)

비전 모델(YOLOX-S + MiDaS)과 SLM(Qwen3-0.6B)을 어느 장치에서 돌릴 때 지연이 가장 짧은지 비교한 실험이다.
발표자료의 `latency_device*.png`가 이 실험 결과다.

- 코드는 `pipeline/`(rubikpi-multimodel-v2)을 복사한 뒤 장치 선택 옵션만 더했다. 파이프라인 구조, 추적, 정렬, SLM 프롬프트는 같다.
- 측정일: 2026-12-06. 환경 전체는 맨 위 `ENVIRONMENT.md` 참고.

## 비교한 배치

| 배치 | 비전 (YOLOX-S, MiDaS) | SLM (Qwen3-0.6B) |
|---|---|---|
| 기존 = Ours | NPU: QNN HTP context binary, W8A8 | GPU: llama.cpp OpenCL, Q8_0 |
| Only NPU | NPU (위와 같음) | NPU: Genie, W8A16, CL 1024 |
| 비전 GPU + SLM NPU | GPU: TFLite 2.16 GPU delegate (OpenCL, fp16) | NPU: Genie |
| Only GPU | GPU: TFLite GPU delegate | GPU: llama.cpp OpenCL |
| Only CPU | CPU: TFLite 2.16 XNNPACK, 4스레드 | CPU: llama.cpp, 4스레드 |

- GPU와 CPU 비전에는 QNN 대신 TFLite를 썼다. QNN GPU 백엔드가 YOLOX의 Argmax를 지원하지 않아서다.
  모델은 AI Hub의 float TFLite(`models/tflite/*.tflite`)를 썼다. `qai-hub-models` v0.67.0 공개 릴리스의
  `yolox`, `midas`, `ffnet_78s_lowres` `-tflite-float.zip`과 sha256이 같다(`scripts/fetch_tflite.sh`로 받음).
- SLM NPU 번들은 보드에서 만들 수 없어서(QAIRT 변환 도구는 x86 전용) 워크스테이션에서 QAIRT 2.46으로 만들었다.
  요청서는 `docs/NPU_SLM_HANDOFF.md`, 번들 설정은 `models/slm_npu/qwen3-0.6b/`에 있다.
  번들 구성은 AR128(prefill)과 AR1(decode) 그래프, dsp_arch v68이다.
- Genie로 돌릴 때도 llama.cpp와 같은 ChatML 프롬프트를 쓴다.
  고정 앞부분(시스템 프롬프트와 예시, 약 410토큰)의 KV는 `GENIE_DIALOG_SENTENCE_REWIND`로 재사용한다.
  관련 코드는 `src/slm/slm.cpp`의 `init_genie()`, `infer_genie()`다.

## 실험 방법

- **입력:** MOT17 학습 시퀀스를 원래 fps 그대로 영상으로 만들어 카메라 대신 넣었다.
  - 30 fps: MOT17-02, 04, 09
  - 14 fps: MOT17-05
  - 10, 11, 13은 시간 관계로 측정하지 않았다.
- **해상도:** 1280×720. 이 보드의 `v4l2h264dec`는 640×480에서는 재생이 멈추고, 1920×1080에서는 되감기(seek)에서 멈춘다.
  4:3인 MOT17-05는 좌우에 검은 여백을 넣었다 (`scripts/make_mot17_videos.sh`).
- **회차:** 배치마다 3회, 회차당 60 s이고, 앞 10 s는 워밍업으로 뺐다.
  시간에 따른 발열 차이가 한 배치에 몰리지 않도록, 배치끼리 회차를 섞어서 돌렸다. ToF는 껐다.
- **값:** 회차별 p50의 중앙값.
  - 처리 fps = 워밍업 뒤 정렬까지 끝난 프레임 수 ÷ 측정 시간. YOLOX와 MiDaS가 모두 끝난 프레임만 센다.
  - 카메라→정렬 = 카메라 타임스탬프부터 검출·깊이·거리 정렬이 끝날 때까지.
  - 카메라→SLM 끝 = 그 프레임의 장면으로 SLM 문장이 끝날 때까지.
- **온도:** `scripts/thermal_log.py`가 1초마다 온도, 클럭 상한, GPU throttling을 기록했다.

## 실행 방법

```bash
# 0) 빌드 (pipeline/ 과 같음 + TFLite C 라이브러리, libGenie)
cmake -S . -B build -G Ninja && cmake --build build -j4
# 1) 입력 영상과 링크 (제출본 맨 위 폴더에서 한 번): MOT17 받기·720p 변환, models/third_party/data 링크
(cd ../.. && scripts/setup_datasets.sh mot17 && scripts/link_experiments.sh)
# 1-1) GPU/CPU 비전용 TFLite 받기 (AI Hub v0.67.0, 약 190 MB, sha256 확인)
scripts/fetch_tflite.sh
# 2) 한 번 실행해 보기
python3 run.py --video data/mot17/MOT17-09.mp4 --no-tof --vision gpu --slm npu --duration 60
# 3) 전체 측정: 시퀀스 × 배치 × 3회 (이미 끝난 회차는 건너뜀)
CONFIGS="npu:gpu gpu:gpu cpu:cpu npu:npu gpu:npu" scripts/bench_mot17_all.sh 02 04 05 09
# 4) 표 다시 만들기, 그래프 그리기
python3 scripts/bench_devices.py --report-only --out results/mot17/MOT17-02
python3 scripts/plot_latency.py <출력 폴더>   # latency_device_30fps.png, _14fps.png, latency_device.png
```

## 결과 (`results/mot17/README.md`, 시퀀스별 `results/mot17/MOT17-XX/comparison.md`)

| 배치 | 처리 fps (입력 30 / 14) | 카메라→정렬 p50 | YOLOX / MiDaS 실행 | SLM 호출 p50 | 카메라→SLM 끝 p50 |
|---|---|---|---|---|---|
| **기존 (비전 NPU, SLM GPU)** | **30.0 / 14.0** | **17–18 ms** | 9–10 / 5.4 ms | 1.28–1.79 s | 1.39–1.83 s |
| Only NPU | 9.3–11.1 / 9.8 | 65–121 ms | 50–64 / 36–65 ms | 1.01–1.41 s | 1.14–1.58 s |
| 비전 GPU + SLM NPU | 5.3–5.5 / 5.4 | 334–356 ms | 170–176 / 173–186 ms | 1.10–1.11 s | 1.58–1.63 s |
| Only GPU | 6.4–6.8 / 7.1 | 227–247 ms | 126–129 / 111–122 ms | 3.37–3.53 s | 3.74–3.92 s |
| Only CPU | 1.5–1.6 / 1.6 | 1208–1311 ms | 608–664 / 329–377 ms | 8.95–10.3 s | 10.6–11.8 s |

30 fps 시퀀스(02, 04, 09)를 묶은 발표용 값(`plot_latency.py`)은 아래와 같다.

| 배치 | 카메라→정렬 | 카메라→SLM 끝 |
|---|---|---|
| Only CPU | 1,301 ms | 11.4 s (Ours의 7.3배) |
| Only GPU | 246 ms | 3.8 s (2.4배) |
| Ours | 17 ms | 1.6 s |

- **입력 fps를 그대로 처리한 것은 기존 배치뿐이다.** 다른 배치는 프레임의 63–95%를 버린다.
- **Only NPU에서는 비전과 Qwen이 HTP 하나를 번갈아 쓴다.** 그래서 비전 실행이 약 6배 느려진다 (YOLOX 9.8 → 64 ms, p95 약 390 ms = AR128 prefill 1회 대기).
- **비전 GPU + SLM NPU는 Only GPU보다도 비전이 느리다.** SLM 없이 GPU 비전만 돌리면 91 ms인데, 이 배치에서는 170 ms 이상이다.
  Genie의 poll 설정은 원인이 아니었다(꺼도 같음). NPU decode와의 DRAM 대역폭 경쟁으로 추정한다.
- **SLM만 놓고 보면 NPU(Genie)가 가장 빠르다** (호출 약 1.0–1.1 s). 하지만 비전과 같이 돌리면 비전이 크게 느려진다.
  그래서 최종 파이프라인은 비전 NPU + SLM GPU로 정했다.
- **쓰로틀링은 없었다.** 46분 동안 CPU와 GPU 클럭 상한이 한 번도 내려가지 않았다.
  최고 온도는 CPU 97.8°C(Only CPU 회차), GPU 74.4°C이고, CPU passive trip인 110°C까지 약 12°C 여유가 있었다.

### 예비 측정을 뺀 이유

MOT17 전에 보행 테스트 영상(`test1.mp4`)을 720p로 줄여 기존, Only GPU, Only CPU 세 배치만 예비로 측정했었다.
테스트 영상을 제출본에서 빼면서 이 예비 측정 결과도 뺐다. 같은 비교를 MOT17 본 측정이 다섯 배치 모두로 하고 있고, 예비 측정의 배치 간 빠르기 순서(기존 < Only GPU < Only CPU)도 본 측정과 같았다.

## 폴더 구성

| 경로 | 내용 |
|---|---|
| `src/`, `include/`, `CMakeLists.txt`, `run.py` | 파이프라인. `pipeline/`에서 바뀐 곳은 `src/tflite/` (GPU/CPU 비전), `src/slm/slm.cpp` (Genie NPU SLM), `run.py`의 `--vision`, `--slm` |
| `configs/pipeline.json` | `devices.vision`, `devices.slm`, `slm.npu_bundle` |
| `scripts/bench_devices.py` | 배치별 반복 실행, 온도 기록, 표 (`comparison.md/csv`) |
| `scripts/bench_mot17_all.sh` | MOT17 시퀀스 × 배치 전체 측정 |
| `scripts/make_mot17_videos.sh` | MOT17 이미지 → 1280×720 영상 |
| `scripts/thermal_log.py` | 온도, 클럭 상한, GPU throttling 1초 간격 기록 |
| `scripts/plot_latency.py` | 발표용 막대 그래프 |
| `scripts/fetch_tflite.sh`, `models/tflite/SHA256SUMS` | GPU/CPU 비전용 AI Hub float TFLite 받기와 sha256 |
| `docs/NPU_SLM_HANDOFF.md` | NPU용 Qwen 번들 제작 요청서 |
| `models/slm_npu/qwen3-0.6b/` | Genie 번들 설정, 토크나이저, SHA256SUMS |
| `results/mot17/` | 본 측정: 시퀀스별 `<배치>/trial<N>/` (`summary.json`, `timing.json`), `comparison.md/csv`, 온도 csv (회차별 원본 기록 `events.jsonl`, `stdout/stderr.log`, `config.json`은 `experiments/raw_logs.tar.xz`에 압축해 두었다. 저장소 맨 위에서 `tar -xJf experiments/raw_logs.tar.xz`로 풀면 이 자리에 생긴다). `plot_latency.py`는 `summary.json`만 읽는다. `bench_devices.py --report-only`는 SLM 판정 개수를 `events.jsonl`에서 세므로 먼저 압축을 풀어야 한다 |

배치 폴더 이름은 `<비전>_<SLM>` 형식이다: `npu_gpu`(기존), `npu_npu`, `gpu_npu`, `gpu_gpu`, `cpu_cpu`.

## 제출본에서 뺀 것

| 항목 | 크기 | 다시 만드는 법 |
|---|---|---|
| `models/slm_npu/qwen3-0.6b/qwen3_0_6b_w8a16_cl1024.bin` | 939 MB | QAIRT 2.46으로 다시 생성 (`docs/NPU_SLM_HANDOFF.md`). sha256은 `SHA256SUMS`에 있음 |
| `models/tflite/*.tflite`, `models/tflite/cache/` 내용 | 약 200 MB | `scripts/fetch_tflite.sh`가 AI Hub v0.67.0에서 받고 `models/tflite/SHA256SUMS`로 확인. cache는 첫 실행 때 GPU delegate가 만듦 |
| `data/` (MOT17 영상) | 81 MB | 제출본 맨 위의 `scripts/setup_datasets.sh mot17`이 `datasets/`에 만들고, `scripts/link_experiments.sh`가 `data/`로 링크 (`DATASETS.md`) |
| `build/` | | 빌드하면 생김 |
| `models/context`, `models/slm`, `third_party` | | `pipeline/`의 것을 `scripts/link_experiments.sh`가 링크 |
