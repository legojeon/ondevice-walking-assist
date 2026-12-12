#!/usr/bin/env bash
# 실험 복사본(device_placement, shared_buffer)이 pipeline/ 의 모델·외부 라이브러리와 datasets/ 의 MOT17 영상을 쓰도록 링크를 만든다.
# pipeline/ 세팅(ENVIRONMENT.md 3장)과 scripts/setup_datasets.sh mot17 뒤에 한 번 실행한다.
set -euo pipefail
SUB="$(cd "$(dirname "$0")/.." && pwd)"
E="$SUB/experiments"
link() { mkdir -p "$(dirname "$2")"; ln -sfn "$1" "$2"; echo "$2 -> $1"; }
# device_placement: models/ 안에 slm_npu, tflite 가 따로 있으므로 하위 폴더 단위로 연결
link ../../../pipeline/models/context "$E/device_placement/models/context"
link ../../../pipeline/models/slm     "$E/device_placement/models/slm"
link ../../pipeline/third_party       "$E/device_placement/third_party"
link ../../../datasets/mot17_720p     "$E/device_placement/data/mot17"
# shared_buffer: models/ 전체를 pipeline 과 같이 씀
link ../../pipeline/models            "$E/shared_buffer/models"
link ../../pipeline/third_party       "$E/shared_buffer/third_party"
link ../../../datasets/mot17_720p     "$E/shared_buffer/data/mot17"
