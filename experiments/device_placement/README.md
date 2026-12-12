# 장치 배치 비교

비전 모델과 Qwen3-0.6B를 각각 NPU·GPU, GPU·GPU, CPU·CPU에 배치해 처리 FPS와 안내 지연을 비교한다. GPU 비전은 TFLite GPU delegate를 사용하며 ARG_MAX와 CAST는 CPU에서 처리한다.

[환경 설정](../../ENVIRONMENT.md) 1–2단계 후 최상위 폴더에서 실행한다. MOT17 영상 4개를 배치별로 3회씩 측정한다. 회당 60초 중 첫 10초는 제외한다.

```bash
(
set -e
scripts/setup_datasets.sh mot17
scripts/link_experiments.sh
cd experiments/device_placement
scripts/fetch_tflite.sh
cmake -S . -B build -G Ninja
cmake --build build -j4
RUN_DIR=$(mktemp -d results/rerun.XXXXXX)
export RUN_DIR
scripts/bench_mot17_all.sh 02 04 05 09
../../.venv-tools/bin/python scripts/plot_latency.py "$RUN_DIR/plots"
)
```

출력된 `RUN_DIR`의 `MOT17-*/comparison.csv`와 `plots/`를 확인한다. [동봉 결과](results/mot17/README.md)에는 [NPU용 SLM](docs/NPU_SLM_HANDOFF.md) 두 조건의 기록도 포함된다.

## 폴더 구성

| 경로 | 설명 |
|---|---|
| `configs/` | 모델 실행 장치 및 파이프라인 설정 |
| `docs/` | 파이프라인 구조도 및 NPU용 SLM 실행 정보 |
| `include/` | C++ 헤더 파일 |
| `models/tflite/` | CPU·GPU용 비전 모델 저장 경로 및 무결성 검증 파일 |
| `models/slm_npu/` | NPU용 Qwen3 모델 설정 및 토크나이저 |
| [`results/`](results/README.md) | 장치 배치별 추론 결과, 실행 로그 및 온도 기록 |
| `scripts/` | 모델 준비, 장치 배치별 반복 측정 및 그래프 생성 |
| `src/` | 장치 배치 비교용 파이프라인 소스 코드 |
| `tests/` | 파이프라인 단위 테스트 |
| `viewer/` | 실시간 웹 시각화 프로그램 |
| `CMakeLists.txt` | C++ 빌드 설정 |
| `run.py` | 실행 장치 및 입력 영상 설정과 파이프라인 실행 |

공통 소스 코드 구성은 [파이프라인 README](../../pipeline/README.md)를 참고한다.

- `src/qnn/` : QNN 기반 NPU 비전 추론
- `src/tflite/` : TFLite 기반 CPU·GPU 비전 추론
- `src/slm/` : CPU·GPU·NPU별 SLM 추론
