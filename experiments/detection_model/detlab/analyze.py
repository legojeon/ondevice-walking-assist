"""집계: 지연(3 trial), CamVid, 영상 검출 행동, 분할 참조 대비 커버리지, 시각화."""
import json

import cv2
import numpy as np

from common import CANDIDATES, COCO, FRAMES, GROUP, PICKS, ROOT, SEG_MAPS, VIDEOS, iou_matrix

RES = ROOT / 'results'
MODELS = list(CANDIDATES)
SEG_REF = 'ffnet_78s_lowres_w8a8'          # 분할 실험 추천 모델 (CamVid 라벨, 320x180)
SEG_CLASSES = {'person': (9, 10), 'vehicle': (8,)}   # pedestrian(+bicyclist) / car
DET_GROUP = {'person': {0}, 'vehicle': {2, 5, 7}}


def trials(m):
    out = []
    for t in sorted((RES / 'video').glob('trial*')):
        f = t / f'{m}.json'
        if f.exists():
            out.append(json.load(open(f))['summary'])
    return out


summary = {}
for m in MODELS:
    tr = trials(m)
    s0 = tr[0]
    med = lambda f: float(np.median([f(s) for s in tr]))
    row = dict(name=CANDIDATES[m][0], trials=len(tr), ctx_mib=s0['ctx_mib'], load_ms=s0['load_ms'],
               pss_model_mib=s0['pss_loaded_mib'] - s0['pss_before_mib'],
               input_dtype=s0['io']['inputs'][0]['dtype'])
    for k in ('pre', 'infer', 'post'):
        row[f'{k}_p50'] = med(lambda s: s['timing'][k]['p50'])
        row[f'{k}_p95'] = med(lambda s: s['timing'][k]['p95'])
        row[f'{k}_p50_range'] = [min(s['timing'][k]['p50'] for s in tr), max(s['timing'][k]['p50'] for s in tr)]
    row['e2e_p50'] = med(lambda s: s['e2e']['p50'])
    row['e2e_p95'] = med(lambda s: s['e2e']['p95'])
    row['camvid'] = json.load(open(RES / 'camvid' / f'{m}.json'))
    row['camvid'].pop('per_image', None)
    summary[m] = row

# ---- 영상: 검출 행동 ----
dets = {m: dict(np.load(RES / 'video' / f'{m}_dets.npz')) for m in MODELS}
seg = dict(np.load(SEG_MAPS / f'{SEG_REF}_maps.npz'))
videos = {v: len(np.load(FRAMES / f'{v}.npy', mmap_mode='r')) for v in VIDEOS}

for m in MODELS:
    for v, n in videos.items():
        D = [dets[m][f'{v}/{i}'] for i in range(n)]
        counts = {g: float(np.mean([np.isin(d[:, 5], list(DET_GROUP[g])).sum() for d in D])) for g in DET_GROUP}
        counts['all'] = float(np.mean([len(d) for d in D]))
        # 시간 지속성: t의 검출이 t+1에 같은 클래스·IoU≥0.3로 남아 있는 비율
        keep = tot = 0
        for a, b in zip(D[:-1], D[1:]):
            for cls in np.unique(a[:, 5]):
                A, B = a[a[:, 5] == cls, :4], b[b[:, 5] == cls, :4]
                tot += len(A)
                if len(B):
                    keep += int((iou_matrix(A, B).max(1) >= 0.3).sum())
        # 분할 참조 대비: 참조 사람/차량 픽셀 커버리지, 검출 박스의 참조 일치율
        cov = {}
        for g, ids in SEG_CLASSES.items():
            pix_tot = pix_cov = n_det = n_valid = 0
            for i, d in enumerate(D):
                ref = np.isin(seg[v][i], ids)                      # 180x320
                sel = d[np.isin(d[:, 5], list(DET_GROUP[g])), :4] / 2   # 640x360 → 320x180
                cover = np.zeros(ref.shape, bool)
                for x0, y0, x1, y1 in sel.astype(int):
                    cover[y0:y1, x0:x1] = True
                    roi = ref[y0:y1, x0:x1]
                    n_det += 1; n_valid += int(roi.size > 0 and roi.mean() >= 0.1)
                pix_tot += int(ref.sum()); pix_cov += int((ref & cover).sum())
            cov[g] = dict(seg_pixel_recall=pix_cov / pix_tot if pix_tot else None,
                          det_on_seg_rate=n_valid / n_det if n_det else None, detections=n_det)
        summary[m][v] = dict(per_frame=counts, persistence=keep / tot if tot else None, seg_ref=cov)

