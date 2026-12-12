#!/usr/bin/env bash
# Qualcomm AI Hub v0.67.0 QNN DLC 다운로드 → 보드 QAIRT 2.46 HTP context binary 변환
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
REL=v0.67.0
BASE=https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models
MODELS=(
  ddrnet23_slim:w8a8
  ffnet_40s:w8a8
  ffnet_54s:w8a8
  ffnet_78s:w8a8
  ffnet_78s_lowres:w8a8
  ffnet_122ns_lowres:w8a8
  pidnet:w8a8
  segformer_base:w8a8
  segformer_base:w8a16
)
mkdir -p "$ROOT/downloads" "$ROOT/models"
for item in "${MODELS[@]}"; do
  id=${item%%:*}; prec=${item##*:}; name="$id-qnn_dlc-$prec"
  dir="$ROOT/downloads/$name"
  if [ ! -f "$dir.zip" ]; then
    curl -fsSL "$BASE/$id/releases/$REL/$name.zip" -o "$dir.zip.part" && mv "$dir.zip.part" "$dir.zip"
  fi
  rm -rf "$dir"; mkdir -p "$dir"; unzip -q -o "$dir.zip" -d "$dir"
  src=$(dirname "$(find "$dir" -name metadata.json | head -1)")
  dlc=$(find "$src" -name '*.dlc' | head -1)
  out="$ROOT/models/${id}_${prec}"
  mkdir -p "$out"
  cp "$src/metadata.json" "$out/"; [ -f "$src/labels.txt" ] && cp "$src/labels.txt" "$out/"
  if [ ! -f "$out/ctx.bin" ]; then
    qnn-context-binary-generator --backend /usr/lib/libQnnHtp.so --model /usr/lib/libQnnModelDlc.so \
      --dlc_path "$dlc" --binary_file ctx --output_dir "$out" > "$out/compile.log" 2>&1 \
      || { echo "FAIL $id $prec (see $out/compile.log)"; continue; }
  fi
  sha=$(sha256sum "$dir.zip" | cut -c1-16)
  echo "OK  ${id}_${prec}  zip_sha256=$sha  ctx=$(du -h "$out/ctx.bin" | cut -f1)"
done
