# On-device Walking Assistance on Rubik Pi 3

A real-time walking assistant that runs entirely on a Rubik Pi 3 (Qualcomm QCS6490). It combines a camera, an 8×8 ToF sensor and a 60 GHz mmWave radar to find nearby objects and their distances. Urgent hazards trigger instant alerts, and an on-device language model turns the scene into a short spoken-style guidance sentence. No cloud connection is needed.

<p align="center">
  <img src="docs/figures/demo.gif" width="640" alt="Web viewer running on the Rubik Pi 3: camera view with YOLOX detections, radar points and the ToF depth grid on the left; SLM guidance sentences and CPU emergency alerts on the right">
  <br><sub>Live web viewer on the Rubik Pi 3 (<code>python3 pipeline/run.py --demo</code>). Left: detections, radar points and ToF depth. Right: SLM guidance and CPU emergency alerts.</sub>
</p>

## Why on-device?

A walking assistant has to react within a fraction of a second, keep working without a network, and must not stream camera images of the street to a server. The system therefore answers three questions on the board itself, for every frame:

- **What** is around the user? (object detection)
- **Where** is it? (distance from ToF, radar or monocular depth)
- **Is it getting closer?** (tracking over time)

## System architecture

The QCS6490 has three compute units: Kryo CPU cores, an Adreno 643 GPU and a Hexagon (HTP v68) NPU. We place each stage on the unit that suits it best, as shown below.

<p align="center">
  <img src="docs/figures/pipeline_overview.png" width="900" alt="Pipeline: camera → NPU (YOLOX-S, MiDaS) → CPU alignment with ToF and radar → latest-only queue → GPU Qwen3-0.6B → guidance sentence; CPU rule-based alerts are emitted directly">
</p>

1. **NPU: perception.** Each 1280×720 camera frame goes through YOLOX-S for object detection and MiDaS for relative depth. Both models are W8A8 QNN context binaries. Camera frames and model tensors live in shared CPU–NPU buffers (rpcmem), so no extra copies are made. Two slots let capture and inference overlap.
2. **CPU: sensor fusion and alerts.** Every detection is matched with a distance. The ToF 8×8 grid is used first, then the radar, then MiDaS depth scaled to meters. Objects are tracked across frames to tell whether they are approaching. Nearby or suddenly approaching hazards trigger a rule-based alert immediately, without waiting for the language model.
3. **GPU: language guidance.** The latest scene summary goes through a latest-only queue to Qwen3-0.6B (Q8_0, llama.cpp with OpenCL on Adreno). The model writes a short guidance sentence. Stale scenes are dropped, so the guidance never lags far behind the camera.

## Key results

All measurements were taken on the board with MOT17 videos (sequences 02, 04, 05 and 09, three 60 s trials each).

| Experiment | Result |
|---|---|
| Device placement (vision / SLM) | **NPU / GPU**: 17 ms camera→alignment, 1.57 s camera→guidance, 30 FPS. GPU / GPU takes 3.79 s (2.4× slower), CPU / CPU takes 11.42 s (7.3× slower). |
| Shared CPU–NPU buffers | Camera→alignment latency is 17.3 ms with shared buffers and 23.4 ms without them (+35%). |
| Distance sensors (person, 0.6–3.0 m) | ToF detects ≥ 98.8% of frames up to 1.8 m, but only 21% at 2.4 m and 0% at 3.0 m. Radar still detects 77.5% at 3.0 m. |
| Model selection | 8 segmentation, 4 detection and 3 depth models were compared on accuracy and on-device latency. This led to YOLOX-S and MiDaS for the final pipeline. |

## Requirements

| Item | Version / model |
|---|---|
| Board | Rubik Pi 3 (Qualcomm QCS6490, Hexagon HTP v68, Adreno 643) |
| OS | Ubuntu 24.04.5 LTS |
| AI runtime | Qualcomm AI Runtime (QAIRT) 2.46.0.260424121129 |
| Camera | CSI camera (IMX708) |
| ToF sensor | ST VL53L7CX on I2C (`/dev/i2c-1`) |
| Radar | TI IWRL6432BOOST on USB (`/dev/ttyACM0`) |
| Host PC (optional) | Any Linux PC with Python 3.12, used only to view results and plots |

The pipeline is built and run **on the board**. A host PC is only needed for viewing the web demo through an SSH tunnel, or for re-plotting the included results.

## Installation

Run all commands on the board from the repository root. [ENVIRONMENT.md](ENVIRONMENT.md) contains the same steps with more detail.

