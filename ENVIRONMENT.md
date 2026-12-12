# 실험 환경과 세팅

모든 실험은 Rubik Pi 3 보드 한 대에서 돌렸다. 보드에는 카메라, ToF, 레이더를 붙였다.
측정 기간은 2026-11-22 ~ 2026-12-06이다.

## 1. 하드웨어

| 항목 | 내용 |
|---|---|
| 보드 | Thundercomm Rubik Pi 3, Qualcomm QCS6490 (`/sys/devices/soc0/soc_id` = 498) |
| CPU | Kryo 8코어 (aarch64). 클러스터 최대 1958 / 2400 / 2707 MHz |
| NPU | Hexagon HTP v68 (HMX, HVX). fp16을 지원하지 않아 정수 양자화 모델만 쓴다 |
| GPU | Adreno 643 (OpenCL 3.0), 최대 812 MHz |
| 메모리 | 7.1 GiB, swap 없음 |
| 카메라 | CSI 카메라 (IMX708 모드로 인식). GStreamer `qtiqmmfsrc`, 1280×720 NV12 14 fps |
| ToF | ST VL53L7CX 8×8 zone (칩 ID는 L5CX로 읽혀서 L5CX ULD 드라이버를 씀). `/dev/i2c-1`, 주소 0x29, 10 Hz |
| 레이더 | TI IWRL6432BOOST 60 GHz mmWave. USB(XDS110) UART `/dev/ttyACM0`, 프레임 250 ms (4 Hz) |
| 냉각 | 기본 방열판과 팬. 팬은 열 관리에 연결돼 있지 않고 PWM 64/255로 고정이다 |

열 한계(trip)는 CPU passive 110°C, GPU 95°C이다. 측정 중에 클럭 상한이 내려간 적은 없었다
(`experiments/device_placement/README.md`의 쓰로틀링 항목 참고).

## 2. 소프트웨어

| 항목 | 버전 |
|---|---|
| OS | Ubuntu 24.04.5 LTS, 커널 6.8.0-1089-qcom |
| QAIRT / QNN / Genie | 2.46.0 (`qairt-libs`, `qairt-headers`, `qairt-tools`, `qairt-dsp-binaries`, `libqnn-dev`, `qnn-tools`). 빌드 번호 2.46.0.260424121129 |
| GStreamer | 1.24.2 (Qualcomm 빌드 `qc3`), Qualcomm 플러그인 1.8.1 |
| TFLite | `libtensorflow-lite-c-qcom2` 2.16.1. 장치 배치 비교의 GPU/CPU 비전에만 쓴다 |
| llama.cpp | 태그 b12631, 커밋 `e300919cc704`, OpenCL(Adreno 커널) 빌드 |
| 컴파일러, 빌드 도구 | GCC 13.3.0, CMake 3.28.3, Ninja 1.11.1 |
| Python | 3.12.3 (시스템), NumPy 1.26.4, OpenCV 4.6.0, pyserial 3.5 |

### 모델

| 용도 | 모델 | 형식, 실행 장치 | 출처 |
|---|---|---|---|
| 객체 검출 | YOLOX-S | QNN context binary W8A8, NPU | Qualcomm AI Hub Models v0.67.0 (`yolox`) |
| 깊이 | MiDaS v2.1 small | QNN context binary W8A8, NPU | AI Hub v0.67.0 (`midas`) |
| 분할 (기본은 꺼짐) | FFNet-78S-LowRes | QNN context binary W8A8, NPU | AI Hub v0.67.0 (`ffnet_78s_lowres`) |
| 안내 문장 | Qwen3-0.6B Q8_0 | GGUF, GPU (llama.cpp OpenCL) | Hugging Face `Qwen/Qwen3-0.6B-GGUF` @ `23749fe` |
| 안내 문장 (비교용) | Qwen3-0.6B W8A16, CL 1024 | Genie 번들, NPU | 워크스테이션에서 QAIRT 2.46으로 직접 생성 |

모델을 고른 과정은 `experiments/detection_model`, `depth_model`, `segment_model`에 있다.

