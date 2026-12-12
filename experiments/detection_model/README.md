# Object detection model comparison

Run from the repository root after the [segmentation experiment](../segment_model/README.md). Compares 4 models on CamVid mAP50 and MOT17 latency.

```bash
(
set -e
cd experiments/detection_model
bash scripts/prepare_models.sh
cd detlab
for m in yolov8n_w8a16 yolo11n_w8a8 yolox_s_w8a8 yolox_s_w8a16; do
    python3 eval_camvid.py "$m"
done
bash ../scripts/run_video.sh
python3 diag_heads.py
python3 size_breakdown.py
python3 analyze.py
)
```

Results are in `results/summary.json`. The depth experiment needs `results/video/yolov8n_w8a16_dets.npz`. The YOLO11n DLC conversion failure does not affect the four compared models.

## Folder structure

| Path | Contents |
|---|---|
| `candidates_info/` | Specifications and references for each candidate detection model |
| `detlab/` | Inference, detection accuracy evaluation and analysis code |
| `models/` | Per-model metadata and QNN conversion logs |
| `scripts/` | Model preparation and video experiment scripts |
| `results/camvid/` | CamVid detection accuracy results |
| `results/video/` | MOT17 inference results per model and trial |
| `results/vis/` | Detection visualizations |
| `results/summary.json` | Summary of all models |
| `EXPERIMENT_DESIGN.md` | Evaluation design based on the test1/test2 videos (in Korean) |
| `REPORT.md` | Earlier report based on the test1/test2 videos (in Korean). See `results/summary.json` for the MOT17 results |
