# 공유 버퍼 비교

비전은 NPU, Qwen3-0.6B는 GPU에서 실행한다. 공유 시 NV12에서 입력 텐서로 바로 쓰고, 미사용 시 전체 프레임을 RGB로 변환하고 QNN 입출력을 복사한다.

[환경 설정](../../ENVIRONMENT.md) 1–2단계 후 최상위 폴더에서 실행한다. MOT17 영상 4개를 조건별로 3회씩 측정한다. 회당 60초 중 첫 10초는 제외한다.

```bash
(
set -e
scripts/setup_datasets.sh mot17
scripts/link_experiments.sh
cd experiments/shared_buffer
cmake -S . -B build -G Ninja
cmake --build build -j4
RUN_DIR=$(mktemp -d results/rerun.XXXXXX)
export RUN_DIR
scripts/bench_shared_mot17.sh 02 04 05 09
../../.venv-tools/bin/python scripts/plot_shared_stacked.py "$RUN_DIR/stacked.png"
)
```

출력된 `RUN_DIR`의 `MOT17-*/comparison.csv`와 `stacked.png`를 확인한다. [동봉 결과와 집계 기준](results/shared/README.md)

## 폴더 구성

| 경로 | 설명 |
|---|---|
| `configs/` | 공유 버퍼 사용 여부 및 파이프라인 설정 |
| `docs/` | 파이프라인 구조도 및 생성 코드 |
| `include/` | C++ 헤더 파일 |
| `results/shared/` | 공유 버퍼 사용 여부에 따른 측정 결과 및 실행 로그 |
| `scripts/` | 반복 측정, 온도 기록 및 그래프 생성 |
| `src/` | 공유 버퍼 비교용 파이프라인 소스 코드 |
| `tests/` | 파이프라인 단위 테스트 |
| `viewer/` | 실시간 웹 시각화 프로그램 |
| `CMakeLists.txt` | C++ 빌드 설정 |
| `run.py` | 공유 버퍼 및 입력 영상 설정과 파이프라인 실행 |

공통 소스 코드 구성은 [파이프라인 README](../../pipeline/README.md)를 참고한다.

- `src/memory/` : 공유 메모리 할당 및 관리
- `src/qnn/` : 공유 버퍼 사용 여부에 따른 전처리 및 NPU 입출력 처리
- `src/profiling/` : 단계별 지연 측정 및 통계 기록