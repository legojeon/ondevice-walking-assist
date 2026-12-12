"""MOT17 720p 영상(common.VIDEOS) → 10fps, 640x360 RGB 프레임 캐시 (앱의 640x480 공유 프레임에서 검은 띠를 뺀 영역과 동일).

영상은 제출본 맨 위의 `scripts/setup_datasets.sh mot17`이 datasets/mot17_720p/에 만든다.
MOT17-05(4:3)는 720p 영상에 좌우 검은 여백이 있고, 파이프라인 입력과 같게 그대로 쓴다."""
import json
import sys
import time
from pathlib import Path

import cv2
import numpy as np

from common import MOT17_720P, ROOT, VIDEOS

FPS, W, H = 10, 640, 360
out_dir = ROOT / 'work' / 'frames'
out_dir.mkdir(parents=True, exist_ok=True)

for name in VIDEOS:
    v = MOT17_720P / f'{name}.mp4'
    if not v.exists():
        sys.exit(f'missing {v} (scripts/setup_datasets.sh mot17)')
    dst = out_dir / f'{name}.npy'
    if dst.exists():
        print('cached', dst)
        continue
    pipe = (f'filesrc location={v} ! qtdemux ! h264parse ! v4l2h264dec capture-io-mode=dmabuf ! '
            f'video/x-raw,format=NV12 ! videorate ! video/x-raw,framerate={FPS}/1 ! '
            f'videoconvert ! videoscale ! video/x-raw,format=BGR,width={W},height={H} ! '
            'appsink sync=false')
    cap = cv2.VideoCapture(pipe, cv2.CAP_GSTREAMER)
    if not cap.isOpened():
        sys.exit(f'cannot open {v}')
    frames, t = [], time.time()
    while True:
        ok, f = cap.read()
        if not ok:
            break
        frames.append(cv2.cvtColor(f, cv2.COLOR_BGR2RGB))
    arr = np.stack(frames)
    np.save(dst, arr)
    json.dump(dict(video=str(v), fps=FPS, width=W, height=H, frames=len(arr)),
              open(out_dir / f'{name}.json', 'w'))
    print(f'{v.name}: {len(arr)} frames, {time.time() - t:.1f}s')
