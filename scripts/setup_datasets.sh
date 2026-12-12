#!/usr/bin/env bash
# 실험에 쓰는 데이터셋을 제출본 datasets/ 아래에 받아 정리한다. 이미 있는 것은 건너뛴다.
#   scripts/setup_datasets.sh            # 전부 (camvid, da2k, mot17)
#   scripts/setup_datasets.sh camvid da2k
# 자세한 내용: DATASETS.md
set -euo pipefail
SUB="$(cd "$(dirname "$0")/.." && pwd)"
D="$SUB/datasets"
PY=${PYTHON:-python3}
want=${*:-camvid da2k mot17}
mkdir -p "$D"
for name in $want; do
  case $name in
    camvid|da2k)
      if [ -f "$D/$name/manifest.json" ]; then echo "[skip] $name"; continue; fi
      echo "[get] $name"
      "$PY" "$SUB/scripts/prepare_quality_data.py" --root "$D" "$name" ;;
    mot17)
      if [ ! -d "$D/mot17/MOT17/train" ]; then
        mkdir -p "$D/mot17"
        [ -f "$D/mot17/MOT17.zip" ] || curl -fL --retry 3 -C - https://motchallenge.net/data/MOT17.zip -o "$D/mot17/MOT17.zip"
        echo "[unzip] MOT17 train"
        (cd "$D/mot17" && unzip -q -o MOT17.zip 'MOT17/train/*')
      fi
      if ls "$D"/mot17_720p/MOT17-*.mp4 >/dev/null 2>&1; then echo "[skip] mot17_720p"
      else "$SUB/experiments/device_placement/scripts/make_mot17_videos.sh" "$D/mot17/MOT17/train" "$D/mot17_720p"; fi ;;
    *) echo "unknown dataset: $name" >&2; exit 1 ;;
  esac
done
echo "datasets ready: $D"
