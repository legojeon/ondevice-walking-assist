#!/usr/bin/env bash
# GPU/CPU 비전용 float TFLite 3개를 Qualcomm AI Hub 공개 릴리스(v0.67.0)에서 받는다.
# 측정에 쓴 파일과 sha256이 같다 (models/tflite/SHA256SUMS).
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
OUT="$HERE/models/tflite"
VER="${AIHUB_VERSION:-v0.67.0}"
BASE="https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models"
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
mkdir -p "$OUT/cache"

fetch() {  # <AI Hub 모델 이름> <저장 이름>
  local model="$1" dest="$2"
  if [ -f "$OUT/$dest" ]; then echo "있음: $dest"; return; fi
  echo "받는 중: $model ($VER)"
  curl -fsSL --retry 3 -o "$TMP/$model.zip" "$BASE/$model/releases/$VER/$model-tflite-float.zip"
  python3 -I - "$TMP/$model.zip" "$model-tflite-float/$model.tflite" "$OUT/$dest" <<'PY'
import sys, zipfile, shutil
zf, member, dest = sys.argv[1:]
with zipfile.ZipFile(zf) as z, z.open(member) as src, open(dest, 'wb') as dst:
    shutil.copyfileobj(src, dst)
PY
}

fetch ffnet_78s_lowres ffnet.tflite
fetch midas            midas.tflite
fetch yolox            yolox.tflite
(cd "$OUT" && sha256sum -c SHA256SUMS)
