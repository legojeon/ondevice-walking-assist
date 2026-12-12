# 실시간 보행 안내

[환경 설정](../ENVIRONMENT.md) 1–3단계를 마치고 최상위 폴더에서 실행한다.

```bash
(
set -e
cd pipeline
cmake -S . -B build -G Ninja && cmake --build build -j4
./build/unit_tests
python3 run.py --duration 30
)
```

`[CPU]`는 긴급 경고, `[SLM]`은 안내 문장이다. 설정은 `pipeline/configs/pipeline.json`, 실행 기록은 `pipeline/results/run/`의 `events.jsonl`과 `summary.json`에 있다.

웹 화면은 `python3 pipeline/run.py --demo`로 실행한다. PC에서 `ssh -N -L 8991:127.0.0.1:8991 ubuntu@BOARD_IP`로 연결한 뒤 [뷰어](http://127.0.0.1:8991/)를 연다. 레이더를 연결하지 않으면 `--no-radar`를 붙인다.

## 폴더 구성

| 경로 | 설명 |
|---|---|
| `configs/` | 모델, 센서, 추론 및 파이프라인 설정 |
| `docs/` | 파이프라인 구조도 및 생성 코드 |
| `include/` | C++ 헤더 파일 |
| `models/` | 모델 다운로드 정보, 무결성 검증 파일 및 모델 저장 경로 |
| `presentation/` | 최종 발표자료, 실험 결과 그래프 및 발표자료 생성 코드 |
| `scripts/` | 모델 다운로드·변환 및 레이더 데이터 수집 코드 |
| `src/` | 파이프라인 구현 소스 코드 |
| `tests/` | 파이프라인 기능별 단위 테스트 |
| `third_party/` | 외부 라이브러리 및 센서 드라이버 |
| `viewer/` | 실시간 웹 시각화 프로그램 |
| `CMakeLists.txt` | C++ 빌드 설정 |
| `run.py` | 파이프라인 실행 프로그램 |

### 소스 코드 구성 (`src/`)

| 경로 | 설명 |
|---|---|
| `main.cpp` | 전체 파이프라인 실행 및 스레드 관리 |
| `alert/` | CPU 기반 긴급 경고 처리 |
| `alignment/` | 객체 검출 결과와 깊이·거리 센서 데이터 정렬 및 융합 |
| `camera/` | GStreamer 기반 카메라 영상 수집 |
| `memory/` | CPU–NPU 공유 메모리 할당 및 관리 |
| `profiling/` | 단계별 실행 시간 측정 및 통계 기록 |
| `qnn/` | QNN 기반 비전 모델 전처리, NPU 추론 및 후처리 |
| `radar/` | mmWave 레이더 데이터 수신 및 객체 연결 |
| `sensor/` | ToF 센서 초기화 및 거리 데이터 수집 |
| `slm/` | llama.cpp 기반 Qwen3 추론 및 안내 문장 생성 |
| `temporal/` | 객체 추적 및 시간에 따른 움직임 분석 |
| `viewer/` | 실시간 시각화 데이터 생성 |

`include/`는 `src/`에 대응하는 헤더 파일과 공통 자료구조(`common/`, `scene/`)를 포함한다.