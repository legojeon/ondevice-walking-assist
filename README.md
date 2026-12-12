# 온디바이스 보행 보조: Rubik Pi 3 멀티모달 파이프라인

<p align="center">
  <img src="docs/figures/demo.gif" width="640" alt="Rubik Pi 3에서 실행한 웹 뷰어 화면: 왼쪽은 YOLOX 검출과 레이더 점, ToF 깊이 격자, 오른쪽은 SLM 안내와 CPU 긴급 경고 기록">
  <br><sub>Rubik Pi 3에서 실제로 실행한 화면 (<code>python3 run.py --demo</code>의 웹 뷰어). 왼쪽은 검출과 레이더 점, ToF 깊이, 오른쪽은 SLM 안내와 CPU 긴급 경고 기록이다.</sub>
  <br><sub>원본 화질 영상: <a href="https://youtu.be/OHHCo93A07s">YouTube</a></sub>
</p>

시각장애인 보행자에게 앞에 있는 사람과 물체가 무엇인지, 어디에 있는지, 얼마나 먼지를 짧은 문장으로 알려 주는 시스템이다.
Rubik Pi 3(Qualcomm QCS6490) 한 대 안에서 모두 돌아가고, 클라우드는 쓰지 않는다.
카메라, ToF, mmWave 레이더 세 가지 센서를 쓰고, NPU, GPU, CPU에 일을 나눠 맡긴다.

<p align="center">
  <img src="docs/figures/pipeline_overview.png" width="900" alt="시스템 파이프라인: 카메라 → NPU YOLOX-S, MiDaS → CPU 정렬 → Latest-only 큐 → GPU Qwen3-0.6B → 안내 문장, ToF와 레이더는 CPU 정렬로, CPU 규칙 경고는 바로 출력">
</p>

카메라 프레임(1280×720)은 NPU에서 YOLOX-S(검출)와 MiDaS(깊이)를 거친다. 두 모델 모두 W8A8이고, CPU와 NPU는 공유 버퍼를 쓴다.
CPU는 그 결과에 ToF 8×8과 60 GHz 레이더 거리를 맞춰 붙이고, 물체를 추적해 움직임을 판단한다.
가까운 위험은 CPU 규칙이 바로 경고한다. 일반 장면은 Latest-only 큐를 거쳐 GPU의 Qwen3-0.6B(llama.cpp)가 안내 문장으로 만든다.

이 폴더 하나로 처음부터 다시 만들 수 있다. 보드의 다른 폴더나 홈 경로에 기대지 않는다.
경로는 모두 이 폴더 기준 상대 경로다. 밖에서 가져오는 것은 공개 다운로드(모델, 데이터셋, llama.cpp)와 apt 패키지뿐이다.

## 문서

| 파일 | 내용 |
|---|---|
| `README.md` | 이 문서: 전체 구성, 각 파일의 목적, 재현 순서, 실험 요약 |
| `ENVIRONMENT.md` | 실험 환경 (보드, 센서, SDK 버전)과 보드 세팅 순서 (패키지, 외부 소스, 모델, 레이더, ToF, 빌드) |
| `DATASETS.md` | 데이터셋별 출처, 버전, 크기, 쓰는 실험, 받는 방법, 실험 사이 파생 데이터의 순서 |
| 각 폴더의 `README.md` | 그 폴더의 목적, 실험 방법, 실행 명령, 결과, 폴더 구성, 빠진 파일을 다시 만드는 법 |

## 폴더와 파일의 목적

### 최종 시스템

