# Real-time walking guidance

Finish [environment setup](../ENVIRONMENT.md) steps 1–3, then run from the repository root.

```bash
(
set -e
cd pipeline
cmake -S . -B build -G Ninja && cmake --build build -j4
./build/unit_tests
python3 run.py --duration 30
)
```

`[CPU]` lines are emergency alerts and `[SLM]` lines are guidance sentences. Settings are in `pipeline/configs/pipeline.json`. Each run writes `events.jsonl` and `summary.json` to `pipeline/results/run/`.

Start the web viewer with `python3 pipeline/run.py --demo`. On a PC, connect with `ssh -N -L 8991:127.0.0.1:8991 ubuntu@BOARD_IP` and open the [viewer](http://127.0.0.1:8991/). Add `--no-radar` if the radar is not connected.

## Folder structure

| Path | Contents |
|---|---|
| `configs/` | Model, sensor, inference and pipeline settings |
| `docs/` | Pipeline diagram and the code that generates it |
| `include/` | C++ headers |
| `models/` | Model download info, checksums and model storage |
| `presentation/` | Final presentation, result charts and the code that builds the deck |
| `scripts/` | Model download/conversion and radar data capture |
| `src/` | Pipeline source code |
| `tests/` | Unit tests for each pipeline component |
| `third_party/` | External libraries and sensor drivers |
| `viewer/` | Live web visualization |
| `CMakeLists.txt` | C++ build settings |
| `run.py` | Pipeline launcher |

### Source code (`src/`)

| Path | Contents |
|---|---|
| `main.cpp` | Runs the whole pipeline and manages threads |
| `alert/` | CPU rule-based emergency alerts |
| `alignment/` | Aligns and fuses detections with depth and distance sensor data |
| `camera/` | GStreamer camera capture |
| `memory/` | Shared CPU–NPU memory allocation and management |
| `profiling/` | Per-stage timing and statistics |
| `qnn/` | Vision model preprocessing, NPU inference with QNN, and postprocessing |
| `radar/` | mmWave radar data reception and object association |
| `sensor/` | ToF sensor initialization and distance capture |
| `slm/` | Qwen3 inference with llama.cpp and guidance sentence generation |
| `temporal/` | Object tracking and motion over time |
| `viewer/` | Data for the live visualization |

`include/` holds the headers matching `src/` and the shared data structures (`common/`, `scene/`).