# 모델 간: 기준선의 사람·차량 검출을 다른 모델이 찾은 비율
base = MODELS[0]
for m in MODELS[1:]:
    for v, n in videos.items():
        hit = tot = 0
        for i in range(n):
            a, b = dets[base][f'{v}/{i}'], dets[m][f'{v}/{i}']
            for g, ids in DET_GROUP.items():
                A = a[np.isin(a[:, 5], list(ids)), :4]; B = b[np.isin(b[:, 5], list(ids)), :4]
                tot += len(A)
                if len(A) and len(B):
                    hit += int((iou_matrix(A, B).max(1) >= 0.5).sum())
        summary[m][v]['baseline_recall'] = hit / tot if tot else None

for m in MODELS:   # 영상 4개 평균 (프레임 수 가중 없음)
    xs = [summary[m][v] for v in videos]
    summary[m]['mean'] = dict(persistence=float(np.mean([x['persistence'] for x in xs])),
                              baseline_recall=(float(np.mean([x['baseline_recall'] for x in xs])) if m != base else None))

json.dump(summary, open(RES / 'summary.json', 'w'), indent=1, default=float)

# ---- 시각화: 분할 실험과 같은 6프레임 ----
vis = RES / 'vis'
vis.mkdir(exist_ok=True)
frames = {v: np.load(FRAMES / f'{v}.npy', mmap_mode='r') for v in videos}
COL = {'person': (220, 20, 60), 'vehicle': (0, 90, 255), 'two_wheeler': (255, 160, 0)}


def draw(rgb, d, title):
    img = np.ascontiguousarray(rgb).copy()
    for x0, y0, x1, y1, s, c in d:
        col = COL.get(GROUP.get(int(c), ''), (0, 200, 0))
        cv2.rectangle(img, (int(x0), int(y0)), (int(x1), int(y1)), col, 2)
        cv2.putText(img, f'{COCO[int(c)]} {s:.2f}', (int(x0), max(10, int(y0) - 3)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.4, col, 1, cv2.LINE_AA)
    cv2.rectangle(img, (0, 0), (640, 22), (0, 0, 0), -1)
    cv2.putText(img, title, (5, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1, cv2.LINE_AA)
    return img


cols = [np.vstack([draw(frames[v][t], dets[m][f'{v}/{t}'], f'{m}  {v} {t / 10:.0f}s')
                   for m in MODELS]) for v, t in PICKS]
grid = np.vstack([np.hstack(cols[:3]), np.hstack(cols[3:])])
cv2.imwrite(str(vis / 'grid_dets.jpg'), cv2.cvtColor(cv2.resize(grid, None, fx=0.75, fy=0.75), cv2.COLOR_RGB2BGR),
            [cv2.IMWRITE_JPEG_QUALITY, 88])
for v, n in videos.items():
    vw = cv2.VideoWriter(str(vis / f'{v}_side_by_side.mp4'), cv2.VideoWriter_fourcc(*'mp4v'), 10, (640 * len(MODELS), 360))
    for i in range(n):
        vw.write(cv2.cvtColor(np.hstack([draw(frames[v][i], dets[m][f'{v}/{i}'], m) for m in MODELS]),
                              cv2.COLOR_RGB2BGR))
    vw.release()

for m, r in summary.items():
    c = r['camvid']
    print(f"{r['name']}: infer {r['infer_p50']:.2f}/{r['infer_p95']:.2f} pre {r['pre_p50']:.2f} post {r['post_p50']:.2f} "
          f"e2e {r['e2e_p50']:.2f}/{r['e2e_p95']:.2f} | CamVid mAP50 {c['mean_ap50']:.3f}")
    for v in videos:
        x = r[v]
        print(f"   {v}: per-frame {x['per_frame']} persist {x['persistence']:.3f} seg_ref {x['seg_ref']} base_recall {x.get('baseline_recall')}")
