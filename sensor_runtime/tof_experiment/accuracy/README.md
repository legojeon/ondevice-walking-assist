# VL53L7CX ToF 거리 정확도 측정

거리를 알고 있는 평평한 표적(벽, 판) 앞에서 ToF 8×8 측정값을 녹화하고, 참값과 비교해 오차를 계산한다. 연결된 센서는 칩 ID가 VL53L5CX(0xF0/0x02)로 읽히지만 VL53L7CX 하드웨어 기준으로 처리한다. 시야각은 60°×60°, 유효 거리는 0.02–3.5 m다. 드라이버는 제출본 `pipeline/`의 ST ULD 1.3.9와 Linux I²C 코드를 그대로 링크한다. 저장된 캡처나 stdin 스트림을 입력받아 프레임별 CSV는 stdout으로, 요약은 stderr로 낸다.

| 파일 | 역할 |
|---|---|
| `../tof_stream.cpp`, `../CMakeLists.txt` | 센서를 시작하고 프레임마다 JSON 한 줄을 출력한다(거리, target_status, nb_target, sigma, 측정·수신 시각, 온도). 유효 판정은 하지 않고 원시 값을 그대로 낸다 |
| `../tof_zone.py` | zone 선택, 유효 판정, zone 각도와 참값 모델, 오차 통계, 선형 피팅 |
| `run.py` | 캡처 1개 + 참값 1개 → 프레임별 CSV, 요약, zone별 CSV |
| `sweep.py` | 여러 거리의 캡처 → 거리별 오차 표와 선형성(기울기·절편·R²) |
| `record.py` | 참값을 지정해 실시간 캡처를 `captures/tof_<참값>m_<시각>.jsonl`로 저장한다. 기존 파일은 덮어쓰지 않는다 |
| `test_accuracy.py` | 합성 프레임 단위 테스트 9개 |

## 빌드

~~~bash
cmake -S sensor_runtime/tof_experiment -B sensor_runtime/tof_experiment/build   # 제출본 맨 위 폴더에서
cmake --build sensor_runtime/tof_experiment/build -j4
~~~

I²C를 쓰는 프로그램은 한 번에 하나만 실행한다. `rubikpi-multimodel` 파이프라인(ToF 사용 시), `tof_dump`, ToF 프로그램을 먼저 종료한다. 센서 시작에는 펌웨어 업로드 때문에 약 12초가 걸린다. 직전 세션을 끝낸 직후에는 init이 `status 1`로 한 번 실패한 적이 있어서, `tof_stream`은 최대 3번까지 다시 시도한다.

## 측정 절차

1. 센서 앞면에서 표적까지 거리를 줄자로 잰다. 표적은 센서 축에 수직이고 시야(60°)를 충분히 덮어야 한다. 1 m에서 중앙 4×4 zone이 덮는 영역은 약 0.54 m × 0.54 m다.
2. 거리마다 녹화한다.

   ~~~bash
   cd sensor_runtime/tof_experiment   # 제출본 맨 위 폴더에서
   python3 -B accuracy/record.py 0.50 --seconds 20 --label white_wall
   python3 -B accuracy/record.py 1.00 --seconds 20 --label white_wall
   python3 -B accuracy/record.py 2.00 --seconds 20 --label white_wall
   python3 -B accuracy/record.py 3.00 --seconds 20 --label white_wall
   ~~~

3. 거리 하나를 분석한다.

   ~~~bash
   python3 -B accuracy/run.py captures/tof_1.000m_white_wall_*.jsonl --truth 1.0 \
       --zones-csv accuracy/zones_1m.csv --summary-json accuracy/summary_1m.json > accuracy/frames_1m.csv
   ~~~

4. 모든 거리를 묶는다.

   ~~~bash
   python3 -B accuracy/sweep.py captures/tof_*m_white_wall_*.jsonl --zones-csv accuracy/sweep_zones.csv > accuracy/sweep.csv
   ~~~

실시간으로 바로 볼 때는 녹화 없이 파이프로 넘긴다.

~~~bash
set -o pipefail
./build/tof_stream --seconds 20 | python3 -B accuracy/run.py - --truth 1.0
~~~

## 사람 거리 측정 (`--target person`)

방에 서 있는 사람까지의 거리를 잴 때 쓴다. 사람은 시야 일부만 덮기 때문에 중앙 zone을 고정해서 쓰지 않는다. 빈 방 녹화와 비교해, 새로 나타나거나 배경보다 가까워진 zone 중에서 가장 가까운 덩어리를 사람으로 고른다.

1. 사람이 시야 밖에 있는 상태로 빈 방을 녹화한다. 이 녹화가 배경이 된다. 센서 위치와 방향은 이후 녹화와 같아야 한다.

   ~~~bash
   ./build/tof_stream --seconds 10 > captures/background_room.jsonl
   ~~~

2. 센서 앞면에서 몸 앞면(배·가슴)까지 줄자로 잰 거리에 서서 거리마다 녹화한다. 몸이 센서 정면에 오도록 선다.

   ~~~bash
   python3 -B accuracy/record.py 1.00 --seconds 15 --label person
   python3 -B accuracy/record.py 2.00 --seconds 15 --label person
   ~~~

3. 분석한다. 이 모드에서는 기본적으로 64개 zone을 모두 본다.

   ~~~bash
   python3 -B accuracy/run.py captures/tof_1.000m_person_*.jsonl --truth 1.0 \
       --target person --background captures/background_room.jsonl > accuracy/frames_person_1m.csv
   python3 -B accuracy/sweep.py captures/tof_*m_person_*.jsonl --target person --background captures/background_room.jsonl
   ~~~

