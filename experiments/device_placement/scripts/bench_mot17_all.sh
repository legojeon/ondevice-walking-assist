#!/usr/bin/env bash
# MOT17 네 시퀀스를 3회씩 측정한다. 중단한 실험은 같은 RUN_DIR로 이어서 실행한다.
set -euo pipefail
cd "$(dirname "$0")/.."
SEQS=${*:-02 04 05 09}
for n in $SEQS; do
    video=data/mot17/MOT17-$n.mp4
    [ -s "$video" ] || { echo "입력 영상 누락: $video" >&2; exit 1; }
done
CONFIGS=${CONFIGS:-npu:gpu gpu:gpu cpu:cpu}
if [[ " $CONFIGS " == *":npu "* ]]; then
    bundle=models/slm_npu/qwen3-0.6b
    (cd "$bundle" && sha256sum -c SHA256SUMS)
fi
mkdir -p results
OUT=${RUN_DIR:-$(mktemp -d results/rerun.XXXXXX)}
mkdir -p "$OUT"
echo "RUN_DIR=$OUT"
python3 scripts/thermal_log.py "$OUT/thermal_all_$(date +%H%M%S).csv" > /dev/null &
LOGGER=$!
trap 'kill "$LOGGER" 2>/dev/null || true' EXIT
for n in $SEQS; do
    v=data/mot17/MOT17-$n.mp4
    fps=$(ffprobe -v error -select_streams v -show_entries stream=r_frame_rate -of csv=p=0 "$v" 2>/dev/null | cut -d/ -f1)
    echo "=== MOT17-$n ($fps fps) $(date +%T)"
    python3 scripts/bench_devices.py --video "$v" --input-fps "$fps" --out "$OUT/MOT17-$n" --skip-done --configs $CONFIGS >> "$OUT/MOT17-$n.log" 2>&1 || {
        tail -12 "$OUT/MOT17-$n.log" >&2
        exit 1
    }
    tail -6 "$OUT/MOT17-$n.log"
done
echo "MOT17_ALL_DONE $(date +%T)"
