# Shared buffer comparison

Vision runs on the NPU and Qwen3-0.6B on the GPU. With shared buffers, the NV12 camera frame is written directly into the input tensor. Without them, the full frame is converted to RGB and the QNN inputs and outputs are copied.

Run from the repository root after [environment setup](../../ENVIRONMENT.md) steps 1–2. Each condition is measured 3 times on each of the 4 MOT17 videos. Each trial lasts 60 seconds, and the first 10 seconds are excluded.

```bash
(
set -e
scripts/setup_datasets.sh mot17
scripts/link_experiments.sh
cd experiments/shared_buffer
cmake -S . -B build -G Ninja
cmake --build build -j4
RUN_DIR=$(mktemp -d results/rerun.XXXXXX)
export RUN_DIR
scripts/bench_shared_mot17.sh 02 04 05 09
../../.venv-tools/bin/python scripts/plot_shared_stacked.py "$RUN_DIR/stacked.png"
)
```

Check `MOT17-*/comparison.csv` and `stacked.png` in the printed `RUN_DIR`. See the [included results and how they are aggregated](results/shared/README.md).

## Folder structure

| Path | Contents |
|---|---|
| `configs/` | Shared buffer on/off and pipeline settings |
| `docs/` | Pipeline diagram and the code that generates it |
| `include/` | C++ headers |
| `results/shared/` | Measurements and run logs with and without shared buffers |
| `scripts/` | Repeated measurements, temperature logging and plotting |
| `src/` | Pipeline source code for the shared buffer comparison |
| `tests/` | Pipeline unit tests |
| `viewer/` | Live web visualization |
| `CMakeLists.txt` | C++ build settings |
| `run.py` | Sets shared buffer mode and input video, then runs the pipeline |

For the shared source layout, see the [pipeline README](../../pipeline/README.md). The differences are:

- `src/memory/`: shared memory allocation and management
- `src/qnn/`: preprocessing and NPU input/output handling with or without shared buffers
- `src/profiling/`: per-stage latency measurement and statistics
