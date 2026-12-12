# 보행 보조 파이프라인 (rubikpi-multimodel-v2, 최종본)

시각장애인 보행자에게 앞의 사람과 물체를 짧은 문장으로 알려 주는 온디바이스 파이프라인이다. Rubik Pi 3 한 대에서 돌아간다.

- 카메라 프레임마다 NPU에서 YOLOX-S(검출)와 MiDaS(깊이)를 돌린다. 두 모델 모두 W8A8이고, 공유 버퍼를 써서 CPU 복사를 줄였다.
- 검출 결과에 ToF와 레이더 거리를 맞춰 붙인다.
- 추적 결과와 움직임을 장면 JSON으로 만들고, 이것을 GPU의 Qwen3-0.6B(llama.cpp)에 넣어 안내 문장을 만든다.
- 가까운 위험은 SLM을 기다리지 않고 CPU 규칙으로 바로 경고한다.

이전 버전(rubikpi-multimodel)의 카메라, NPU(3모델 비동기), 슬롯 버퍼, ToF, 레이더, Latest-Only 구조는 그대로 쓴다. 장면을 안내로 바꾸는 부분만 다시 구현했다.
세팅 방법(패키지, `third_party/`, `models/`, 레이더)은 맨 위 `ENVIRONMENT.md`에 있다.

```bash
cmake -S . -B build -G Ninja && cmake --build build -j4
python3 run.py                 # CLI 출력만: [SLM] 안내, [CPU] 긴급 경고 (Ctrl+C 종료)
python3 run.py --demo          # + 웹 시각화 (PC: ssh -N -L 8991:127.0.0.1:8991 ubuntu@BOARD_IP → http://127.0.0.1:8991/)
python3 run.py --duration 60 --no-radar
python3 run.py --demo --ffnet      # FFNet 분할 모델까지 실행 (기본은 꺼짐: 장면 판단에 쓰지 않고 NPU 시간만 차지)
./build/unit_tests             # 추적·움직임·긴급 경고·SLM 입력 (하드웨어 불필요)
./build/unit_tests --slm       # 예시 장면으로 SLM 응답·지연 확인 (GPU)
```

흐름 (정렬 스레드): NPU 출력 + ToF/레이더 정렬 → 객체 거리(박스에 걸친 ToF 블록 평균 → 레이더 → MiDaS 환산) → Tracker(객체 번호) → 약 0.7 s 전 프레임과 비교한 움직임(new/approaching/receding, moving left/right) → CPU 긴급 경고 / Latest-Only → SLM.

- YOLOX 점수 > 0.70 인 객체는 모두 SLM 입력에 들어감 (`{"objects":[{"id","class","dir","dist_m","motion","moving"}]}`, 가까운 순)
- CPU 긴급: 1.5 m 안 객체가 새로 나타나거나 0.7 s 사이 0.5 m 이상 가까워짐, 또는 중앙 ToF 1 m 안이 갑자기 나타남. SLM을 기다리지 않음
- SLM: 무엇을 말할지/말지(none) 모두 SLM이 결정. 출력 후처리는 오래된 장면(3 s)·같은 문장 3 s 내 반복·CPU 경고보다 앞선 장면만 거름
- 기록: `results/run/events.jsonl` (프레임별 객체, SLM 입력/출력/지연), `summary.json`

## 폴더 구성

| 경로 | 내용 |
|---|---|
| `src/main.cpp` | 스레드 구성 (카메라 → NPU → 정렬 → SLM), 측정 기록 |
| `src/camera/` | GStreamer `qtiqmmfsrc` 카메라 입력 (NV12 dma-buf) |
| `src/memory/` | rpcmem 공유 버퍼 (CPU와 NPU가 같은 메모리 사용) |
| `src/qnn/` | QNN HTP 런타임, 모델별 전처리와 후처리, 슬롯 기반 NPU 파이프라인 |
| `src/sensor/` | VL53L7CX ToF 드라이버 (I2C), 10 Hz 수집 스레드 |
| `src/radar/` | 레이더 보조 프로세스(`scripts/radar_observations.py`)와 연결 |
| `src/alignment/` | 검출 박스에 ToF, 레이더, MiDaS 거리 붙이기 |
| `src/temporal/` | 객체 추적(번호), 움직임 판정 |
| `src/alert/` | CPU 긴급 경고 |
| `src/slm/` | llama.cpp로 Qwen3 실행, 프롬프트, 고정 앞부분 KV 재사용, 출력 걸러내기 |
| `src/viewer/`, `viewer/` | `--demo` 웹 시각화 |
| `src/profiling/` | 단계별 지연 기록 (`summary.json`) |
| `configs/pipeline.json` | 모든 설정 (모델 경로, 임계값, ToF·레이더 정렬, SLM) |
| `configs/radar_rig.json` | 레이더 장착 위치, 카메라 내부 파라미터 |
| `tests/unit_tests.cpp` | 하드웨어 없이 도는 단위 테스트 |
| `scripts/prepare_models.sh` | 비전 모델 다운로드와 context binary 생성 |
| `models/manifest.json`, `models/slm_SHA256SUMS` | 모델 파일 출처와 sha256 |
| `third_party/nlohmann`, `third_party/vl53l5cx_uld` | JSON 헤더, ST ToF 드라이버(ULD 1.3.9, BSD-3) + Linux I2C 포팅 |
| `docs/pipeline.svg` | 파이프라인 구조도 (`pipeline_diagram.py`로 생성) |

발표자료의 그래프는 다음 스크립트로 만들었다.
- `assets/latency_device*.png`: `experiments/device_placement/scripts/plot_latency.py`
- `assets/latency_shared_buffer*.png`: `experiments/shared_buffer/scripts/plot_shared*.py`

## 제출본에서 뺀 것

| 항목 | 크기 | 준비 방법 |
|---|---|---|
| `models/context/*` (YOLOX, MiDaS, FFNet context binary와 다운로드 파일) | 약 160 MB | `bash scripts/prepare_models.sh` |
| `models/slm/Qwen3-0.6B-Q8_0.gguf` | 610 MB | Hugging Face에서 받기 (`ENVIRONMENT.md` 3.3) |
| `third_party/llama.cpp` | 348 MB | 커밋 `e300919`을 받아 OpenCL로 빌드 (`ENVIRONMENT.md` 3.2) |
| `third_party/sysroot`, `third_party/debs` | 27 MB | `apt-get download`로 받아서 압축만 풀기 (`ENVIRONMENT.md` 3.2) |
| `build/` | 69 MB | 빌드하면 생김 |
