# 카메라·레이더 융합

레이더 트랙을 카메라 영상에 투영해 YOLOX의 사람 검출 박스와 연결한다. [환경 설정](../../../ENVIRONMENT.md) 1–3단계 후 최상위 폴더에서 실행한다.

```bash
(cd sensor_runtime/mmwave_experiment && python3 -B radar-camera-fusion/run.py)
```

8990번 포트를 전달하고 [뷰어](http://127.0.0.1:8990/)를 연다. 카메라와 레이더 설정은 `demo.json`에 있다.

## 파일 구성

| 파일 | 설명 |
|---|---|
| `run.py` | 카메라·레이더 융합 프로그램 실행 |
| `camera.cpp` | 카메라 영상 수집 및 YOLOX 객체 검출 |
| `radar.py` | 레이더 데이터 수신 및 처리 |
| `uart_source.py` | UART 기반 레이더 데이터 수집 |
| `fusion.py` | 좌표 변환, 시간 정렬 및 객체 연결 |
| `demo.json` | 카메라, 레이더 및 좌표 보정 설정 |
| `viewer.html` | 실시간 융합 결과 시각화 |
| `test_fusion.py` | 융합 알고리즘 단위 테스트 |
| `CMakeLists.txt` | 카메라 프로그램 빌드 설정 |
| `78-mm-iwrl6432-xds110.rules` | 레이더 USB 장치 접근 설정 |