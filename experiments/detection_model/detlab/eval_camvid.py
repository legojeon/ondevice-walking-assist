"""CamVid(분할 실험과 동일 233장) 기반 검출 정확도.

CamVid에는 bbox 정답이 없으므로 의미 분할 라벨에서 두 종류의 지표를 만든다.
 1) 근사 bbox: Car(8)/Pedestrian(9)/Bicyclist(10) 마스크의 연결 성분 → GT box.
    작은 성분(면적<200px 또는 높이<16px)은 ignore 영역. 붙어 있는 객체는 한 박스로 합쳐지는 한계가 있다.
    → AP50 (COCO식 101점 보간), 앱 설정(score 0.25) recall/precision
 2) 박스 없는 픽셀 지표 (인스턴스 병합에 강함, 앱 설정 score 0.25):
    - pixel recall: 해당 클래스 GT 픽셀 중 같은 그룹 검출 박스 안에 들어간 비율
    - valid det rate: 검출 박스 중 박스 면적의 10% 이상이 해당 클래스 GT 픽셀인 비율

python3 eval_camvid.py MODEL_ID
"""
import argparse
import json

import cv2
import numpy as np

from common import CAMVID, ROOT, QnnDetector, iou_matrix

ap = argparse.ArgumentParser()
ap.add_argument('model')
args = ap.parse_args()

# CamVid 클래스 ↔ COCO 클래스
CLASSES = {'pedestrian': (9, {0}), 'car': (8, {2, 5, 7}), 'bicyclist': (10, {1, 3})}
# 사람 검출이 자전거 탄 사람(CamVid bicyclist)에 맞는 것은 오검출이 아님
VALID_PIX = {'pedestrian': (9, 10), 'car': (8,), 'bicyclist': (10,)}
MIN_AREA, MIN_H = 200, 16

items = json.load(open(CAMVID / 'manifest.json'))['items']
det = QnnDetector(args.model)
records = {k: dict(scores=[], tp=[], n_gt=0) for k in CLASSES}       # AP용 (score≥0.001)
app = {k: dict(tp=0, fp=0, n_gt=0, gt_hit=0, pix_total=0, pix_cov=0, det=0, det_valid=0) for k in CLASSES}
per_image = []


def gt_boxes(mask):
    n, lab, st, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8), connectivity=8)
    good, ign = [], np.zeros(mask.shape, bool)
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if a >= MIN_AREA and h >= MIN_H:
            good.append([x, y, x + w, y + h])
        else:
            ign |= lab == i
    return np.array(good, np.float32).reshape(-1, 4), ign


def match(boxes, scores, gts, ign, thr=0.5):
    """점수순 greedy 매칭. ignore 영역에 70% 이상 들어간 미매칭 검출은 제외(-1)."""
    order = np.argsort(-scores)
    used = np.zeros(len(gts), bool)
    res = np.zeros(len(boxes), np.int8)
    ious = iou_matrix(boxes, gts)
    for i in order:
        if len(gts):
            j = int(np.argmax(np.where(used, -1, ious[i])))
            if not used[j] and ious[i, j] >= thr:
                used[j] = True; res[i] = 1; continue
        x0, y0, x1, y1 = boxes[i].astype(int)
        roi = ign[y0:y1, x0:x1]
        res[i] = -1 if roi.size and roi.mean() > 0.7 else 0
    return res, used


for it in items:
    rgb = cv2.cvtColor(cv2.imread(str(CAMVID / it['image'])), cv2.COLOR_BGR2RGB)
    gt = cv2.imread(str(CAMVID / it['mask']), cv2.IMREAD_UNCHANGED)
    det.preprocess(rgb); det.execute()
    b_all, s_all, c_all = det.decode(conf=0.001, max_det=100)
    row = dict(id=it['id'])
    for name, (gid, coco) in CLASSES.items():
        sel = np.isin(c_all, list(coco))
        b, s = b_all[sel], s_all[sel]
        gts, ign = gt_boxes(gt == gid)
        res, _ = match(b, s, gts, ign)
        r = records[name]
        r['scores'] += s[res >= 0].tolist(); r['tp'] += res[res >= 0].tolist(); r['n_gt'] += len(gts)
        # 앱 설정
        hi = s >= 0.25
        res_a, used = match(b[hi], s[hi], gts, ign)
        a = app[name]
        a['tp'] += int((res_a == 1).sum()); a['fp'] += int((res_a == 0).sum())
        a['n_gt'] += len(gts); a['gt_hit'] += int(used.sum())
        cover = np.zeros(gt.shape, bool)
        valid_pix = np.isin(gt, VALID_PIX[name])
        for x0, y0, x1, y1 in b[hi].astype(int):
            cover[y0:y1, x0:x1] = True
            roi = valid_pix[y0:y1, x0:x1]
            a['det'] += 1; a['det_valid'] += int(roi.size > 0 and roi.mean() >= 0.1)
        cls_pix = gt == gid
        a['pix_total'] += int(cls_pix.sum()); a['pix_cov'] += int((cls_pix & cover).sum())
        row[name] = dict(gt=len(gts), det=int(hi.sum()), hit=int(used.sum()))
    per_image.append(row)


def ap50(r):
    if r['n_gt'] == 0:
        return None
    o = np.argsort(-np.array(r['scores']))
    tp = np.array(r['tp'])[o]
    ctp, cfp = np.cumsum(tp), np.cumsum(1 - tp)
    rec, prec = ctp / r['n_gt'], ctp / np.maximum(ctp + cfp, 1)
    prec = np.maximum.accumulate(prec[::-1])[::-1] if len(prec) else prec
    return float(np.mean([prec[rec >= t].max() if (rec >= t).any() else 0 for t in np.linspace(0, 1, 101)]))


out = {}
for name in CLASSES:
    a = app[name]
    out[name] = dict(ap50=ap50(records[name]), n_gt=a['n_gt'],
                     recall=a['gt_hit'] / a['n_gt'] if a['n_gt'] else None,
                     precision=a['tp'] / (a['tp'] + a['fp']) if a['tp'] + a['fp'] else None,
                     pixel_recall=a['pix_cov'] / a['pix_total'] if a['pix_total'] else None,
                     valid_det_rate=a['det_valid'] / a['det'] if a['det'] else None,
                     detections=a['det'])
res = dict(model=args.model, name=det.name, images=len(items), geometry=det.geom, classes=out,
           mean_ap50=float(np.mean([v['ap50'] for v in out.values()])), per_image=per_image)
(ROOT / 'results' / 'camvid').mkdir(parents=True, exist_ok=True)
json.dump(res, open(ROOT / 'results' / 'camvid' / f'{args.model}.json', 'w'), indent=1, default=float)
det.close()
print(f"{args.model:16s} mAP50 {res['mean_ap50']:.3f} | " + ' | '.join(
    f"{k} AP50 {v['ap50']:.3f} R {v['recall']:.2f} P {v['precision']:.2f} pixR {v['pixel_recall']:.2f} valid {v['valid_det_rate']:.2f}"
    for k, v in out.items()))