**1. System packages.** First run `install_ppa_pkgs.sh` from the [Rubik Pi setup scripts](https://github.com/rubikpi-ai/rubikpi-script/tree/ubuntu_setup). Then check that `apt-cache policy qairt-libs` shows QAIRT 2.46.0.

```bash
chmod +x scripts/*.sh common/qnn_bridge/build.sh experiments/*/scripts/*.sh pipeline/scripts/*.sh
sudo apt install qairt-libs qairt-headers qairt-tools qairt-dsp-binaries libqnn-dev qnn-tools \
    cmake ninja-build g++ git curl wget unzip binutils psmisc opencl-headers \
    python3-venv python3-serial python3-numpy python3-opencv ffmpeg
python3 -m venv .venv-tools
.venv-tools/bin/pip install -r requirements-tools.txt
```

The device placement experiment also needs TFLite C 2.16.1 (`sudo apt install libtensorflow-lite-c-qcom2`).

**2. Libraries and models.** This step builds llama.cpp at a fixed commit with the Adreno OpenCL backend. It also downloads the vision models from Qualcomm AI Hub, compiles them into QNN context binaries, and downloads the Qwen3-0.6B GGUF. Checksums are verified at the end.

```bash
(
set -e
cd pipeline/third_party
mkdir -p debs && cd debs
apt-get download libglib2.0-dev libgstreamer1.0-dev libgstreamer-qcom1.0-dev \
    libgstreamer-plugins-base1.0-dev libgstreamer-plugins-qcom-base1.0-dev
for d in *.deb; do dpkg-deb -x "$d" ../sysroot; done
cd ..
git clone https://github.com/ggml-org/llama.cpp
cd llama.cpp
git checkout e300919cc704ddde3a8a8346a8714f57eeeee71b
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release \
  -DGGML_OPENCL=ON -DGGML_OPENCL_USE_ADRENO_KERNELS=ON -DGGML_OPENCL_EMBED_KERNELS=ON \
  -DBUILD_SHARED_LIBS=ON -DLLAMA_OPENSSL=OFF -DLLAMA_BUILD_TESTS=OFF \
  -DOpenCL_LIBRARY=/usr/lib/aarch64-linux-gnu/libOpenCL.so.1 -DOpenCL_INCLUDE_DIR=/usr/include
cmake --build build -j6
cd ../..
bash scripts/prepare_models.sh
mkdir -p models/slm && wget -O models/slm/Qwen3-0.6B-Q8_0.gguf \
  https://huggingface.co/Qwen/Qwen3-0.6B-GGUF/resolve/23749fefcc72300e3a2ad315e1317431b06b590a/Qwen3-0.6B-Q8_0.gguf
(cd models/slm && sha256sum -c ../slm_SHA256SUMS)
diff -u models/manifest.json models/manifest.generated.json
)
```

**3. Sensors.** Connect the ToF sensor to `/dev/i2c-1` and make sure your user is in the `i2c` group. Install the udev rule for the radar, then reconnect it.

```bash
sudo cp sensor_runtime/mmwave_experiment/radar-camera-fusion/78-mm-iwrl6432-xds110.rules /etc/udev/rules.d/
sudo udevadm control --reload
```

## Usage

The main entry point is [`pipeline/run.py`](pipeline/run.py). It launches the C++ pipeline built from [`pipeline/src/`](pipeline/src/).

```bash
cd pipeline
cmake -S . -B build -G Ninja && cmake --build build -j4
./build/unit_tests              # unit tests
python3 run.py --duration 30    # run for 30 s and print guidance
```

- Lines starting with `[CPU]` are emergency alerts. Lines starting with `[SLM]` are guidance sentences.
- `python3 run.py --demo` starts the web viewer shown above on port 8991. From a PC, open a tunnel with `ssh -N -L 8991:127.0.0.1:8991 ubuntu@BOARD_IP` and browse to http://127.0.0.1:8991/.
- Add `--no-radar` if the radar is not connected, or `--ffnet` to also run FFNet segmentation (off by default).
- Each run writes `events.jsonl` (per-frame log) and `summary.json` (latency and FPS statistics) to `pipeline/results/run/`.

All settings are in [`pipeline/configs/pipeline.json`](pipeline/configs/pipeline.json). The most relevant ones are:

| Key | Meaning |
|---|---|
| `input` | Camera or video file source, resolution and frame rate |
| `npu` | Vision models, HTP burst mode, optional FFNet segmentation |
| `pipeline.shared_buffers`, `pipeline.num_slots` | Shared CPU–NPU buffers on/off and number of pipelined slots |
| `tof`, `radar`, `align` | Sensor enable flags, field of view and alignment parameters |
| `emergency` | Distance thresholds for the rule-based alerts |
| `slm` | Language model path, token limit, maximum scene age and repeat interval |
| `visualization`, `run` | Web viewer port and frame rate; run duration and output folder |

## Reproducing the experiments

Each experiment folder has its own README with the exact commands and the results we measured. The datasets used (CamVid, DA-2K, MOT17) are described in [DATASETS.md](DATASETS.md). The sub-folder documentation is written in Korean.

| Experiment | What it compares | Setup steps |
|---|---|---|
| [Segmentation models](experiments/segment_model/README.md) | 8 models, CamVid mIoU and MOT17 latency | 1, datasets |
| [Detection models](experiments/detection_model/README.md) | 4 models, CamVid mAP50 and MOT17 latency | 1, datasets |
| [Depth models](experiments/depth_model/README.md) | DAv2-Small and two MiDaS builds, DA-2K accuracy and latency | 1, datasets |
| [Person distance](experiments/person_distance/README.md) | ToF vs radar detection rate and error from 0.6 m to 3.0 m | 1, 3 |
| [Device placement](experiments/device_placement/README.md) | Vision and SLM on NPU / GPU / CPU: FPS and guidance latency | 1, 2, MOT17 |
| [Shared buffers](experiments/shared_buffer/README.md) | Per-stage latency with and without shared CPU–NPU buffers | 1, 2, MOT17 |

### Checking the included results on a PC

The measured logs are included, so you can regenerate the plots and the distance table without a board (Ubuntu, Python 3.12):

```bash
(
set -e
python3 -m venv .venv-tools
py=.venv-tools/bin/python
"$py" -m pip install -r requirements-tools.txt
out=$(mktemp -d ./check.XXXXXX)
RUN_DIR=experiments/device_placement/results/mot17 "$py" experiments/device_placement/scripts/plot_latency.py "$out/device"
RUN_DIR=experiments/shared_buffer/results/shared "$py" experiments/shared_buffer/scripts/plot_shared_stacked.py "$out/shared.png"
cp experiments/person_distance/data/20261206/*.jsonl "$out/"
"$py" -B experiments/person_distance/analyze.py "$out"
"$py" -B experiments/person_distance/plot.py "$out"
diff experiments/person_distance/data/20261206/results.csv "$out/results.csv"
echo "$out"
)
```

If `diff` prints nothing, the distance table matches. The plots are written to `device/`, `shared.png` and `plots/` in the printed folder. The per-trial raw logs of the device placement and shared buffer experiments are in `experiments/raw_logs.tar.xz` (82 MB unpacked). Run `tar -xJf experiments/raw_logs.tar.xz` from the repository root to restore them in place.

## Repository structure

| Path | Contents |
|---|---|
| `pipeline/` | Real-time walking assistance pipeline (C++ sources, configs, web viewer, unit tests, `run.py`) |
| `pipeline/presentation/` | Final presentation and result charts |
| `experiments/` | Code and measured results for the six experiments above |
| `sensor_runtime/` | ToF and mmWave radar drivers, recorders and viewers |
| `common/` | QNN inference bridge used by the model experiments, COCO class list |
| `assets/team_models/` | Model binaries and DLC files we converted for the experiments |
| `scripts/` | Dataset download, preprocessing and experiment setup scripts |
| `datasets/` | Download location for datasets (empty in the repository) |
| `docs/figures/` | Demo GIF and pipeline figure used in this README |
| `ENVIRONMENT.md`, `DATASETS.md` | Detailed environment setup and dataset instructions |
| `requirements-tools.txt` | Python packages for plotting and dataset preparation |

## External code and models

| Component | Source | Our use |
|---|---|---|
| YOLOX-S, MiDaS, FFNet (W8A8) | [Qualcomm AI Hub](https://aihub.qualcomm.com/) release v0.67.0 | Compiled to QNN context binaries for HTP v68 by `pipeline/scripts/prepare_models.sh`. Pre/post-processing is our own. |
| Qwen3-0.6B (Q8_0 GGUF) | [Qwen/Qwen3-0.6B-GGUF](https://huggingface.co/Qwen/Qwen3-0.6B-GGUF) | Unmodified; prompt and scene summary are our own |
| llama.cpp | [ggml-org/llama.cpp](https://github.com/ggml-org/llama.cpp) at `e300919` | Built with the Adreno OpenCL backend, used as a library |
| VL53L5CX ULD driver | STMicroelectronics | ToF driver in `pipeline/third_party/vl53l5cx_uld` |
| nlohmann/json | [nlohmann/json](https://github.com/nlohmann/json) | JSON parsing in the C++ pipeline |
| pymmw (MIT) | [m6c7l/pymmw](https://github.com/m6c7l/pymmw) | Adapted for the IWRL6432 in `sensor_runtime/mmwave_experiment/pymmw-iwrl6432` |
| CamVid, DA-2K, MOT17 | See [DATASETS.md](DATASETS.md) | Evaluation and latency benchmarks only |

Everything else was written by the team. This includes the camera capture, shared-buffer management, NPU pipelining, sensor alignment and tracking, emergency rules, the SLM scheduler, the web viewer, and all experiment and analysis scripts.

## Team

Term project of Team 7 for KAIST AIS.40005 & EE.40016 Introduction to On-device AI (Autumn 2026).

| Name | GitHub |
|---|---|
| Sungjeh Oh | [@SungJehOh](https://github.com/SungJehOh) |
| Jaewoo Jeon | [@legojeon](https://github.com/legojeon) |
