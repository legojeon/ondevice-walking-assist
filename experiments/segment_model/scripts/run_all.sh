#!/usr/bin/env bash
# 전체 실험: CamVid 정확도 → 영상 trial0(예측 저장) → 영상 trial1,2(지연만, 순서 섞음)
set -euo pipefail
cd "$(dirname "$0")/../seglab"
MODELS=(ddrnet23_slim_w8a8 pidnet_w8a8 ffnet_40s_w8a8 ffnet_54s_w8a8 ffnet_78s_w8a8
        ffnet_78s_lowres_w8a8 ffnet_122ns_lowres_w8a8 segformer_base_w8a8)
filter() { grep -vE '^\s*$|<W>|<E>|rpcmem' | tail -1; }
if [ "${SKIP_CAMVID:-0}" != 1 ]; then echo "== CamVid"
for m in "${MODELS[@]}"; do python3 eval_camvid.py "$m" 2>&1 | filter; done; fi
echo "== video trial0"
for m in "${MODELS[@]}"; do python3 bench_video.py "$m" --trial 0 2>&1 | filter; sleep 5; done
for t in 1 2; do
  echo "== video trial$t (timing only, shuffled)"
  for m in $(printf '%s\n' "${MODELS[@]}" | shuf --random-source=<(yes $t)); do
    python3 bench_video.py "$m" --trial "$t" --timing-only 2>&1 | filter; sleep 5
  done
done
echo DONE
