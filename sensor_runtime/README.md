# 센서 실행 코드 (레이더, ToF)

파이프라인과 사람 거리 실험(`experiments/person_distance`)이 쓰는 센서 보조 코드다.
제출본 안의 위치를 그대로 쓴다. 파이프라인 설정과 실험 코드가 이 폴더를 상대 경로로 찾기 때문에, 홈 폴더로 복사할 필요가 없다.

## `mmwave_experiment/` (TI IWRL6432BOOST 레이더)

| 경로 | 내용 |
|---|---|
| `pymmw-iwrl6432/` | UART 프레임 파서 (`source/lib/iwrl6432_uart.py`). 오픈소스 [pymmw](https://github.com/m6c7l/pymmw)(커밋 `3e2841f`)를 IWRL6432용으로 고쳐 씀 |
| `radar-combined/` | 레이더 서버와 웹 뷰어 (포트 8988). 사람 추적과 정지 반사를 함께 냄 |
| `radar-combined/data/desk-sdk-5.5.3.cfg` | 레이더 설정. 프레임 250 ms(4 Hz), 칩 하나에 ADC 128 샘플, 6.25 Msps, 60.5 GHz, 40 MHz/µs |
| `radar-combined/data/*.bin` | 녹화해 둔 UART 데이터. 레이더 없이 재생 시험할 때 씀 |
| `radar-camera-fusion/` | 레이더 점과 추적 결과를 카메라 좌표로 옮기는 코드. 파이프라인의 `scripts/radar_observations.py`가 여기서 가져다 씀. 단독 융합 데모(`run.py`, `demo.json`)는 `sensor_runtime/mmwave_experiment`에서 실행하고, YOLOX 모델은 `pipeline/models/`의 것을 씀 |
| `radar-camera-fusion/78-mm-iwrl6432-xds110.rules` | udev 규칙. ModemManager가 레이더 UART를 잡지 않게 함 |

- 레이더는 USB(XDS110)로 연결하고, 장치 이름은 `/dev/ttyACM0`이다.
- 레이더만 보려면 `cd sensor_runtime/mmwave_experiment && python3 -B radar-combined/run.py`를 실행하고 http://127.0.0.1:8988/ 에 접속한다.
- 제출본에서 뺀 것:
  - `pymmw-iwrl6432/.venv` (170 MB): 웹 뷰어용 matplotlib 등. 파이프라인과 실험에는 시스템 Python과 pyserial만 있으면 된다.
  - `.git`
  - `radar-camera-fusion/build/`: 독립 융합 데모의 카메라 실행 파일. 파이프라인에는 쓰지 않는다.

## `tof_experiment/` (VL53L7CX ToF)

| 경로 | 내용 |
|---|---|
| `tof_stream.cpp`, `CMakeLists.txt` | 센서를 켜고 프레임마다 JSON 한 줄을 출력한다 (8×8 거리, status, sigma, 시각) |
| `tof_zone.py` | zone 선택, 유효 판정, 오차 통계 |
| `accuracy/` | 평평한 표적으로 거리 정확도를 재는 도구와 그 설명 (`accuracy/README.md`) |

빌드할 때는 제출본 `pipeline/`의 ToF 드라이버 소스(`src/sensor/`, `third_party/vl53l5cx_uld`)를 링크한다.

```bash
# 제출본 맨 위 폴더에서
cmake -S sensor_runtime/tof_experiment -B sensor_runtime/tof_experiment/build
cmake --build sensor_runtime/tof_experiment/build -j4
```

I2C는 한 번에 하나의 프로그램만 쓸 수 있다. 파이프라인이 ToF를 쓰는 중이면 `tof_stream`을 실행하지 않는다.