| 경로 | 목적 |
|---|---|
| `pipeline/` | **최종 파이프라인** (rubikpi-multimodel-v2). 발표에서 보인 시스템이다 |
| `pipeline/src/`, `pipeline/include/` | C++ 본체: 카메라 입력, NPU 비동기 실행(공유 버퍼), ToF·레이더 정렬, 추적, 긴급 경고, SLM 안내 |
| `pipeline/configs/` | 모든 설정. `pipeline.json`은 모델 경로, 임계값, 정렬, SLM이고, `radar_rig.json`은 레이더 장착 위치와 카메라 파라미터 |
| `pipeline/run.py` | 실행 진입점 (`--demo`, `--duration`, `--no-radar` 등) |
| `pipeline/tests/` | 하드웨어 없이 도는 단위 테스트 (추적, 움직임, 긴급 경고, SLM 입력) |
| `pipeline/scripts/prepare_models.sh` | YOLOX, MiDaS, FFNet을 AI Hub에서 받아 QAIRT 2.46 context binary로 변환 |
| `pipeline/scripts/radar_observations.py` | 레이더 보조 프로세스. 파이프라인이 띄운다 |
| `pipeline/models/` | 모델 출처와 sha256 (`manifest.json`, `slm_SHA256SUMS`). 모델 파일은 세팅 때 받는다 |
| `pipeline/third_party/` | ToF 드라이버(ST ULD + Linux I2C 포팅), JSON 헤더. llama.cpp와 GStreamer 헤더는 세팅 때 받는다 |
| `pipeline/viewer/` | `--demo` 웹 시각화 |
| `pipeline/docs/` | 파이프라인 구조도 |
| `docs/figures/` | 데모 GIF(`demo.gif`), 파이프라인 그림(`pipeline_overview.png`, 발표 7쪽), 발표와 보고서에 쓴 실험 그래프(장치 배치, 공유 버퍼, 사람 거리)와 파이프라인 출력 예시. 그래프 스크립트의 기본 출력 위치다. 발표자료 pptx는 저장소에 넣지 않았다 |
| `sensor_runtime/mmwave_experiment/` | 레이더(TI IWRL6432) UART 파서, 레이더 서버, 레이더→카메라 좌표 변환, 레이더 설정 파일. 파이프라인과 사람 거리 실험이 쓴다 |
| `sensor_runtime/tof_experiment/` | ToF 단독 녹화 도구(`tof_stream`)와 정확도 분석 코드. 사람 거리 실험이 쓴다 |

### 실험 (모두 `experiments/` 아래)

| 경로 | 목적 | 최종 시스템에 반영된 것 |
|---|---|---|
| `detection_model/` | 검출 모델 후보를 NPU 지연, CamVid 정확도, 영상 안정성으로 비교 | YOLOX-S W8A8 |
| `depth_model/` | 깊이 모델 후보를 NPU 지연, DA-2K 정확도, 영상 안정성으로 비교 | MiDaS W8A8 (속도 때문) |
| `segment_model/` | 분할 모델 8개를 NPU 지연, CamVid mIoU, 인도 판별로 비교 | FFNet-78S-LowRes, 기본은 꺼짐 |
| `person_distance/` | 0.6–3.0 m에 선 사람의 거리를 ToF와 레이더로 동시에 재서 정확도 비교 (직접 녹화한 데이터 포함) | 거리 우선순위: ToF → 레이더 → MiDaS |
| `device_placement/` | 비전과 SLM을 CPU, GPU, NPU에 다섯 가지로 배치해 지연, 처리 fps, 발열 비교 | 비전 NPU + SLM GPU |
| `shared_buffer/` | 공유 버퍼를 끈 경우와 지연을 단계별로 비교 | 공유 버퍼 사용 |

실험 폴더마다 들어 있는 것:
- `README.md`: 무엇을 위해, 어떻게 돌렸는지
- 실험 코드: `*lab/`, `scripts/`, 또는 파이프라인 복사본
- `results/`: 측정 원본과 표

모델 선정 실험 세 개의 `REPORT.md`(와 `EXPERIMENT_DESIGN.md`)는 실험 당시 쓴 상세 보고서다. 그 안의 경로는 당시 보드 기준이다.
`device_placement`와 `shared_buffer`는 `pipeline/`을 복사해 장치 선택이나 공유 버퍼 끄기만 더한 것이다.

### 실험이 함께 쓰는 것

