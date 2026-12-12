"""보행자 시점 인도 판별: MOT17-05 30.0–40.0초(10fps 캐시 프레임 300–400, 건물 옆 넓은 인도를 걷는 구간으로
육안 판정)의
화면 하단 중앙 ROI(하단 25%, 가로 중앙 40%)에서 모델별 인도/차도 판정 비율."""
import json

import numpy as np

from common import CANDIDATES, ROOT, to_walk

res = {}
VIDEO, T0, T1 = 'MOT17-05', 300, 400
print(f'{VIDEO} {T0 / 10:.1f}-{T1 / 10:.1f}s (frames {T0}-{T1}), bottom-center ROI, visually judged ground = sidewalk')
for m in CANDIDATES:
    w = to_walk(np.load(ROOT / 'results' / 'video' / f'{m}_maps.npz')[VIDEO][T0:T1 + 1])
    H, W = w.shape[1:]
    r = w[:, int(H * .75):, int(W * .3):int(W * .7)]
    fr = (r == 1).mean((1, 2))
    sw, rd = float((r == 1).mean()), float((r == 0).mean())
    # 사람 다리 등이 ROI를 가리므로 지면(road ∪ sidewalk) 픽셀 중 인도 비율도 같이 본다
    res[m] = dict(sidewalk=sw, road=rd, sidewalk_of_ground=(sw / (sw + rd) if sw + rd else None),
                  frames_sidewalk_major=float((fr > 0.5).mean()))
    print(f"{CANDIDATES[m][0]:22s} sidewalk {sw:.2f}  road {rd:.2f}  sidewalk/ground {res[m]['sidewalk_of_ground']:.2f}  "
          f"frames with sidewalk>50%: {res[m]['frames_sidewalk_major']:.2f}")
json.dump(res, open(ROOT / 'results' / 'sidewalk_segment.json', 'w'), indent=1)
