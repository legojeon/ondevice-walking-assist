# Device placement comparison

Places the vision models and Qwen3-0.6B on NPU/GPU, GPU/GPU and CPU/CPU, and compares throughput and guidance latency. GPU vision uses the TFLite GPU delegate, with ARG_MAX and CAST running on the CPU.

Run from the repository root after [environment setup](../../ENVIRONMENT.md) steps 1–2. Each placement is measured 3 times on each of the 4 MOT17 videos. Each trial lasts 60 seconds, and the first 10 seconds are excluded.

```bash
(
set -e
scripts/setup_datasets.sh mot17
scripts/link_experiments.sh
cd experiments/device_placement
scripts/fetch_tflite.sh
cmake -S . -B build -G Ninja
cmake --build build -j4
RUN_DIR=$(mktemp -d results/rerun.XXXXXX)
export RUN_DIR
scripts/bench_mot17_all.sh 02 04 05 09
../../.venv-tools/bin/python scripts/plot_latency.py "$RUN_DIR/plots"
)
```

Check `MOT17-*/comparison.csv` and `plots/` in the printed `RUN_DIR`. The [included results](results/mot17/README.md) also contain the two configurations with the [SLM on the NPU](docs/NPU_SLM_HANDOFF.md).

## Folder structure

| Path | Contents |
|---|---|
| `configs/` | Device assignment and pipeline settings |
| `docs/` | Pipeline diagram and how to run the SLM on the NPU |
| `include/` | C++ headers |
| `models/tflite/` | CPU/GPU vision model storage and checksums |
| `models/slm_npu/` | Qwen3 config and tokenizer for the NPU |
| [`results/`](results/README.md) | Inference results, run logs and temperature records per placement |
| `scripts/` | Model preparation, repeated measurements per placement and plotting |
| `src/` | Pipeline source code for the placement comparison |
| `tests/` | Pipeline unit tests |
| `viewer/` | Live web visualization |
| `CMakeLists.txt` | C++ build settings |
| `run.py` | Sets the devices and input video, then runs the pipeline |

For the shared source layout, see the [pipeline README](../../pipeline/README.md). The differences are:

- `src/qnn/`: NPU vision inference with QNN
- `src/tflite/`: CPU/GPU vision inference with TFLite
- `src/slm/`: SLM inference on CPU, GPU or NPU
