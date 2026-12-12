# Rubik Pi 카메라–레이더 융합

IWRL6432가 추적한 위치를 영상에 투영하고 YOLOX가 탐지한 사람 박스에 연결한다. 카메라를 여는 프로세스는 YOLOX-S W8A8 QNN 컨텍스트 하나를 사용한다. 호스트 CPU에서 시간 대응, 좌표 변환, 박스 대응과 웹 표시를 처리한다. 투영·대응 방식은 [TI Robotics SDK 예제](https://software-dl.ti.com/jacinto7/esd/robotics-sdk/latest/docs/source/ros2/nodes/ti_objdet_radar/README.html)를 참고했다.

## 실행

Rubik Pi의 VS Code 일반 터미널 또는 SSH 셸에서 아래 명령을 실행한다. 처음 실행할 때 카메라 작업자를 빌드한다. 기존 레이더 HTTP 서버가 있으면 재사용하고, 없으면 UART 점유를 확인한 뒤 복합 뷰어의 레이더 서버를 보관된 사람 추적 프로필로 시작한다.

~~~bash
cd sensor_runtime/mmwave_experiment   # 제출본 맨 위 폴더에서
python3 -B radar-camera-fusion/run.py
~~~

8988번 포트에 기존 레이더 서버가 있으면 자동으로 재사용한다. 복합 점유·추적 서버도 재사용할 수 있으며, 레이더는 그 서버가 올린 설정으로 계속 동작한다. 카메라 작업자는 `build/fusion_camera`에 빌드된다.

### 레이더 실행 명령 모음

Rubik Pi 터미널에서 작업 폴더로 이동한다.

~~~bash
cd sensor_runtime/mmwave_experiment   # 제출본 맨 위 폴더에서
~~~

| 평소 실행할 프로그램 | 명령 | 웹 포트 |
|---|---|---|
| 레이더 점유·사람 추적 복합 뷰어 | `python3 -B radar-combined/run.py` | 8988 |
| 카메라·레이더 융합 뷰어 | `python3 -B radar-camera-fusion/run.py` | 8990 |

융합 뷰어만 보고 싶으면 두 번째 명령 하나를 실행한다. 융합 앱이 사용하는 레이더 서버를 이미 실행했다면 그 서버에 연결한다.

진단할 때는 복합 뷰어에 `--replay tracking`을 붙여 사람 추적 녹화를 웹에서 확인할 수 있다. 융합 앱은 `radar-combined/data`에 보관된 사람 추적 프로필을 기본 설정으로 읽는다.

클라이언트 컴퓨터 터미널에서 아래 SSH 포워딩을 열고 브라우저에서 [127.0.0.1:8990](http://127.0.0.1:8990/)을 연다. VS Code Remote SSH의 **Ports** 탭에서 8990을 포워딩해도 된다.

```bash
ssh -N -L 8990:127.0.0.1:8990 eai_project
```

민트 박스는 레이더 대응이 있는 탐지, 주황색은 대응을 찾지 못한 사람, 파란색은 카메라 탐지다. 민트 점은 유효한 레이더 투영이다. 레이더 연결이나 시간 대응이 없으면 박스에는 해당 상태가 표시되고 거리·속도는 빈 값이다. 각 행에서 레이더 원점까지의 거리와 카메라 광축 방향의 깊이 Z를 확인할 수 있다. 속력은 레이더 3D 속도 벡터의 크기다. JSON에는 카메라 좌표계의 위치·속도·가속도 성분도 있다.

Ctrl+C로 종료한다. Python 실행기는 카메라·QNN과 뷰어를 닫고, 자신이 시작한 레이더 서버를 종료한다. 기존 레이더 서버를 사용 중이었다면 그 서버는 계속 동작한다. 메인 비전 프로그램이나 다른 카메라/NPU 클라이언트와 번갈아 실행한다. 기본 카메라 서비스 `cam-server`는 계속 실행돼 있어야 한다. 사전 점검은 보이는 장치 소유자와 알려진 카메라·QNN 프로세스를 확인하며, 융합 앱끼리는 잠금으로 중복 실행을 방지한다. 다른 계정의 클라이언트나 접근이 제한된 장치의 점유 여부는 호스트에서 `fuser` 및 프로세스 목록으로 확인한다. 두 프로그램을 동시에 새로 시작하지 않는다.

### 카메라·레이더 시작 오류

- 카메라 작업자는 QMMF 시작, 첫 프레임 수신, 첫 YOLOX 추론을 나눠 출력한다. 카메라가 멈추면 해당 실행 시점의 커널 로그에서 `cam-lrme` 컨텍스트 오류를 찾아 표시한다. `No free ctx in free list node cam-lrme`가 반복되고 `cam-server`가 재시작된 뒤에도 프레임이 없으면 진행 중인 다른 작업을 저장한 뒤 Rubik Pi를 재부팅하고 다시 실행한다.
- 일반 실행은 레이더 연결에 실패해도 카메라 뷰어를 연다. `/usr/bin/python3 -B run.py --camera-only`는 카메라와 YOLOX만 확인한다.
- 보드 저널에서 ModemManager가 TI XDS110의 `ttyACM0`을 모뎀으로 탐색한 기록이 있었다. 최초 `channelCfg` 응답이 깨질 때는 다른 UART 수집기를 먼저 확인한다. 이 보드의 XDS110(USB ID `0451:bef3`, 시리얼 `RI32`)만 탐색 대상에서 제외하는 규칙은 아래처럼 설치한다. 재부팅 후 규칙이 적용된다.

~~~bash
sudo install -m 0644 78-mm-iwrl6432-xds110.rules /etc/udev/rules.d/78-mm-iwrl6432-xds110.rules
~~~

재부팅 없이 적용하려면 `sudo udevadm control --reload-rules` 뒤 IWRL6432 USB를 다시 연결한다. 레이더가 이전 세션을 유지하고 있다면 IWRL6432의 RESET/NRST 버튼을 눌러 초기화한다. [ModemManager 장치 제외 규칙](https://modemmanager.org/docs/modemmanager/port-and-device-detection/)

### 실행 모드

| 실행 | 카메라 입력 | 레이더 입력 |
|---|---|---|
| `run.py` | QMMF 카메라 + YOLOX/QNN | 기존 실시간 HTTP 서버. 융합 앱은 UART를 열지 않음 |
| `run.py --synthetic` | 합성 영상과 박스 | 합성 레이더 |
| `run.py --synthetic --radar-capture FILE` | 합성 영상과 박스 | 저장된 실제 UART 캡처의 추적 레코드 |
| `run.py --radar-capture FILE` | QMMF 카메라 + YOLOX/QNN | 저장된 UART 캡처. 서로 다른 관측이므로 기능 시연용 |
| `run.py --uart /dev/ttyACM0` | QMMF 카메라 + YOLOX/QNN | 단독 UART 모드. 실제 가속도 및 호스트 수신 시각 포함 |

위 명령은 모두 `/usr/bin/python3 -B`로 시작한다. 단독 UART 모드는 기존 점유·추적 프로그램과 다른 UART 수집기를 먼저 종료하고 디바이스가 비어 있고 쓰기 가능한지 확인한 뒤 실행한다. 현재 계정에 UART 권한이 없으면 기존 HTTP 모드를 사용한다. 단독 모드는 기존 UART 라이브러리의 배타적 포트 열기, 스트리밍 검사, 설정 전송, 종료 시 센서 정지를 재사용한다. 펌웨어가 이전 스트림 종료 뒤 재시작을 거부하면 보드 현장에서 레이더 상태를 확인한다.

## 좌표와 시간

- 실제 UART 파서의 target-list TLV는 308이고 레코드는 little-endian `<I27f`다. 실측 녹화의 헤더 버전은 5.5.3.0이다. 앞 10개 값은 ID, 위치 XYZ, 속도 XYZ, 가속도 XYZ다. 기존 HTTP 배열은 가속도를 제외한 앞 7개를 제공한다. UART 헤더의 `timeCpuCycles`는 TI 장치의 메시지 작성 시점 카운터이며 기존 HTTP에 포함되지 않는다. 호스트 시간과 직접 비교하지 않는다.
- TI의 [xWRL6432 트래커 출력 명세](https://software-dl.ti.com/ra-processors/esd/MMWAVE-L-SDK/05_05_00_02/exports/api_guide_xwrL64xx/MOTION_AND_PRESENCE_DETECTION_DEMO.html#group-tracker-data-tlvs)는 추적 데이터가 센서 좌표라고 명시한다. 기존 HTTP 서버도 추적 XYZ를 손대지 않고 전달한다. 현재 프로필의 `sensorPosition 0 0 1.0 0 0`을 카메라 외부 보정으로 중복 적용하지 않는다. 데모에서 레이더 X는 우측, Y는 전방, Z는 위쪽이며, 카메라 광학 좌표계는 X 우측, Y 아래, Z 전방이다.
- YOLOX 입력은 원본 NV12에서 640×640으로 중앙 letterbox된다. 기존 YOLOX 후처리가 좌우/상하 padding을 빼고 스케일을 나눠 박스를 원본 픽셀에 돌려 놓는다. 투영과 오버레이도 같은 원본 영상의 크기를 사용한다.
- 시간 기준은 Rubik Pi의 `CLOCK_MONOTONIC`이다. 카메라 시각은 기존 캡처 코드가 제공하는 QMMF GStreamer PTS와 pipeline base time의 합이다. 이 예제는 PTS가 없거나 비정상적인 프레임을 건너뛴다. NPU 완료 시각은 처리 시간 계측에만 사용한다. UART 단독 모드는 완성 패킷을 해석하는 시각을 쓴다. HTTP 모드는 새 프레임 번호를 처음 발견했을 때 직전 요청 시작과 현재 응답 완료의 중간값으로 발행 시각을 추정한다. 최초 스냅샷, 반복 번호, 긴 폴링 공백, 멈춘 스트림 및 재생 HTTP 응답은 새 실측 시각으로 간주하지 않는다.
- 처리 시점까지 받은 레이더 프레임 중 카메라 관측 시각에 가장 가까운 것을 고른다. 기본 허용 차이는 ±150 ms이고, 알려진 계통 지연은 `observation_offset_ms`로 반영한다. 레이더 프레임 주기는 현재 프로필 기준 250 ms다. 최근 프레임이나 곧 도착할 다음 프레임이 허용 창에 없으면 카메라만 표시한다. `Δt`는 오프셋을 적용한 레이더 시각에서 카메라 시각을 뺀 값이다. 두 센서는 하드웨어 동기화되어 있지 않다.
- 위치는 `R·p + t`, 속도와 가속도는 `R·v`, `R·a`를 적용한다. 유효한 이미지 내부 투영점이 사람 박스 안에 들어오면 후보가 된다. 박스 중심으로부터의 정규화 거리가 작은 후보부터 배정한다. 각 사람 박스와 radar ID는 프레임당 한 번씩만 선택된다. 사람이 겹치거나 가림·다중경로가 심하면 오대응이 생길 수 있다.

## 레이더 트랙이 비어 있을 때

- 융합 앱이 레이더 서버를 직접 시작하면 `demo.json`의 `radar.profile`을 사용한다. 기본값은 예전 실측 추적 녹화와 함께 보관된 `radar-combined/data/desk-sdk-5.5.3.cfg`다. 이 파일의 `sigProcChainCfg`는 각도 FFT 32/2, `clutterRemoval`은 1이다. 복합 점유·추적 앱은 다른 각도 FFT 16/4 프로필을 사용하며 실행 시 `--static`으로 `clutterRemoval 0`을 적용한다.
- 기존 복합 서버에 연결하면 뷰어 상단에 `combined`가 표시된다. 과거 사람 추적 설정을 쓰려면 UART를 소유한 기존 서버를 종료한 뒤 융합 앱을 실행한다. 새 설정을 올릴 때 `sensorStart` 트래커 초기화 오류가 나면 IWRL6432의 RESET/NRST로 센서를 초기화한다.
- `레이더 추적 대상 없음`은 시간상 대응된 UART 프레임의 추적 리스트가 비었다는 뜻이다. `박스 내 track 없음`은 레이더 추적 대상이 있었지만 유효하게 투영된 점을 해당 박스에 배정하지 못했다는 뜻이다.
- 이 프로필의 새 트랙 할당 방사속도 기준은 0.5 m/s다. 정면에서 카메라·레이더 시야에 함께 들어오도록 레이더 쪽으로 접근하거나 멀어지면서 테스트한다. 좌우로만 걷거나 제자리에 서면 레이더 방향의 속도가 작을 수 있다. 물리적 장착 위치와 각도가 바뀌었다면 프로필의 `sensorPosition`과 추적 경계를 별도로 확인한다. [TI IWRL6432 사람 추적 가이드](https://dev.ti.com/tirex/explore/content/radar_toolbox_3_30_00_06/source/ti/examples/Industrial_and_Personal_Electronics/People_Tracking/IWRL6432_People_Tracking/docs/IWRL6432_people_tracking_user_guide.html)

실제 설정 비교에서는 복합 설정이 42프레임에서 점 1,024개를 보냈으나 방사속도 절댓값이 0.5 m/s 이상인 점은 없었고 Track List TLV도 없었다. 보관된 프로필을 별도로 올렸을 때 확인한 54프레임에는 통계 TLV만 있었다. 새 기본 경로로 카메라와 실제 UART를 연결했을 때도 트랙은 0개였다. 과거 녹화에서는 동일 파서로 83프레임 중 80프레임에서 Track List(308)를 읽었다. 재현 가능한 사람의 움직임을 확보하기 전에는 설정 변경의 추적 성능은 미검증 상태다.

## 실제 보정값 적용

`demo.json`을 복사 후 작업한다.

```bash
cp -n demo.json calibrated.json
/usr/bin/python3 -B run.py --config calibrated.json
```

1. `camera.width/height`와 `calibration.image_width/image_height`를 실제 캡처 및 보정 영상과 맞춘다. 기본 캡처는 1280×720, 14 fps다. 카메라 설정을 바꿀 때는 같은 해상도·크롭·방향으로 다시 보정한다.
2. 같은 캡처 경로의 체커보드 이미지에서 얻은 내부 파라미터 `fx, fy, cx, cy`를 픽셀 단위로 넣는다. 이 앱의 QMMF 영상 경로에는 별도 소프트웨어 정류 단계가 없다. 왜곡이 포함된 영상이면 `lens_model: "brown_conrady"`와 OpenCV 순서 `[k1,k2,p1,p2,k3]`를 넣고, 입력이 이미 정류된 것이 확인된 경우에만 정류 영상의 내부 파라미터와 `"rectified"`, 0 계수를 사용한다.
3. `rotation_radar_to_camera`에 레이더 좌표에서 카메라 광학 좌표로 가는 3×3 회전, `translation_radar_to_camera_m`에 카메라 좌표에서 본 레이더 원점 위치(m)를 넣는다. 카메라 중심을 레이더 좌표계에서 측정한 위치가 `C`라면 `t = -R·C`다. 두 센서에서 같은 위치를 식별할 수 있는 반사체와 시각 표식을 사용해 여러 방향·높이·거리에서 대응점을 모아 외부 보정을 맞춘다.
4. 실제 프레임에서 중앙·좌우·상하와 거리 변화를 점검하고 `calibrated: true`로 바꾼다. 예시 설정은 시야각 66°/41°에 근거한 근사 내부 파라미터와 광학축만 맞춘 변환이다. 화면에는 **보정 전 · 데모**가 표시된다.

## 검증

```bash
/usr/bin/python3 -B -m unittest -v
/usr/bin/python3 -B run.py --synthetic --frames 56
/usr/bin/python3 -B run.py --synthetic --radar-capture \
  radar-combined/data/motion-uart.bin --frames 56
/usr/bin/python3 -B run.py --check-live
```

`run.py --check-live`는 호스트 장치를 사전 점검하고 기본 실측 구성을 두 번 실행한다. 기존 HTTP 서버가 없을 때는 UART가 비어 있는지 확인한 뒤 복합 뷰어의 레이더 서버를 보관된 사람 추적 프로필로 잠시 실행한다. 스크립트가 시작한 서버만 종료한다. 첫 실행 중 두 센서 앞에서 움직이며 브라우저에서 대응을 확인할 수 있다. 실행 마지막의 JSON에는 프레임 수, 탐지·대응 수, 레이더 프레임이 연결된 횟수, 평균 융합·QNN·JPEG 시간과 FPS가 나온다. FPS는 처음과 마지막 JPEG가 발행된 시각 사이의 평균 처리율이다.

### Rubik Pi 실기 확인

카메라 모듈 `camera_qcm6490`을 재로딩해 고갈된 LRME 컨텍스트를 복구했다. 이 레이더의 두 UART 포트에 ModemManager 제외 규칙을 적용한 뒤 실제 센서와 QNN으로 일반 실행에 이어 두 차례 재실행했다. 1280×720 JPEG와 탐지 메타데이터를 확인했고, 각 실행에서 112, 112, 42프레임을 처리했다. 처리율은 약 13.7–13.9 FPS, 평균 YOLOX 시간은 약 7.4–7.5 ms, 평균 시간 대응·융합은 약 0.15–0.17 ms였다. 세 실행 모두 끝났을 때 `cam-server` PID가 유지됐으며 8988·8990 포트와 UART 점유가 해제됐다.

실시간 UART 펌웨어 5.5.3.0에서 실제 프레임을 받았고, 세 실행에서 카메라 프레임 206개를 허용 시간 범위의 레이더 프레임에 연결했다. 이 장면에서 레이더는 대상 track ID를 내보내지 않았다. 사람별 대응 성능은 장착값을 적용하고 두 센서 앞에서 사람이 움직이는 장면으로 확인해야 한다.

## 주요 파일

- `camera.cpp`와 `CMakeLists.txt`는 기존 C++ 카메라, QNN 런타임, 공유 버퍼, YOLOX 전후처리 소스를 새 실행 파일에 링크한다.
- `fusion.py`는 시간 이력, 보정, 투영, 사람 대응을 처리한다.
- `radar.py`는 기존 HTTP API와 기존 UART 파서를 연결한다. `uart_source.py`는 단독 UART 모드에서 격리된 자식 프로세스 안에만 가속도와 수신 시각을 추가한다.
- `run.py`와 `viewer.html`은 같은 프레임의 JPEG와 메타데이터를 루프백 HTTP로 제공한다.
- `demo.json`은 기존 실행 설정과 독립된 예제 설정이다. 기존 레이더 서버와 UART 리더에는 선택형 프로필 인자를 추가했다. 기존 실행 명령의 프로필과 모델은 그대로 유지된다. 기존 비전 소스의 CameraSource에는 라이브 캡처 종료 전에 appsink를 비우는 옵션을 추가했다. 기본값은 꺼져 있고 이 융합 작업자만 켠다. 원본 프레임의 PTS 유효 여부도 전달한다.
