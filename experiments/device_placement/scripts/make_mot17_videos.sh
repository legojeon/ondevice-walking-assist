#!/usr/bin/env bash
# MOT17 학습 시퀀스(img1/*.jpg) → data/mot17/MOT17-XX.mp4 (원래 fps 유지, 1280×720, BT.709 태그)
#
# 1280×720 으로 맞추는 이유: 이 보드의 v4l2h264dec 는 640×480 에서는 재생이 멈추고, 1920×1080 에서는
# EOS 뒤 처음으로 되감을 때(seek) 멈춘다. 1280×720 은 되감기까지 정상이고 실제 카메라 입력 해상도와도 같다.
# 4:3(MOT17-05)은 비율을 지키려고 좌우에 검은 여백을 넣는다.
#
#   scripts/make_mot17_videos.sh [MOT17/train 폴더] [출력 폴더]
# 기본: 제출본 datasets/mot17/MOT17/train → datasets/mot17_720p (각 실험의 data/mot17 는 이 폴더로의 링크)
set -euo pipefail
SUB=$(cd "$(dirname "$0")/../../.." && pwd)
SRC=${1:-$SUB/datasets/mot17/MOT17/train}
OUT=${2:-$SUB/datasets/mot17_720p}
mkdir -p "$OUT"
for seq in "$SRC"/MOT17-*-FRCNN; do
    name=$(basename "$seq" -FRCNN)
    fps=$(sed -n 's/^frameRate=//p' "$seq/seqinfo.ini")
    ffmpeg -v error -y -framerate "$fps" -i "$seq/img1/%06d.jpg" \
        -vf "scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2,scale=in_range=pc:out_range=tv,format=yuv420p" \
        -c:v libx264 -crf 23 -bf 0 -g "$fps" -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
        "$OUT/$name.part.mp4" 2> >(grep -v libOpenCL >&2)
    mv "$OUT/$name.part.mp4" "$OUT/$name.mp4"
    echo "$OUT/$name.mp4  ${fps} fps  $(ls "$seq/img1" | wc -l) frames"
done
