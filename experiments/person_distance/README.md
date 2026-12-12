# 사람 거리 측정: ToF(VL53L7CX) vs mmWave(IWRL6432)

## 1. 목적

센서 앞 정해진 거리에 사람이 가만히 서 있을 때, 각 센서가 그 사람까지 거리를 얼마나 정확히 재는지 확인한다.

- 비교 대상: ToF(8×8 zone)와 mmWave 레이더(점 구름, 트랙). 두 센서를 **동시에** 녹화해 같은 장면을 비교한다.
- 거리: 0.6 / 1.2 / 1.8 / 2.4 / 3.0 m. 보행 안내에서 "가까운 사람"이 문제가 되는 범위다.
- 지표: 검출률(사람이 잡힌 프레임 비율), 평균 오차(bias), 흔들림(std), RMSE.
- 카메라 경로(YOLOX-S + MiDaS)는 이 실험에서 재지 않는다. 파이프라인(제출본 `pipeline/`, rubikpi-multimodel-v2)은 객체 거리를 ToF → 레이더 → MiDaS 환산 순으로 고르며, 이 실험은 앞의 두 센서를 어디까지 믿을지 정하는 근거다.

## 2. 환경과 장비 배치

| 항목 | 내용 |
|---|---|
| 보드 | Rubik Pi 3 (Qualcomm QCS6490), Ubuntu 24.04 |
| ToF | VL53L7CX, `/dev/i2c-1` 주소 0x29, 8×8, 15 Hz 요청(autonomous) → 실제 11.2–11.3 Hz, FoV 60°. 펌웨어 로딩 약 11.6 s (`*.log`) |
| 레이더 | TI IWRL6432BOOST, `/dev/ttyACM0` 115200 baud. cfg는 제출본 `sensor_runtime/mmwave_experiment/pymmw-iwrl6432/source/mss/iwrl6432-tracking.cfg` (people tracking, 60.5–61.62 GHz, 프레임 250 ms = 4 Hz) |
| 레이더 설정 변경 | 녹화 때 `clutterRemoval 0`으로 바꿔 정지 반사를 남긴다(가만히 선 사람이 지워지지 않게). `--no-static`이면 원래 값 1 |
| 배치 | 두 센서를 같은 방향, 같은 높이(가슴 높이 권장)에 고정. 실제 높이와 두 센서 간격은 기록되지 않았다 |
| 참값 | 센서 앞면 → 몸 앞면(가슴·배) 수평 거리. 줄자로 재고 바닥에 테이프 표시 |
| 녹화 | 거리마다 20 s, 센서 정면을 보고 가만히 선다. 먼저 사람 없는 빈 방(`background`)을 녹화 |

**세션 비교** (시각은 각 `*.log` 첫 줄)

| | 20261129 | 20261206 |
|---|---|---|
| 녹화 순서 | 0.6, 1.2 (05:59–06:00) → 1.8 (06:15) → background (06:18) | background (04:53) → 0.6 → 1.2 → 3.0 → 2.4 → 1.8 (05:11) |
| 원본 jsonl | background, 0.6, 1.2, 1.8만 남음. 2.4, 3.0 원본은 없다 | background + 5개 거리 모두 있음 |
| ToF 유효 zone | status 5, 6, 9, 10 (당시 분석 기본값, `summary.json`의 `statuses`) | status 5만 (현재 기본값) |
| 그래프 | 없음 | `plots/` 있음 |

20261129의 `results.csv`에는 2.4/3.0 m 행이 있지만, 그 원본 파일은 이후 지워져 다시 계산할 수 없다. 지금 `analyze.py data/20261129`를 다시 돌리면 status 5 기준으로 3개 거리만 남은 표로 **덮어쓴다**.

## 3. 실행 방법

준비
- 센서 코드는 제출본 `sensor_runtime/`에 있고, 이 폴더의 스크립트가 제출본 안의 위치를 바로 찾는다. 홈 폴더로 복사할 필요가 없다 (`sensor_runtime/README.md`).
  - `sensor_runtime/tof_experiment/build/tof_stream`: ToF 녹화 (`record.py`)
  - `sensor_runtime/tof_experiment/tof_zone.py`, `sensor_runtime/tof_experiment/accuracy/run.py`: ToF 분석 (`analyze.py`, `view.py`, `radar_person.py`)
  - `sensor_runtime/mmwave_experiment/pymmw-iwrl6432/source/lib/iwrl6432_uart.py`: 레이더 녹화. cfg 기본값은 `pymmw-iwrl6432/source/mss/iwrl6432-tracking.cfg`
- `tof_stream`을 먼저 빌드한다. 제출본 맨 위 폴더에서 실행한다. CMake는 ToF 드라이버 소스로 제출본 `pipeline/`을 기본값으로 쓴다.
  ~~~bash
  cmake -S sensor_runtime/tof_experiment -B sensor_runtime/tof_experiment/build && cmake --build sensor_runtime/tof_experiment/build
  ~~~
