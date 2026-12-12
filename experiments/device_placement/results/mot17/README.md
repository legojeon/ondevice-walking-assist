# Device placement measurements

`MOT17-*/comparison.csv` compares the placements for each sequence. Per-trial latency and throughput are in each placement's `trial*/summary.json`.

The values below are the median of 9 per-trial p50 values from the 30 fps sequences 02, 04 and 09. Sequence 05 (14 fps) is aggregated separately.

| Vision / SLM | Camera → alignment | Camera → guidance done | Throughput (FPS) |
|---|---:|---:|---:|
| CPU / CPU | 1,301.24 ms | 11.42 s | 1.52 |
| GPU / GPU | 246.28 ms | 3.79 s | 6.64 |
| NPU / GPU | 17.03 ms | 1.57 s | 30.02 |
