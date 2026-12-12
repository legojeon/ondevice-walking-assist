# 장치 배치 결과 폴더

[동봉 결과](mot17/README.md)는 `mot17/`에, 새 측정값은 `rerun.*/`에 저장된다.

`MOT17-02/`, `MOT17-04/`, `MOT17-05/`, `MOT17-09/`는 입력 영상별 측정 결과다.

| 폴더 | 비전 실행 장치 | SLM 실행 장치 |
|---|---|---|
| `npu_gpu/` | NPU | GPU |
| `gpu_gpu/` | GPU | GPU |
| `cpu_cpu/` | CPU | CPU |
| `npu_npu/` | NPU | NPU |
| `gpu_npu/` | GPU | NPU |

각 배치의 `trial1/`–`trial3/`에는 회차별 측정 결과가 저장된다.

| 파일 | 설명 |
|---|---|
| `config.json` | 실행 설정 |
| `events.jsonl` | 프레임별 처리 및 SLM 실행 기록 |
| `summary.json` | 처리 FPS 및 단계별 지연 통계 |
| `timing.json` | 측정 시작 및 종료 시각 |
| `stdout.log`, `stderr.log` | 실행 로그 |

각 영상 폴더의 `comparison.csv`와 `comparison.md`에서 배치별 결과를 비교한다.

GitHub 저장소에는 `config.json`, `events.jsonl`, `stdout.log`, `stderr.log`와 실행 로그를 넣지 않고 `experiments/raw_logs.tar.xz`에 압축해 두었다. 저장소 맨 위에서 `tar -xJf experiments/raw_logs.tar.xz`로 풀면 원래 위치에 생긴다.
