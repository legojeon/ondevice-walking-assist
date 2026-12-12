#!/usr/bin/env bash
# 공유 버퍼 사용/미사용 × MOT17 시퀀스 × 3회. 각 시퀀스는 원래 fps 로 입력한다 (영상: data/mot17 → devcmp 에서 만든 720p).
# 결과: results/shared/MOT17-XX/comparison.md, 온도·클럭: results/shared/thermal_all_*.csv
# 이미 끝난 회차는 건너뛰므로 중단된 뒤 같은 명령으로 이어 돌릴 수 있다
#   scripts/bench_shared_mot17.sh [시퀀스 번호 ...]   (기본 02 04 05 09)
set -uo pipefail
cd "$(dirname "$0")/.."
OUT=results/shared
mkdir -p "$OUT"
SEQS=${*:-02 04 05 09}
python3 scripts/thermal_log.py "$OUT/thermal_all_$(date +%H%M%S).csv" > /dev/null &
LOGGER=$!
trap 'kill $LOGGER 2>/dev/null' EXIT
for n in $SEQS; do
    v=data/mot17/MOT17-$n.mp4
    [ -f "$v" ] || { echo "missing $v"; continue; }
    fps=$(ffprobe -v error -select_streams v -show_entries stream=r_frame_rate -of csv=p=0 "$v" 2>/dev/null | cut -d/ -f1)
    echo "=== MOT17-$n ($fps fps) $(date +%T)"
    python3 scripts/bench_shared.py --video "$v" --input-fps "$fps" --out "$OUT/MOT17-$n" --skip-done >> "$OUT/MOT17-$n.log" 2>&1
    tail -4 "$OUT/MOT17-$n.log"
done
echo "SHARED_ALL_DONE $(date +%T)"