- **사람 zone 판정:**
  - 배경에 안정적인 반사가 없던 zone이거나, 배경보다 `--bg-margin-m`(기본 0.3 m) 넘게 가까워진 유효 zone을 고른다.
  - 그중 가장 가까운 zone부터 거리 차이가 `--cluster-m`(기본 0.3 m) 안에 있는 zone이 `--min-zones`(기본 2)개 이상이면 사람으로 본다.
- **CSV 열:** `target_row`, `target_col`은 사람 zone의 중심 행·열이다. 사람이 제대로 잡혔다면 시간이 지나도 같은 열 근처에 머물고, 1 m 거리에서 3열 × 여러 행 정도의 zone을 차지해야 한다(1 m에서 zone 1개 ≈ 13 cm × 13 cm).
- **결과 해석:** `detection_rate`는 사람이 잡힌 프레임 비율이고, 오차는 몸 앞면 기준이다. 옷 색이 어두우면 반사가 약해 유효 zone이 줄어든다.

## 계산 방식

- **유효 zone:** `nb_target > 0`, `target_status`가 5(기본값, `--accept-status 5 6 9`로 확장 가능), 거리가 0.02–3.5 m 안. `--max-sigma-mm`로 범위 sigma가 큰 zone을 뺄 수 있다. 파이프라인(`rubikpi-multimodel`)과 같은 기준이다.
- **zone 영역:** 기본은 파이프라인 안전 경고와 같은 중앙 4×4(행·열 2–5)다. `--rows 0 7 --cols 0 7`이면 전체를 쓴다.
- **참값 모델:** 센서 축에 수직인 평면을 거리 D에 둔다고 가정한다.
  - `perpendicular`(기본): 모든 zone의 기대값이 D다.
  - `radial`: zone 중심 광선 방향의 거리 D·√(1+tan²θx+tan²θy)를 기대값으로 쓴다. 중앙 4×4 가장자리는 D보다 약 4%, 전체 8×8 모서리는 약 33% 크다.
  - 센서가 어느 쪽 값을 내는지는 이 코드에서 가정하지 않았다. 전체 zone으로 측정한 뒤 `--zones-csv`의 zone별 편향이 가장자리로 갈수록 커지는지 보고 판단한다. 두 모델로 각각 돌려 zone RMSE가 작은 쪽을 고르면 된다.
- **프레임 대표값:** 영역 안 유효 zone 오차(측정값 − zone 기대값)의 중앙값(`error_median_m`)과 최솟값(`error_min_m`, 안전 경고가 쓰는 가장 가까운 거리와 같은 의미).
- **요약 지표:**

  | 지표 | 뜻 |
  |---|---|
  | `bias` | 평균 오차, 계통 오차 |
  | `std` | 시간에 따른 흔들림, 정밀도 |
  | `rmse`, `mae` | 전체 오차 크기 |
  | `p95\|e\|` | 오차 절댓값의 95번째 백분위 |
  | `rel_*_pct` | 참값 대비 백분율 |
  | `detection_rate` | 유효 zone이 1개 이상인 프레임 비율 |
  | `zone_valid_fraction` | 영역 안 zone 중 유효한 비율 |

  `zone samples`는 프레임과 zone을 모두 풀어 계산한 값이다.
- **선형성(`sweep.py`):** 거리별 측정 중앙값을 `measured = slope·truth + intercept`로 피팅한다. 기울기가 1에서 벗어나면 스케일 오차, 절편은 오프셋이다.

## 보드 확인 (2026-11-29)

| 항목 | 결과 |
|---|---|
| 빌드 | `tof_stream` 빌드 성공 (rubikpi-multimodel ToF 소스 링크) |
| 단위 테스트 | `cd accuracy && python3 -B -m unittest -v` → 9개 통과 |
| 실센서 스트림 | 5초에 44프레임, 누락 0, I²C 읽기 오류 0. 출력률 8.5 Hz(재부팅 직후 측정, 15 Hz 요청)이고, 재부팅 전에는 11.3 Hz였다. 100 kHz I²C에서 프레임 읽기에 약 56 ms가 걸려 15 Hz는 나오지 않는다 |
| 파이프 모드 | `tof_stream \| run.py -` 정상 종료, 27프레임 |
| `record.py` → `sweep.py` | 저장, 파일 이름에서 참값 추출, 표 출력까지 동작 |

**정확도 수치는 아직 측정하지 않았다.** 확인 당시 센서 앞에 표적이 없었다. 하단 1행만 약 2.4 m 거리(바닥으로 추정)를 보고, 나머지 zone은 대부분 status 255(표적 없음)였다. 위 기능 확인에 쓴 2.4 m는 줄자로 잰 값이 아니어서, 그때 나온 편향(+33.7 mm)은 정확도 결과가 아니다. 위 측정 절차로 줄자 참값을 넣어 녹화해야 정확도를 구할 수 있다.

## 해석할 때 주의할 점

- 표적의 반사율(흰색/검은색), 주변광, 표적이 시야를 덮는 비율, 센서 온도(`temp_c` 열)에 따라 오차가 달라진다. 조건은 `--label`로 파일 이름에 남긴다.
- 시야 가장자리 zone은 표적 밖의 배경을 함께 볼 수 있다. 정확도는 표적이 확실히 덮는 중앙 zone으로 보고, 전체 zone은 참값 모델 판단에만 쓴다.
- 시작 직후 몇 프레임이 불안정하면 `--skip N`으로 뺀다.
- `rubikpi-multimodel` 실측에서는 카메라와 ToF의 상관이 −0.69로 나와 장착 방향이 의심되는 상태다. 이 측정은 ToF 단독 거리 정확도만 다루며, 카메라와의 정렬은 확인하지 않는다.
