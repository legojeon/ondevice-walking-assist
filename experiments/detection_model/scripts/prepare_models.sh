#!/usr/bin/env bash
# 검출 모델 준비: Tier A(팀 artifact 링크 + YOLO11n W8A16 변환 시도), Tier B(AI Hub YOLOX-S DLC → context)
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TEAM="$(cd "$ROOT/../../assets/team_models" && pwd)"   # 팀이 만든 context binary, DLC (제출본 assets/team_models)
BASE=https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/yolox/releases/v0.67.0
GEN() { qnn-context-binary-generator --backend /usr/lib/libQnnHtp.so --model /usr/lib/libQnnModelDlc.so \
          --dlc_path "$1" --binary_file ctx --output_dir "$2" > "$2/compile.log" 2>&1; }
mkdir -p "$ROOT/models" "$ROOT/downloads"
cd "$ROOT/models"
# A1, A2: 팀 export (번들에 포함)
mkdir -p yolov8n_w8a16 yolo11n_w8a8
ln -sf "$TEAM/detector_htp.bin" yolov8n_w8a16/ctx.bin
ln -sf "$TEAM/yolo11n_aihub_w8a8.bin" yolo11n_w8a8/ctx.bin
# A3, (참고) float IO: v68에서 실패가 예상됨 — 실패 로그를 남기는 것이 목적
for n in yolo11n_w8a16 yolo11n_floatio; do
  mkdir -p $n
  if [ -f "$TEAM/$n.dlc" ]; then GEN "$TEAM/$n.dlc" $n && echo "OK  $n" || echo "FAIL $n ($(grep -m1 -oE 'expected >= [0-9]+' $n/compile.log))"
  else echo "SKIP $n (DLC 없음)"; fi
done
# B1–B3: AI Hub YOLOX-S
for p in w8a8 w8a16 w8a8_mixed_int16; do
  z="$ROOT/downloads/yolox-qnn_dlc-$p.zip"; d="$ROOT/downloads/yolox-qnn_dlc-$p"
  [ -f "$z" ] || curl -fsSL "$BASE/yolox-qnn_dlc-$p.zip" -o "$z.part" && mv -f "$z.part" "$z" 2>/dev/null
  mkdir -p "$d" && unzip -q -o "$z" -d "$d"
  src=$(dirname "$(find "$d" -name metadata.json | head -1)")
  out=yolox_s_$p; mkdir -p $out; cp "$src/metadata.json" $out/
  GEN "$(find "$src" -name '*.dlc' | head -1)" $out && echo "OK  $out zip_sha256=$(sha256sum "$z" | cut -c1-16)" \
    || echo "FAIL $out ($(grep -m1 -oE 'expected >= [0-9]+' $out/compile.log))"
done
