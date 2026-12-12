#!/usr/bin/env bash
# MOT17 영상 지연 측정: trial0(결과 저장) → trial1,2(지연만, 모델 순서 섞음). 모델마다 별도 프로세스, 사이 5초 휴식
set -euo pipefail
cd "$(dirname "$0")/../detlab"
MODELS=(yolov8n_w8a16 yolo11n_w8a8 yolox_s_w8a8 yolox_s_w8a16)
filter() { grep -vE '^\s*$|<W>|<E>|rpcmem' | tail -1; }
echo "== video trial0"
for m in "${MODELS[@]}"; do python3 bench_video.py "$m" --trial 0 2>&1 | filter; sleep 5; done
for t in 1 2; do
  echo "== video trial$t (timing only, shuffled)"
  for m in $(printf '%s\n' "${MODELS[@]}" | shuf --random-source=<(yes $t)); do
    python3 bench_video.py "$m" --trial "$t" --timing-only 2>&1 | filter; sleep 5
  done
done
echo DONE
