# 센서 도구

[환경 설정](../ENVIRONMENT.md) 1·3단계 후 최상위 폴더에서 ToF 녹화 도구를 빌드한다.

```bash
cmake -S sensor_runtime/tof_experiment -B sensor_runtime/tof_experiment/build
cmake --build sensor_runtime/tof_experiment/build -j4
```

센서 하나는 한 번에 한 프로그램에서 사용한다.

- [사람 거리 측정](../experiments/person_distance/README.md)
- [ToF 단독 측정](tof_experiment/accuracy/README.md)
- [레이더 뷰어](mmwave_experiment/radar-combined/README.md)
- [카메라·레이더 융합](mmwave_experiment/radar-camera-fusion/README.md)

## 폴더 구성

| 경로 | 설명 |
|---|---|
| `mmwave_experiment/` | TI IWRL6432BOOST 레이더 구동 및 데이터 처리 |
| `mmwave_experiment/pymmw-iwrl6432/` | 레이더 UART 통신, 데이터 파싱 및 센서 설정 |
| `mmwave_experiment/radar-combined/` | 레이더 기반 사람 추적 및 정지 반사 시각화 |
| `mmwave_experiment/radar-camera-fusion/` | 레이더와 카메라 좌표 정렬 및 객체 연결 |
| `tof_experiment/` | VL53L7CX ToF 센서 구동 및 거리 데이터 수집 |
| `tof_experiment/accuracy/` | ToF 거리 정확도 측정 및 분석 |
| `tof_experiment/captures/` | ToF 녹화 데이터 저장 경로 |