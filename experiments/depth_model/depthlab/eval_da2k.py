"""DA-2K 상대 깊이 정확도: 사람이 라벨링한 점 쌍 2068개 중 "더 가까운 점"을 맞힌 비율.

예측 맵을 원본 해상도로 bilinear 업샘플 후 두 점의 값 비교 (클수록 가까움). 동률은 오답.
python3 eval_da2k.py MODEL_ID
"""
import argparse
import json
from collections import defaultdict

import cv2
import numpy as np

from common import DA2K, ROOT, QnnDepth

ap = argparse.ArgumentParser()
ap.add_argument('model')
args = ap.parse_args()

items = json.load(open(DA2K / 'manifest.json'))['items']
m = QnnDepth(args.model)
dom = defaultdict(lambda: [0, 0])
rows = []
for it in items:
    bgr = cv2.imread(str(DA2K / it['image']))
    h, w = bgr.shape[:2]
    m.preprocess(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)); m.execute()
    d = cv2.resize(m.depth(), (w, h), interpolation=cv2.INTER_LINEAR)
    ok = 0
    for p in it['pairs']:
        (y1, x1), (y2, x2) = p['point1'], p['point2']
        v1, v2 = d[min(y1, h - 1), min(x1, w - 1)], d[min(y2, h - 1), min(x2, w - 1)]
        pred = 'point1' if v1 > v2 else ('point2' if v2 > v1 else None)
        ok += int(pred == p['closer_point'])
    dom[it['domain']][0] += ok; dom[it['domain']][1] += len(it['pairs'])
    dom['all'][0] += ok; dom['all'][1] += len(it['pairs'])
    rows.append(dict(id=it['id'], domain=it['domain'], correct=ok, pairs=len(it['pairs'])))

res = dict(model=args.model, name=m.name, images=len(items),
           accuracy={k: v[0] / v[1] for k, v in dom.items()}, counts={k: v for k, v in dom.items()}, per_image=rows)
(ROOT / 'results' / 'da2k').mkdir(parents=True, exist_ok=True)
json.dump(res, open(ROOT / 'results' / 'da2k' / f'{args.model}.json', 'w'), indent=1)
m.close()
a = res['accuracy']
print(f"{args.model:22s} all {a['all']:.3f} | " + ' '.join(f"{k} {a[k]:.3f}" for k in sorted(a) if k != 'all'))