- 그래프(3단계)는 matplotlib가 필요하다. 제출본 맨 위에서 `python3 -m venv .venv-tools && .venv-tools/bin/pip install -r requirements-tools.txt`로 설치하고 그 Python으로 `plot.py`를 돌린다. 녹화와 분석은 시스템 python3로 된다.
- 다른 프로그램을 끈다: 카메라 정렬 페이지(`tof_camera_overlay_hires.py`), 레이더 뷰어(`radar-combined`, `radar-camera-fusion`), `tof_stream` 등. I²C와 UART는 한 프로그램만 쓸 수 있다.
- 레이더가 "already streaming"으로 거부하면 IWRL6432 보드의 RESET 버튼을 누르고 다시 실행한다. 레이더는 `sudo -n`으로 실행되므로 암호 없는 sudo가 필요하다.
- 먼저 ToF가 사람 쪽을 보는지 확인한다. 당시에는 카메라 정렬 페이지 `tof_camera_overlay_hires.py`로 확인했다. 이 도구는 제출본에 없으므로 `record.py --demo` 화면으로 대신 확인할 수 있다. 이전에 ToF가 1 m 앞 사람을 못 잡은 적이 있다(유효 zone이 거의 없고 1.5 m 이상 값만 나옴).

아래 명령은 이 폴더(`experiments/person_distance`) 기준이다.

~~~bash
cd experiments/person_distance          # 제출본 맨 위 폴더에서

# 1) 녹화 (세션 폴더 기본값은 오늘 날짜 data/YYYYMMDD). 한 번에 약 35 s
python3 -B record.py background         # 사람은 시야 밖으로
python3 -B record.py 0.6                # "Recording ... stand still"이 뜨면 서 있는다
python3 -B record.py 1.2
python3 -B record.py 1.8
python3 -B record.py 2.4
python3 -B record.py 3.0

# 2) 분석 → results.csv, summary.json, frames/*.csv, 표와 선형성 출력
python3 -B analyze.py data/20261206

# 3) 그래프 → plots/detection_rate.png, plots/distance_error.png (matplotlib 필요, 위 venv)
../../.venv-tools/bin/python3 -B plot.py data/20261206

# 4) 녹화 재생 화면 (브라우저, 반복 재생)
python3 -B view.py data/20261206 2.4 --speed 2
# PC에서: ssh -N -L 8992:127.0.0.1:8992 ubuntu@BOARD_IP → http://127.0.0.1:8992/
~~~

| `record.py` 옵션 | 뜻 |
|---|---|
| `--seconds 30` | 녹화 길이 (기본 20, 3–120) |
| `--session 20261129_b` | 저장 폴더. 같은 거리 파일은 덮어쓰므로 남기려면 새 폴더를 쓴다 |
| `--tof-only` / `--radar-only` | 센서 하나만 녹화 (그 센서 파일만 덮어씀) |
| `--no-static` | 레이더 정지 반사 제거를 켬. 가만히 선 사람이 사라질 수 있다 |
| `--demo` | 녹화 중 실시간 화면(`view.py --follow`). Enter를 누를 때까지 남는다 |

- `analyze.py` 세부 조정: ToF `--tof-accept-status`, `--tof-bg-margin-m`, `--tof-cluster-m`, `--tof-min-zones`, 레이더 `--half-width`, `--y-max`, `--cluster-m`, `--min-points`, `--clutter-fraction`, `--snr-db`. `view.py`도 같은 레이더 옵션을 받는다.
- `radar_person.py`는 레이더 파일 하나만 따로 분석한다: `python3 -B radar_person.py data/20261206/radar_1.200m.jsonl --truth 1.2 --background data/20261206/radar_background.jsonl > frames.csv`
- 화면: 레이더는 위에서 본 점(통로 밖, 빈 방 정지 반사, 후보, 사람)과 참값 원호, ToF는 8×8 거리와 사람 zone(파랑), 아래는 최근 60 s 프레임별 거리.

## 분석 방식

- **ToF:** 빈 방보다 새로 생기거나 0.3 m 넘게 가까워진 zone 중 가장 가까운 덩어리(거리 차 0.3 m 안, 2개 zone 이상)를 사람으로 본다. 프레임 거리는 사람 zone 거리의 중앙값.
- **레이더:** 전방 통로(|x| ≤ 0.8 m, y 0.3–4.5 m) 안의 점만 본다. 빈 방에서 20% 이상 프레임에 점이 있던 0.2 m 칸(주변 칸 포함)은 제외한다. 남은 점 중 가장 가까운 무리(거리 차 0.4 m 안, 2개 이상)가 사람이다. 거리는 hypot(x, y) (이 펌웨어는 z를 항상 0으로 보냄).
- **열 뜻(`results.csv`):** `detection_rate` 검출률, `bias_mm` 평균 오차(측정 − 참값), `std_mm` 프레임 간 흔들림, `rmse_mm`, `p95_abs_mm` 오차 절댓값 95%, `min_bias_mm` 사람 영역 최솟값 기준 오차, `track_*` 레이더 트랙 기준.

## 4. 결과

