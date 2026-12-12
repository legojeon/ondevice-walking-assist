# Rubik Pi 3 보행 보조 시스템

<p align="center">
  <img src="docs/figures/demo.gif" width="640" alt="Rubik Pi 3에서 실행한 웹 뷰어 화면: 왼쪽은 YOLOX 검출과 레이더 점, ToF 깊이 격자, 오른쪽은 SLM 안내와 CPU 긴급 경고 기록">
  <br><sub>Rubik Pi 3에서 실제로 실행한 화면 (<code>python3 run.py --demo</code>의 웹 뷰어). 왼쪽은 검출과 레이더 점, ToF 깊이, 오른쪽은 SLM 안내와 CPU 긴급 경고 기록이다.</sub>
  <br><sub>원본 화질 영상: <a href="https://youtu.be/OHHCo93A07s">YouTube</a></sub>
</p>

카메라·ToF·레이더로 주변 물체와 거리를 파악해 안내 문장을 생성한다. NPU는 YOLOX-S와 MiDaS, GPU는 Qwen3-0.6B를 실행하고 CPU는 센서 정렬과 긴급 경고를 담당한다.

<p align="center">
  <img src="docs/figures/pipeline_overview.png" width="900" alt="시스템 파이프라인: 카메라 → NPU YOLOX-S, MiDaS → CPU 정렬 → Latest-only 큐 → GPU Qwen3-0.6B → 안내 문장, ToF와 레이더는 CPU 정렬로, CPU 규칙 경고는 바로 출력">
</p>

카메라 프레임(1280×720)은 NPU에서 YOLOX-S(검출)와 MiDaS(깊이)를 거친다. 두 모델 모두 W8A8이고, CPU와 NPU는 공유 버퍼를 쓴다.
CPU는 그 결과에 ToF 8×8과 60 GHz 레이더 거리를 맞춰 붙이고, 물체를 추적해 움직임을 판단한다.
가까운 위험은 CPU 규칙이 바로 경고한다. 일반 장면은 Latest-only 큐를 거쳐 GPU의 Qwen3-0.6B(llama.cpp)가 안내 문장으로 만든다.

## 프로젝트 구성

| 파일 및 폴더 | 설명 |
|---|---|
| `README.md` | 프로젝트 소개 및 실행 순서 |
| `ENVIRONMENT.md` | 하드웨어 구성, 개발 환경 및 설치 방법 |
| `DATASETS.md` | 실험 데이터셋 정보 및 다운로드 방법 |
| `requirements-tools.txt` | 데이터 준비 및 결과 시각화에 필요한 Python 패키지 |
| `pipeline/` | 실시간 보행 보조 시스템 소스 코드 및 실행 프로그램 |
| `pipeline/presentation/` | 최종 발표자료 및 실험 결과 그래프 |
| `docs/figures/` | README의 데모 GIF(`demo.gif`)와 파이프라인 그림(`pipeline_overview.png`, 발표 7쪽) |
| `experiments/` | 실험별 실행 코드 및 측정 결과 |
| `sensor_runtime/` | ToF 및 mmWave 레이더 구동·분석 코드 |
| `assets/team_models/` | 실험에 사용한 모델 바이너리 및 DLC 파일 |
| `common/` | QNN 추론 라이브러리 소스 및 공통 클래스 정보 |
| `datasets/` | 다운로드한 데이터셋 저장 경로 |
| `scripts/` | 데이터셋 다운로드, 전처리 및 실험 환경 구성 스크립트 |
| `experiments/raw_logs.tar.xz` | 장치 배치·공유 버퍼 실험의 회차별 원본 기록 (GitHub 저장소 전용, 82 MB → 2.8 MB). 저장소 맨 위에서 `tar -xJf experiments/raw_logs.tar.xz`로 풀면 원래 위치에 생긴다 |

### 실험 구성

| 폴더 | 실험 내용 |
|---|---|
| `experiments/segment_model/` | 영상 분할 모델 8종의 정확도 및 추론 지연 비교 |
| `experiments/detection_model/` | 객체 검출 모델 4종의 정확도 및 추론 지연 비교 |
| `experiments/depth_model/` | 깊이 추정 모델 3종의 정확도 및 추론 지연 비교 |
| `experiments/person_distance/` | ToF와 mmWave 레이더의 거리별 검출률 및 측정 오차 비교 |
| `experiments/device_placement/` | CPU·GPU·NPU 모델 배치에 따른 처리 속도 및 지연 비교 |
| `experiments/shared_buffer/` | CPU–NPU 공유 버퍼 사용 여부에 따른 단계별 지연 비교 |

각 실험의 실행 방법과 결과는 해당 폴더의 `README.md`에서 확인할 수 있다.

## 실행 순서

모든 명령은 압축을 푼 `rubikpi_walking_assist/`(GitHub에서는 저장소 맨 위)에서 시작한다. 보드에서 실행할 때는 [환경 설정](ENVIRONMENT.md)의 해당 단계부터 진행한다.

| 목적 | 준비 | 실행 |
|---|---|---|
| 실시간 안내 | 1–3단계, 카메라·ToF·레이더 | [데모](pipeline/README.md) |
| 영상 처리 속도와 안내 지연 비교 | 1–2단계, MOT17 | [장치 배치](experiments/device_placement/README.md) · [공유 버퍼](experiments/shared_buffer/README.md) |
| 비전 모델 15개 비교 | 1단계, [데이터 준비](DATASETS.md) | [분할](experiments/segment_model/README.md) → [검출](experiments/detection_model/README.md) → [깊이](experiments/depth_model/README.md) |
| 거리별 검출률과 오차 측정 | 1·3단계, ToF·레이더 | [거리 실험](experiments/person_distance/README.md) |

## PC에서 결과 확인

[발표자료](pipeline/presentation/OnDevice_WalkingAssist_RubikPi3.pptx)와 각 실험의 결과 파일을 바로 열 수 있다. 아래 명령은 동봉한 측정 기록으로 그래프와 거리 표를 새 폴더에 만든다. Ubuntu와 Python 3.12 기준이다.

```bash
(
set -e
python3 -m venv .venv-tools
py=.venv-tools/bin/python
"$py" -m pip install -r requirements-tools.txt
out=$(mktemp -d ./check.XXXXXX)
RUN_DIR=experiments/device_placement/results/mot17 "$py" experiments/device_placement/scripts/plot_latency.py "$out/device"
RUN_DIR=experiments/shared_buffer/results/shared "$py" experiments/shared_buffer/scripts/plot_shared_stacked.py "$out/shared.png"
cp experiments/person_distance/data/20261206/*.jsonl "$out/"
"$py" -B experiments/person_distance/analyze.py "$out"
"$py" -B experiments/person_distance/plot.py "$out"
diff experiments/person_distance/data/20261206/results.csv "$out/results.csv"
echo "$out"
)
```

`diff` 출력이 없으면 거리 표가 일치한다. 그래프는 출력 폴더의 `device/`, `shared.png`, `plots/`에 있다.

## 팀

KAIST AIS.40005 & EE.40016 Introduction to On-device AI (2026 가을학기) 텀 프로젝트, Team 7.

| 이름 | GitHub |
|---|---|
| Sungjeh Oh | [@SungJehOh](https://github.com/SungJehOh) |
| Jaewoo Jeon | [@legojeon](https://github.com/legojeon) |
