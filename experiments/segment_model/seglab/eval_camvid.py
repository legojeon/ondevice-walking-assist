"""CamVid(SegNet test 233장, 480x360) 정확도 평가. Cityscapes/ADE 예측 → CamVid 11 클래스 매핑.

python3 eval_camvid.py MODEL_ID
"""
import argparse
import json
from pathlib import Path

import numpy as np
import cv2

from common import CAMVID, OTHER, ROOT, SUB, QnnModel

ap = argparse.ArgumentParser()
ap.add_argument('model')
args = ap.parse_args()

base = SUB / 'datasets' / 'camvid'
items = json.load(open(base / 'manifest.json'))['items']
m = QnnModel(args.model)
N = 12  # 0..10 CamVid, 11 other(예측) / void(정답, 무시)
conf = {'full': np.zeros((N, N), np.int64), 'fast': np.zeros((N, N), np.int64)}
per_image = []

for it in items:
    rgb = cv2.cvtColor(cv2.imread(str(base / it['image'])), cv2.COLOR_BGR2RGB)
    gt = cv2.imread(str(base / it['mask']), cv2.IMREAD_UNCHANGED)
    h, w = gt.shape
    m.preprocess(rgb); m.execute()
    preds = dict(full=m.post_full(h, w),
                 fast=cv2.resize(m.post_fast(), (w, h), interpolation=cv2.INTER_NEAREST))
    valid = gt != 11
    for k, p in preds.items():
        c = np.bincount(N * gt[valid].astype(np.int64) + p[valid], minlength=N * N).reshape(N, N)
        conf[k] += c
        if k == 'full':
            road = (c[3, 3], c[:, 3].sum() + c[3].sum() - c[3, 3])
            walk = c[3:5, 3:5].sum()
            walk_u = c[3:5].sum() + c[:, 3:5].sum() - walk
            per_image.append(dict(id=it['id'], road_iou=road[0] / road[1] if road[1] else None,
                                  walkable_iou=walk / walk_u if walk_u else None))


def metrics(c):
    iou = {}
    for i, name in enumerate(CAMVID):
        tp = c[i, i]; u = c[i].sum() + c[:, i].sum() - tp
        iou[name] = float(tp / u) if u else None
    # walkable = road ∪ pavement (둘 사이 혼동은 정답으로 간주)
    tp = c[3:5, 3:5].sum(); u = c[3:5].sum() + c[:, 3:5].sum() - tp
    gt_road = c[3].sum()
    return dict(
        miou11=float(np.mean([v for v in iou.values() if v is not None])),
        pixel_acc=float(np.trace(c[:11, :11]) / c[:11].sum()),
        iou=iou, walkable_iou=float(tp / u),
        road_recall=float(c[3, 3] / gt_road), road_precision=float(c[3, 3] / c[:, 3].sum()),
        pavement_recall=float(c[4, 4] / c[4].sum()), pavement_precision=float(c[4, 4] / c[:, 4].sum()),
        pavement_as_road=float(c[4, 3] / c[4].sum()),
        other_pred_fraction=float(c[:11, OTHER].sum() / c[:11].sum()),
        confusion=c.tolist())


res = dict(model=args.model, name=m.name, dataset=m.dataset, images=len(items),
           geometry=m.geom, full=metrics(conf['full']), fast=metrics(conf['fast']), per_image=per_image)
out = ROOT / 'results' / 'camvid'
out.mkdir(parents=True, exist_ok=True)
json.dump(res, open(out / f'{args.model}.json', 'w'), default=float)
m.close()
f = res['full']
print(f"{args.model:26s} mIoU11 {f['miou11']:.3f}  road {f['iou']['road']:.3f}  pavement {f['iou']['pavement']:.3f}  "
      f"walkable {f['walkable_iou']:.3f}  person {f['iou']['pedestrian']:.3f}  (fast mIoU {res['fast']['miou11']:.3f})")