| 경로 | 목적 |
|---|---|
| `common/qnn_bridge/` | 모델 선정 실험 세 개가 Python(ctypes)으로 부르는 QNN HTP 실행 라이브러리. 소스 `qnn_bridge.cpp`, 빌드는 `build.sh` |
| `common/coco80.json` | COCO 80 클래스 이름 (검출 실험) |
| `assets/team_models/` | 팀이 만든 모델 파일. 공개 다운로드로 다시 만들 수 없어서 넣었다(AI Hub 공개 릴리스와 대조한 결과는 `assets/team_models/README.md`). YOLOv8n W8A16 (기존 기준선), DAv2-Small W8A16, MiDaS W8A8, YOLO11n W8A8의 context binary와, YOLO11n W8A16, float IO의 DLC. sha256은 `SHA256SUMS` |
| `datasets/` | 데이터셋을 두는 곳. 제출본에는 비어 있고, `scripts/setup_datasets.sh`로 받는다 |
| `scripts/setup_datasets.sh` | CamVid, DA-2K, MOT17을 받아 정리하고, MOT17을 720p 영상으로 바꾼다. 영상 측정은 모든 실험이 MOT17 시퀀스 4개(02, 04, 05, 09)를 쓴다 |
| `scripts/prepare_quality_data.py` | CamVid, DA-2K를 고정된 리비전으로 받아 sha256 목록을 만든다 (`setup_datasets.sh`가 부름) |
| `scripts/link_experiments.sh` | `device_placement`, `shared_buffer`가 `pipeline/`의 모델·외부 라이브러리와 `datasets/`의 영상을 쓰도록 링크를 만든다 |
| `requirements-tools.txt` | 그래프와 DA-2K 준비에 쓰는 Python 패키지 (matplotlib, Pillow) |
| `experiments/raw_logs.tar.xz` | 장치 배치, 공유 버퍼 실험의 회차별 원본 기록 357개 (`events.jsonl`, `stdout/stderr.log`, `config.json`, 실행 로그, 82 MB → 2.8 MB). 저장소 맨 위에서 `tar -xJf experiments/raw_logs.tar.xz`로 풀면 원래 위치에 생긴다 |

## 처음부터 재현하는 순서

```bash
# 1) 보드 세팅: apt 패키지, third_party(llama.cpp, GStreamer 헤더), 모델, 레이더 udev   → ENVIRONMENT.md 3장
# 2) 최종 파이프라인
cd pipeline && cmake -S . -B build -G Ninja && cmake --build build -j4
./build/unit_tests && python3 run.py --duration 30 && cd ..
# 3) 실험 공통
python3 -m venv .venv-tools && .venv-tools/bin/pip install -r requirements-tools.txt
PYTHON=.venv-tools/bin/python scripts/setup_datasets.sh     # → datasets/   (DATASETS.md)
common/qnn_bridge/build.sh                                  # 모델 선정 실험용
scripts/link_experiments.sh                                 # device_placement, shared_buffer용
experiments/device_placement/scripts/fetch_tflite.sh        # 장치 배치 비교의 GPU/CPU 비전 TFLite
# 4) 실험: 각 experiments/<이름>/README.md 의 "실행 방법"
#    모델 선정은 segment_model → detection_model → depth_model 순서 (서로의 중간 결과를 씀)
```

재현 확인: 새로 복사한 제출본에서 아래 순서로 다시 돌렸다.
1. `experiments/detection_model/scripts/prepare_models.sh` (AI Hub에서 받아 변환)
2. `scripts/setup_datasets.sh camvid`
3. `detlab/eval_camvid.py yolox_s_w8a8`

결과는 YOLOX-S W8A8 CamVid mAP50 0.459로, 제출한 결과와 같았다.
`fetch_tflite.sh`로 받은 TFLite 3개도 측정에 쓴 파일과 sha256이 같았다.

## 실험 요약

영상 지연·안정성은 모든 실험이 같은 MOT17 시퀀스 4개(02, 04, 05, 09)로 쟀다.