**20261206 (기준 결과)** — `data/20261206/results.csv`, 오차 단위 mm

| 참값 | ToF 검출률 | ToF bias | ToF std | 레이더 검출률 | 레이더 bias | 레이더 std | 레이더 RMSE |
|---|---|---|---|---|---|---|---|
| 0.6 m | 99.6% | −31 | 8 | 100% | +46 | 31 | 56 |
| 1.2 m | 99.6% | −68 | 7 | 100% | −2 | 89 | 89 |
| 1.8 m | 98.8% | −65 | 33 | 93.8% | +101 | 432 | 441 |
| 2.4 m | 21.4% | +9 | 30 | 90.0% | +544 | 794 | 958 |
| 3.0 m | 0% | – | – | 77.5% | +105 | 314 | 329 |

- 선형성(`summary.json` `linearity`): ToF 측정 = 1.020 × 참값 − 69 mm (R² 0.998, 4개 거리). 레이더 = 1.111 × 참값 − 40 mm (R² 0.968, 5개 거리).
- 레이더 std가 큰 이유는 일부 프레임의 튄 값이다. `frames/radar_*.csv`에서 검출 프레임의 오차 중앙값은 +24~+47 mm(2.4 m만 +147 mm)이고, ±0.2 m 안 프레임 비율은 2.4 m 79%, 나머지 95% 이상이다.
- 레이더 트랙은 모든 녹화에서 0%다(`track_rate`). 이 추적 cfg는 0.5 m/s 이상 움직여야 새 트랙을 만들기 때문이다.
- ToF 온도는 49–65 °C였다(`summary.json` `temp_c`).

**20261129 (참고)** — `data/20261129/results.csv`

| 참값 | ToF 검출률 / bias | 레이더 검출률 / bias |
|---|---|---|
| 0.6 m | 100% / +152 | 98.8% / +221 |
| 1.2 m | 100% / +151 | 100% / +250 |
| 1.8 m | 81.8% / +84 | 91.2% / +194 |
| 2.4 m | 13.0% / +65 | 81.2% / +298 |
| 3.0 m | 91.9% / −2306 (0.69 m를 잼, 사람 아님) | 95.0% / +70 |

이 세션은 두 센서가 함께 +150~+250 mm 길게 나왔다. 센서 문제보다 참값 기준점(테이프 위치 또는 센서 앞면)이 어긋났을 가능성이 크지만 확인하지 못했다. ToF 3.0 m 값은 다른 물체를 사람으로 고른 것이다.

**결론**
- 0.6–1.8 m: ToF가 가장 안정적이다(검출률 99% 안팎, std 8–33 mm). 다만 −30~−70 mm 정도 짧게 잰다.
- 2.4 m부터 ToF는 사람을 거의 못 잡고(21%), 3.0 m에서는 0%다. 사양상 최대 3.5 m이지만, 서 있는 사람에 대해서는 1.8 m와 2.4 m 사이에서 검출이 급히 떨어진다.
- 레이더는 3.0 m까지 78% 이상 검출한다. 대부분 프레임은 ±0.2 m 안이지만 가끔 먼 반사를 골라 튄다. 여러 프레임을 묶는 중앙값 필터가 필요해 보인다.
- 따라서 가까운 거리는 ToF, 약 2 m 너머는 레이더를 쓰는 파이프라인의 우선순위가 이 결과와 맞다.

**주의:** ToF는 몸 앞면을 재고, 레이더 점은 몸 여러 곳의 반사라서 레이더 쪽에 (+) 편향이 조금 생길 수 있다. 거리마다 한 사람, 한 번(20 s) 녹화한 결과다.

## 5. 폴더 구성

| 경로 | 내용 |
|---|---|
| `record.py` | 두 센서 동시 녹화 → `data/<세션>/tof_<d>m.jsonl`, `radar_<d>m.jsonl`, `<d>m.log` |
| `analyze.py` | 세션 분석 → `results.csv`, `summary.json`, `frames/` |
| `radar_person.py` | 레이더 사람 거리 분석 (단독 실행 가능, `.bin` 원본도 읽음) |
| `plot.py` | `results.csv` → `plots/*.png` |
| `view.py`, `view.html` | 실시간/재생 브라우저 화면 (포트 8992) |
| `data/20261206/` | 원본 jsonl 12개, log 6개, 결과, `frames/` 10개, `plots/` 2개 |
| `data/20261129/` | 원본 jsonl 8개(2.4/3.0 없음), log 4개, 결과, `frames/` 10개 |

- 제출본에서 뺀 것: `__pycache__/`. 이 폴더에는 원래 `*.mp4`, `*.bin` 파일이 없다.
- 보드 확인(2026-11-29): `record.py background --seconds 4`로 ToF 66프레임(11.3 Hz), 레이더 16프레임(4 Hz)을 함께 받았고, 사람 없는 짧은 녹화에서 두 센서 모두 사람 검출률 0–1.5%였다(배경 제거가 빈 방을 사람으로 잡지 않음). 이 짧은 녹화 파일은 남아 있지 않다.