## 3. 세팅 순서

아래 경로는 모두 `pipeline/` 기준이다. 보드 사용자는 `ubuntu`라고 가정한다.

### 3.1 시스템 패키지

보드 초기 설정은 Thundercomm 공식 스크립트(`rubikpi-script`, PPA 패키지 설치)로 했다. 그 뒤 아래를 설치했다.

```bash
sudo apt install qairt-libs qairt-headers qairt-tools qairt-dsp-binaries libqnn-dev qnn-tools \
    cmake ninja-build g++ python3-serial python3-numpy python3-opencv ffmpeg
# 장치 배치 비교(GPU/CPU 비전)를 다시 돌릴 때만
sudo apt install libtensorflow-lite-c-qcom2
```

QAIRT는 2.46.0이어야 한다. 버전이 다르면 context binary가 열리지 않는다. `scripts/prepare_models.sh`는 버전이 다르면 멈춘다.

### 3.2 외부 소스와 헤더 (`pipeline/third_party/`)

`nlohmann/`(JSON 헤더)와 `vl53l5cx_uld/`(ST ULD + 직접 짠 Linux I2C 포팅)는 제출본에 들어 있다. 나머지 둘은 직접 준비한다.

```bash
cd pipeline/third_party
# GStreamer, GLib 개발 헤더: 시스템에 설치하지 않고 sysroot에 풀기만 한다
mkdir -p debs && cd debs
apt-get download libglib2.0-dev libgstreamer1.0-dev libgstreamer-qcom1.0-dev \
    libgstreamer-plugins-base1.0-dev libgstreamer-plugins-qcom-base1.0-dev
for d in *.deb; do dpkg-deb -x "$d" ../sysroot; done
cd ..
# llama.cpp (OpenCL, Adreno 커널)
git clone https://github.com/ggml-org/llama.cpp && cd llama.cpp && git checkout e300919cc704ddde3a8a8346a8714f57eeeee71b
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release \
  -DGGML_OPENCL=ON -DGGML_OPENCL_USE_ADRENO_KERNELS=ON -DGGML_OPENCL_EMBED_KERNELS=ON \
  -DBUILD_SHARED_LIBS=ON -DLLAMA_OPENSSL=OFF -DLLAMA_BUILD_TESTS=OFF \
  -DOpenCL_LIBRARY=/usr/lib/aarch64-linux-gnu/libOpenCL.so.1 -DOpenCL_INCLUDE_DIR=/usr/include
cmake --build build -j6
```

보드에는 버전이 붙지 않은 `libOpenCL.so` 링크가 없다. 그래서 `OpenCL_LIBRARY`를 `libOpenCL.so.1`로 직접 지정해야 한다.

### 3.3 모델 (`pipeline/models/`)

```bash
cd pipeline
bash scripts/prepare_models.sh      # AI Hub DLC 다운로드 → QAIRT 2.46 context binary → models/manifest.json
mkdir -p models/slm && wget -O models/slm/Qwen3-0.6B-Q8_0.gguf \
  https://huggingface.co/Qwen/Qwen3-0.6B-GGUF/resolve/23749fefcc72300e3a2ad315e1317431b06b590a/Qwen3-0.6B-Q8_0.gguf
sha256sum models/slm/Qwen3-0.6B-Q8_0.gguf   # models/slm_SHA256SUMS 와 같아야 함
```

`models/manifest.json`에 세 모델 zip과 context binary의 sha256이 기록돼 있다. 다시 만든 파일을 이 값과 비교하면 된다.

### 3.4 레이더 (`sensor_runtime/mmwave_experiment/`)

파이프라인은 레이더를 직접 읽지 않는다. Python 보조 프로세스(`pipeline/scripts/radar_observations.py`)를 띄우고,
그 프로세스가 `sensor_runtime/mmwave_experiment/`의 코드로 UART를 읽어 점과 추적 결과를 넘긴다.

```bash
sudo cp sensor_runtime/mmwave_experiment/radar-camera-fusion/78-mm-iwrl6432-xds110.rules /etc/udev/rules.d/
sudo udevadm control --reload
```