| 실험 | 질문 | 결과 |
|---|---|---|
| 검출 모델 | 기존 YOLOv8n W8A16을 바꿀까 | **YOLOX-S W8A8** 채택. 전체 지연 p50 14.1 ms (기존 27.2 ms의 약 절반). CamVid mAP50은 0.459로 기존 0.449와 비슷. HTP v68에서는 W8A16이 W8A8보다 약 2.2배 느림 |
| 깊이 모델 | Depth Anything V2와 MiDaS 중 무엇을 쓸까 | 정확도는 DAv2-Small W8A16이 높음 (DA-2K 0.940 대 0.729). 하지만 NPU 99 ms 대 8 ms라 최종 파이프라인은 **MiDaS W8A8**을 씀 |
| 분할 모델 | 인도와 차도를 나눌 수 있을까 | FFNet-78S-LowRes가 가장 나음 (CamVid mIoU 0.755, NPU 33.5 ms). 하지만 Cityscapes 후보는 보행자 시점의 인도를 대부분 차도로 판정하고, SegFormer는 차도를 거의 예측하지 않아서, 최종 파이프라인에서는 **기본으로 끔** |
| 사람 거리 | 센서별로 사람까지의 거리가 얼마나 정확할까 (0.6–3.0 m) | ToF는 1.8 m까지 검출률 약 99%, 오차 −31 ~ −68 mm. 2.4 m에서는 검출률 21%. 레이더는 3.0 m까지 검출률 78% 이상이지만 오차가 큼. 그래서 **가까우면 ToF, 멀면 레이더, 둘 다 없으면 MiDaS**를 쓴다 |
| 장치 배치 | 비전과 SLM을 어디서 돌릴까 | **비전 NPU + SLM GPU**만 입력 30 fps를 다 처리함. 카메라→정렬 17 ms, 카메라→SLM 문장 1.6 s. Only GPU는 2.4배, Only CPU는 7.3배 느림. 비전과 SLM을 둘 다 NPU에 두면 HTP를 번갈아 써서 비전이 6배 느려짐. 쓰로틀링 없음 |
| 공유 버퍼 | 공유 버퍼가 지연을 얼마나 줄일까 | 끄면 카메라→정렬이 17.3 → 23.4 ms (+35%). 늘어난 6.1 ms 중 6.0 ms가 버퍼 복사와 RGB 변환 단계에서 나옴 |

## 제출본에서 뺀 것

용량 때문에 공개 다운로드나 스크립트로 다시 만들 수 있는 것은 넣지 않았다. 원본 기준 약 6 GB다.
어떻게 다시 만드는지는 각 README의 "제출본에서 뺀 것"에 있다.

| 항목 | 다시 만드는 법 |
|---|---|
| AI Hub 모델 zip과 변환한 context binary | 각 `prepare_models.sh` |
| Qwen3-0.6B GGUF (610 MB) | Hugging Face (`ENVIRONMENT.md` 3.3) |
| llama.cpp, GStreamer sysroot | `ENVIRONMENT.md` 3.2 |
| AI Hub float TFLite (장치 배치 비교의 GPU/CPU 비전) | `experiments/device_placement/scripts/fetch_tflite.sh` (v0.67.0, sha256 확인) |
| 데이터셋 (CamVid, DA-2K, MOT17)과 변환 영상 | `scripts/setup_datasets.sh` |
| 프레임 캐시, 모델 출력 맵(`*.npz`), 결과 시각화 영상(`*.mp4`) | 각 실험의 실행 단계에서 생긴다 |

보드만으로는 다시 만들 수 없는 것이 하나 있다. NPU용 Qwen Genie 번들(939 MB)은 x86 워크스테이션에서 QAIRT 2.46으로 만들어야 한다.
만드는 방법은 `experiments/device_placement/docs/NPU_SLM_HANDOFF.md`에 있고, 설정 파일과 sha256은 넣어 두었다.

## 팀

KAIST AIS.40005 & EE.40016 Introduction to On-device AI (2026 가을학기) 텀 프로젝트, Team 7.

| 이름 | GitHub |
|---|---|
| Sungjeh Oh | [@SungJehOh](https://github.com/SungJehOh) |
| Jaewoo Jeon | [@legojeon](https://github.com/legojeon) |
