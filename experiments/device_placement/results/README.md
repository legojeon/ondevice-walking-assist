# Device placement results

The [included results](mot17/README.md) are in `mot17/`. New measurements are written to `rerun.*/`.

`MOT17-02/`, `MOT17-04/`, `MOT17-05/` and `MOT17-09/` hold the results for each input video.

| Folder | Vision device | SLM device |
|---|---|---|
| `npu_gpu/` | NPU | GPU |
| `gpu_gpu/` | GPU | GPU |
| `cpu_cpu/` | CPU | CPU |
| `npu_npu/` | NPU | NPU |
| `gpu_npu/` | GPU | NPU |

Each placement's `trial1/`–`trial3/` holds the results of one trial.

| File | Contents |
|---|---|
| `config.json` | Run settings |
| `events.jsonl` | Per-frame processing and SLM call log |
| `summary.json` | Throughput and per-stage latency statistics |
| `timing.json` | Measurement start and end times |
| `stdout.log`, `stderr.log` | Run logs |

Compare the placements with `comparison.csv` and `comparison.md` in each video folder.

In the GitHub repository, `config.json`, `events.jsonl`, `stdout.log`, `stderr.log` and the other run logs are not stored as files. They are compressed into `experiments/raw_logs.tar.xz`. Run `tar -xJf experiments/raw_logs.tar.xz` from the repository root to restore them in place.
