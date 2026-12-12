# Depth model comparison

Run from the repository root after the [detection experiment](../detection_model/README.md). Compares DAv2-Small and two MiDaS builds on DA-2K accuracy and MOT17 latency.

```bash
(
set -e
cd experiments/depth_model
bash scripts/prepare_models.sh
cd depthlab
for m in team_dav2s_w8a16 team_midas_w8a8 aihub_midas_w8a8; do
    python3 eval_da2k.py "$m"
done
bash ../scripts/run_video.sh
python3 analyze.py
)
```

Results are in `results/summary.json`. DAv2-Small uses the included `depth_htp_local_w8a16.bin`, so the experiment still runs if the AI Hub Depth Anything conversion fails.

## Folder structure

| Path | Contents |
|---|---|
| `candidates_info/` | Specifications and references for each candidate depth model |
| `depthlab/` | Inference, relative depth accuracy evaluation and analysis code |
| `models/` | Per-model metadata and QNN conversion logs |
| `scripts/` | Model preparation and video experiment scripts |
| `results/da2k/` | DA-2K relative depth accuracy results |
| `results/video/` | MOT17 inference results per model and trial |
| `results/vis/` | Depth visualizations |
| `results/summary.json` | Summary of all models |
| `REPORT.md` | Earlier report based on the test1/test2 videos (in Korean). See `results/summary.json` for the MOT17 results |
