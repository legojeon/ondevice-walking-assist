# 사람 거리 측정

ToF와 레이더로 0.6–3.0 m에 서 있는 사람의 검출률과 거리 오차를 측정한다. [동봉 결과](data/20261206/results.csv)의 레이더 검출률은 반사점 기준이다. 3 m에서 77.5%이며 정지한 사람의 트랙 검출률은 0%다.

[환경 설정](../../ENVIRONMENT.md) 1·3단계와 [ToF 빌드](../../sensor_runtime/README.md)를 마친다. 레이더 녹화에는 `sudo -n` 실행 권한이 필요하다.

센서를 같은 높이와 방향으로 고정한다. 사람이 없는 배경부터 녹화한 뒤, 센서 앞면에서 몸 앞면까지 거리를 맞추고 각 위치에서 20초간 정지한다. 최상위 폴더에서 한 줄씩 실행한다.

```bash
session=$(date +%Y%m%d_%H%M%S)
p=experiments/person_distance
python3 -B "$p/record.py" background --session "$session"
python3 -B "$p/record.py" 0.6 --session "$session"
python3 -B "$p/record.py" 1.2 --session "$session"
python3 -B "$p/record.py" 1.8 --session "$session"
python3 -B "$p/record.py" 2.4 --session "$session"
python3 -B "$p/record.py" 3.0 --session "$session"
python3 -B "$p/analyze.py" "$p/data/$session"
.venv-tools/bin/python -B "$p/plot.py" "$p/data/$session"
echo "$p/data/$session"
```

출력된 폴더에서 `results.csv`와 `plots/`를 확인한다.

## 폴더 및 파일 구성

| 경로 | 설명 |
|---|---|
| `data/20261129/` | 1차 거리 측정 데이터 및 분석 결과 |
| `data/20261206/` | 전체 거리 구간의 측정 데이터 및 최종 분석 결과 |
| `record.py` | ToF와 레이더 데이터 동시 녹화 |
| `analyze.py` | 거리별 검출률 및 측정 오차 분석 |
| `radar_person.py` | 레이더 반사점 기반 사람 거리 추정 |
| `plot.py` | 검출률 및 거리 오차 그래프 생성 |
| `view.py`, `view.html` | 센서 데이터 재생 및 웹 시각화 |

### 측정 데이터 구성

| 경로 | 설명 |
|---|---|
| `tof_*.jsonl` | ToF 원본 측정 데이터 |
| `radar_*.jsonl` | 레이더 원본 측정 데이터 |
| `frames/` | 프레임별 거리 분석 결과 |
| `plots/` | 검출률 및 거리 오차 그래프 |
| `results.csv` | 거리별 센서 성능 비교표 |
| `summary.json` | 센서별 통계 및 선형성 분석 결과 |

전체 거리 실험 재현에는 `data/20261206/`을 사용한다.