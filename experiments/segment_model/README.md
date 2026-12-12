# Segmentation model comparison

Compares 8 models on CamVid mIoU, MOT17 latency and sidewalk detection. Run from the repository root after [data preparation](../../DATASETS.md).

```bash
(
set -e
cd experiments/segment_model
bash scripts/prepare_models.sh
python3 seglab/cache_frames.py
bash scripts/run_all.sh
python3 seglab/sidewalk_segment.py
python3 seglab/analyze.py
)
```

Per-model accuracy and latency are in `results/summary.json`, and sidewalk ratios are in `results/sidewalk_segment.json`. The detection and depth experiments reuse `work/frames/` and `results/video/`.

## Folder structure

| Path | Contents |
|---|---|
| `candidates_info/` | Specifications and references for each candidate segmentation model |
| `models/` | Per-model metadata and QNN conversion logs |
| `scripts/` | Model preparation and full experiment scripts |
| `seglab/` | Video preprocessing, inference, accuracy evaluation and analysis code |
| `results/camvid/` | CamVid accuracy results |
| `results/video/` | MOT17 inference results per model and trial |
| `results/vis/` | Segmentation and performance visualizations |
| `results/summary.json` | Summary of all models |
| `REPORT.md` | Earlier report based on the test1/test2 videos (in Korean). See `results/summary.json` for the MOT17 results |
