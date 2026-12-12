# Experiment data

After [environment setup step 1](ENVIRONMENT.md), run the following on the board from the repository root. The full download is about 6.8 GB and takes about 10 GB after extraction.

```bash
PYTHON=.venv-tools/bin/python scripts/setup_datasets.sh
common/qnn_bridge/build.sh
```

| Data | Used for | Location |
|---|---|---|
| [CamVid](https://github.com/alexgkendall/SegNet-Tutorial), 233 images | Segmentation and detection accuracy | `datasets/camvid/` |
| [DA-2K](https://huggingface.co/datasets/depth-anything/DA-2K), 1,033 images | Relative depth accuracy | `datasets/da2k/` |
| [MOT17](https://motchallenge.net/data/MOT17/) sequences 02, 04, 05, 09 | Video latency and stability | `datasets/mot17_720p/` |
| 12 ToF and radar recordings | Person distance analysis | `experiments/person_distance/data/20261206/` |

The device placement and shared buffer experiments only need `scripts/setup_datasets.sh mot17`. The model comparison converts MOT17 to 640×360 at 10 fps (1,323 frames) and processes it three times per model. Run segmentation → detection → depth in that order. Each experiment writes to its own `results/` folder, so extract a separate copy of the repository if you want to keep the included results.
