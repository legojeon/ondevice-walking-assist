#!/usr/bin/env bash
# 세 Vision 모델 확보 → QAIRT 2.46 HTP context binary 생성 → 입출력 사양 기록
#   FFNet-78S-LowRes (Cityscapes 분할), YOLOX-S (COCO 검출), MiDaS v2.1 small (상대 깊이)
# 출처: Qualcomm AI Hub Models v0.67.0 공개 release asset (QNN DLC, w8a8)
# 사용: bash scripts/prepare_models.sh
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
REL=v0.67.0
BASE=https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models
QAIRT_EXPECT=2.46.0.260424121129
GEN=qnn-context-binary-generator
BACKEND=/usr/lib/libQnnHtp.so
DLCMODEL=/usr/lib/libQnnModelDlc.so

got=$(strings "$BACKEND" | grep -oE '2\.46\.0\.[0-9]{6,}' | sort -u | head -1 || true)
[ "$got" = "$QAIRT_EXPECT" ] || { echo "QAIRT 버전 불일치: $got (기대 $QAIRT_EXPECT)"; exit 1; }

declare -A MODELS=( [ffnet]=ffnet_78s_lowres [yolox]=yolox [midas]=midas )
mkdir -p "$ROOT/models/download" "$ROOT/models/context"
manifest="$ROOT/models/manifest.json"; echo '{' > "$manifest.tmp"; first=1
for key in ffnet yolox midas; do
  id=${MODELS[$key]}; name=$id-qnn_dlc-w8a8; zip="$ROOT/models/download/$name.zip"
  [ -f "$zip" ] || curl -fsSL --retry 3 "$BASE/$id/releases/$REL/$name.zip" -o "$zip.part" && mv -f "$zip.part" "$zip" 2>/dev/null || true
  [ -f "$zip" ] || { echo "다운로드 실패: $name"; exit 1; }
  d="$ROOT/models/download/$name"; rm -rf "$d"; mkdir -p "$d"; unzip -q -o "$zip" -d "$d"
  meta=$(find "$d" -name metadata.json | head -1); dlc=$(find "$d" -name '*.dlc' | head -1)
  out="$ROOT/models/context/$key"; mkdir -p "$out"; cp "$meta" "$out/metadata.json"
  find "$d" -name labels.txt -exec cp {} "$out/labels.txt" \; || true
  if ! $GEN --backend $BACKEND --model $DLCMODEL --dlc_path "$dlc" --binary_file "$key" --output_dir "$out" > "$out/compile.log" 2>&1; then
    echo "context 생성 실패: $key ($(grep -m1 -E 'ERROR' "$out/compile.log"))"; exit 1
  fi
  zsha=$(sha256sum "$zip" | cut -d' ' -f1); csha=$(sha256sum "$out/$key.bin" | cut -d' ' -f1)
  [ $first = 1 ] || echo ',' >> "$manifest.tmp"; first=0
  printf '  "%s": {"aihub_id": "%s", "release": "%s", "zip": "%s", "zip_sha256": "%s", "context": "models/context/%s/%s.bin", "context_sha256": "%s", "qairt": "%s"}' \
    "$key" "$id" "$REL" "$name.zip" "$zsha" "$key" "$key" "$csha" "$QAIRT_EXPECT" >> "$manifest.tmp"
  echo "OK $key  context=$(du -h "$out/$key.bin" | cut -f1)"
done
echo -e '\n}' >> "$manifest.tmp"; mv "$manifest.tmp" "$manifest"
python3 - "$ROOT" <<'EOF'
import json, sys, pathlib
root = pathlib.Path(sys.argv[1])
for k in ('ffnet', 'yolox', 'midas'):
    m = json.load(open(root / 'models/context' / k / 'metadata.json'))['model_files'][0]
    io = lambda xs: [(x['name'], x['shape'], x['dtype'].replace('DTYPE_', ''), x.get('quantization_parameters')) for x in xs]
    print(k, 'IN', io(m['inputs']), '\n   OUT', io(m['outputs']))
EOF