- 레이더 코드는 제출본 안에서 그대로 쓴다. 홈 폴더로 복사할 필요가 없다.
  `configs/pipeline.json`의 `radar.demo_dir`와 `configs/radar_rig.json`의 `radar.root`가 상대 경로(`../sensor_runtime/mmwave_experiment...`)로 적혀 있다.
  상대 경로의 기준은 파이프라인 폴더다 (`run.py`가 그 폴더로 이동해서 실행한다).
- udev 규칙은 ModemManager가 레이더 UART를 잡지 않게 한다.
- 레이더 설정은 `radar-combined/data/desk-sdk-5.5.3.cfg`이다.
  - 프레임 250 ms (4 Hz), 칩 하나에 ADC 128 샘플, 6.25 Msps
  - 시작 주파수 60.5 GHz, 기울기 40 MHz/µs
- 레이더가 없으면 `--no-radar`로 끄고 돌릴 수 있다.

### 3.5 ToF

`/dev/i2c-1`에 접근할 수 있어야 한다. `ubuntu` 사용자가 `i2c` 그룹에 들어 있으면 된다.
드라이버는 파이프라인 안에 들어 있다(`src/sensor/`, `third_party/vl53l5cx_uld`). 따로 설치할 것은 없다.
사람 거리 실험에서 쓰는 단독 ToF 녹화 도구는 `sensor_runtime/tof_experiment/`에 있다(`sensor_runtime/README.md`).

### 3.6 빌드와 확인

```bash
cd pipeline
cmake -S . -B build -G Ninja && cmake --build build -j4
./build/unit_tests                   # 추적, 움직임, 긴급 경고, SLM 입력 (하드웨어 불필요)
python3 run.py --duration 30         # 카메라 + ToF + 레이더 + SLM
```

### 3.7 실험 재현에 필요한 것

| 하려는 것 | 추가로 할 일 |
|---|---|
| 데이터셋 받기 | `scripts/setup_datasets.sh` (`DATASETS.md`) |
| 장치 배치 비교, 공유 버퍼 비교 | `scripts/setup_datasets.sh mot17` 다음 `scripts/link_experiments.sh`. 실험 복사본이 `pipeline/`의 `models/`, `third_party/`와 `datasets/mot17_720p`를 링크로 쓴다. 각 폴더에서 `pipeline/`과 같은 방법으로 빌드한다 |
| 장치 배치 비교의 GPU/CPU 비전, NPU SLM | `libtensorflow-lite-c-qcom2`, AI Hub float TFLite (`experiments/device_placement/scripts/fetch_tflite.sh`), Genie 번들 (`experiments/device_placement/README.md`) |
| 모델 선정 실험 (detection, depth, segment) | `common/qnn_bridge/build.sh`로 QNN 실행 라이브러리 빌드. 각 실험의 `scripts/prepare_models.sh`가 AI Hub 모델을 받아 변환하고, 팀이 만든 모델(`assets/team_models/`)을 연결한다 |
| 사람 거리 실험 | `cmake -S sensor_runtime/tof_experiment -B sensor_runtime/tof_experiment/build && cmake --build sensor_runtime/tof_experiment/build` |
| 그래프 그리기, DA-2K 준비 | `python3 -m venv .venv-tools && .venv-tools/bin/pip install -r requirements-tools.txt` |

## 4. 측정할 때 지킨 것

- **입력:** 지연을 비교할 때는 카메라 대신 MOT17 영상(1280×720, 원래 fps)을 넣었다. 매번 같은 입력이 들어가게 하려는 것이다.
- **회차:** 조건마다 3회, 회차당 60 s였고, 앞 10 s는 워밍업으로 뺐다. 조건끼리 회차를 섞어 돌렸다.
- **기록:** 측정하는 동안 온도와 클럭 상한을 1초마다 기록했다(`thermal_log.py`).
- **그 밖의 조건:** 다른 무거운 프로세스는 띄우지 않았다. 보드는 실내 책상 위에 두었고, 따로 냉각하지 않았다.
