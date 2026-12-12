#!/usr/bin/env bash
# 깊이 모델 준비: 팀 artifact 링크 + AI Hub MiDaS w8a8 변환 + DA V1/V2 w8a16 변환 시도(v68 실패 예상)
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TEAM="$(cd "$ROOT/../../assets/team_models" && pwd)"   # 팀이 만든 context binary, DLC (제출본 assets/team_models)
B=https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models
GEN() { qnn-context-binary-generator --backend /usr/lib/libQnnHtp.so --model /usr/lib/libQnnModelDlc.so \
          --dlc_path "$1" --binary_file ctx --output_dir "$2" > "$2/compile.log" 2>&1; }
mkdir -p "$ROOT/models" "$ROOT/downloads"
cd "$ROOT/models"
mkdir -p team_dav2s_w8a16 team_midas_w8a8
ln -sf "$TEAM/depth_htp_local_w8a16.bin" team_dav2s_w8a16/ctx.bin
ln -sf "$TEAM/midas_aihub_w8a8.bin" team_midas_w8a8/ctx.bin
for item in midas:w8a8 depth_anything:w8a16 depth_anything_v2:w8a16; do
  id=${item%%:*}; p=${item##*:}; n=$id-qnn_dlc-$p
  z="$ROOT/downloads/$n.zip"; d="$ROOT/downloads/$n"
  [ -f "$z" ] || { curl -fsSL "$B/$id/releases/v0.67.0/$n.zip" -o "$z.part" && mv -f "$z.part" "$z"; }
  mkdir -p "$d" && unzip -q -o "$z" -d "$d"
  src=$(dirname "$(find "$d" -name metadata.json | head -1)")
  out=aihub_${id}_$p; mkdir -p $out; cp "$src/metadata.json" $out/
  GEN "$(find "$src" -name '*.dlc' | head -1)" $out && echo "OK  $out zip_sha256=$(sha256sum "$z" | cut -c1-16)" \
    || echo "FAIL $out ($(grep -m1 -oE 'expected >= [0-9]+' $out/compile.log))"
done
