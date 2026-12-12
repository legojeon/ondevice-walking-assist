#!/usr/bin/env bash
# MOT17 학습 시퀀스 7개 × 배치(npu:gpu, gpu:gpu, cpu:cpu, npu:npu, gpu:npu) × 3회. 각 시퀀스는 원래 fps 로 입력한다.
# 결과: results/mot17/<seq>/comparison.md, 전체 온도·클럭 기록: results/mot17/thermal_all_*.csv
# 이미 끝난 회차(summary.json 있음)는 건너뛰므로 중단된 뒤 같은 명령으로 이어 돌릴 수 있다
#   scripts/bench_mot17_all.sh [시퀀스 번호 ...]   (기본 02 04 05 09 10 11 13)
set -uo pipefail
cd "$(dirname "$0")/.."
OUT=results/mot17
mkdir -p "$OUT"
SEQS=${*:-02 04 05 09 10 11 13}
# 배치 목록 (CONFIGS="npu:npu gpu:npu" 처럼 바꿀 수 있음). 표는 이 목록 전체로, 이미 끝난 회차는 건너뜀
CONFIGS=${CONFIGS:-npu:gpu gpu:gpu cpu:cpu npu:npu gpu:npu}
python3 scripts/thermal_log.py "$OUT/thermal_all_$(date +%H%M%S).csv" > /dev/null &
LOGGER=$!
trap 'kill $LOGGER 2>/dev/null' EXIT
for n in $SEQS; do
    v=data/mot17/MOT17-$n.mp4
    [ -f "$v" ] || { echo "missing $v (scripts/make_mot17_videos.sh)"; continue; }
    fps=$(ffprobe -v error -select_streams v -show_entries stream=r_frame_rate -of csv=p=0 "$v" 2>/dev/null | cut -d/ -f1)
    echo "=== MOT17-$n ($fps fps) $(date +%T)"
    python3 scripts/bench_devices.py --video "$v" --input-fps "$fps" --out "$OUT/MOT17-$n" --skip-done --configs $CONFIGS >> "$OUT/MOT17-$n.log" 2>&1
    tail -6 "$OUT/MOT17-$n.log"
done
echo "MOT17_ALL_DONE $(date +%T)"
