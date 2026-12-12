# ToF 거리 오차

[ToF 빌드](../../README.md) 후 센서 정면 1 m에 평평한 표적을 놓는다. 최상위 폴더에서 20초간 측정한다.

```bash
(
cd sensor_runtime/tof_experiment
./build/tof_stream --seconds 20 | python3 -B accuracy/run.py - --truth 1.0 > frames.csv
)
```

`--truth`는 표적까지의 실제 거리(m)다. 터미널에서 요약을, `sensor_runtime/tof_experiment/frames.csv`에서 프레임별 오차를 확인한다.

## 파일 구성

| 파일 | 설명 |
|---|---|
| `record.py` | 기준 거리별 ToF 데이터 녹화 |
| `run.py` | 단일 거리의 측정 오차 및 통계 분석 |
| `sweep.py` | 여러 거리의 측정 오차 및 선형성 분석 |
| `test_accuracy.py` | 거리 분석 기능 단위 테스트 |