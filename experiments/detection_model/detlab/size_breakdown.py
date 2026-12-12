"""기준선(YOLOv8n W8A16)의 사람·차량 검출 중 다른 모델이 IoU>=0.5로 함께 찾은 비율, 박스 높이별."""
import json

import numpy as np

from common import CANDIDATES, FRAMES, ROOT, VIDEOS, iou_matrix

BASE = 'yolov8n_w8a16'
OTHERS = [m for m in CANDIDATES if m != BASE and (ROOT / 'results' / 'video' / f'{m}_dets.npz').exists()]
d = {m: dict(np.load(ROOT / 'results' / 'video' / f'{m}_dets.npz')) for m in [BASE] + OTHERS}
bins = [(0, 20), (20, 40), (40, 80), (80, 9999)]
out = {}
lines = ['기준선(YOLOv8n W8A16) 사람·차량 검출 중 다른 모델이 IoU>=0.5로 함께 찾은 비율, 박스 높이(px, 640x360)별']
for v, n in [(v, len(np.load(FRAMES / f'{v}.npy', mmap_mode='r'))) for v in VIDEOS]:
    for g, ids in [('person', [0]), ('vehicle', [2, 5, 7])]:
        for m in OTHERS:
            hit = {b: [0, 0] for b in bins}
            for i in range(n):
                a, b = d[BASE][f'{v}/{i}'], d[m][f'{v}/{i}']
                A = a[np.isin(a[:, 5], ids), :4]
                B = b[np.isin(b[:, 5], ids), :4]
                if not len(A):
                    continue
                ok = (iou_matrix(A, B).max(1) >= 0.5) if len(B) else np.zeros(len(A), bool)
                h = A[:, 3] - A[:, 1]
                for bb in bins:
                    s = (h >= bb[0]) & (h < bb[1])
                    hit[bb][0] += int(ok[s].sum()); hit[bb][1] += int(s.sum())
            out[f'{v}/{g}/{m}'] = {f'{bb[0]}-{bb[1]}': dict(rate=(h_ / t if t else None), n=t) for bb, (h_, t) in hit.items()}
            lines.append(f'{v} {g:7s} {m:14s} ' + '  '.join(
                f"h{bb[0]}-{bb[1] if bb[1] < 9999 else '+'}: {h_ / t:.2f} (n={t})" if t else f'h{bb[0]}-: -'
                for bb, (h_, t) in hit.items()))
print('\n'.join(lines))
open(ROOT / 'results' / 'size_breakdown.txt', 'w').write('\n'.join(lines) + '\n')
json.dump(out, open(ROOT / 'results' / 'size_breakdown.json', 'w'), indent=1)
