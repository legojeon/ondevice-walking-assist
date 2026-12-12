"""결과 집계: 지연(3 trial), CamVid 정확도, 영상 안정성·합의도, 시각화."""
import json
from pathlib import Path

import cv2
import numpy as np

from common import CANDIDATES, NIGHT, PICKS, ROOT, VIDEOS, WALK, to_walk

RES = ROOT / 'results'
MODELS = list(CANDIDATES)
# AI Hub 모델 카드의 QCS6490 QNN_DLC w8a8 추론 시간 (QAIRT 2.51 기준, ms)
AIHUB_MS = {'ddrnet23_slim_w8a8': 114.513, 'pidnet_w8a8': 120.838, 'ffnet_40s_w8a8': 49.627,
            'ffnet_54s_w8a8': 49.553, 'ffnet_78s_w8a8': 53.342, 'ffnet_78s_lowres_w8a8': 26.023,
            'ffnet_122ns_lowres_w8a8': 22.347, 'segformer_base_w8a8': 24.398}


def load_trials(model):
    out = []
    for t in sorted((RES / 'video').glob('trial*')):
        f = t / f'{model}.json'
        if f.exists():
            out.append(json.load(open(f))['summary'])
    return out


def med(trials, *path):
    vals = []
    for s in trials:
        v = s
        for p in path:
            v = v[p]
        vals.append(v)
    return float(np.median(vals)), float(np.min(vals)), float(np.max(vals))


summary = {}
for m in MODELS:
    tr = load_trials(m)
    cam = json.load(open(RES / 'camvid' / f'{m}.json'))
    s0 = tr[0]
    row = dict(name=CANDIDATES[m][0], dataset=CANDIDATES[m][1], trials=len(tr),
               input=f"{s0['input'][1]}x{s0['input'][0]}", ctx_mib=s0['ctx_mib'], load_ms=s0['load_ms'],
               pss_model_mib=s0['pss_loaded_mib'] - s0['pss_before_mib'],
               aihub_ms=AIHUB_MS[m])
    for k in ('pre', 'infer', 'post_fast', 'post_full'):
        row[f'{k}_p50'], row[f'{k}_p50_min'], row[f'{k}_p50_max'] = med(tr, 'timing', k, 'p50')
        row[f'{k}_p95'] = med(tr, 'timing', k, 'p95')[0]
    for k in ('e2e_fast', 'e2e_full'):
        row[f'{k}_p50'] = med(tr, k, 'p50')[0]
        row[f'{k}_p95'] = med(tr, k, 'p95')[0]
    for v in VIDEOS:
        row[f'infer_{v}_p50'] = med(tr, 'per_video', v, 'p50')[0]
    f = cam['full']
    row.update(camvid_miou=f['miou11'], camvid_pixacc=f['pixel_acc'], camvid_road=f['iou']['road'],
               camvid_pavement=f['iou']['pavement'], camvid_walkable=f['walkable_iou'],
               camvid_person=f['iou']['pedestrian'], camvid_car=f['iou']['car'],
               camvid_pave_as_road=f['pavement_as_road'], camvid_miou_fast=cam['fast']['miou11'],
               camvid_walkable_fast=cam['fast']['walkable_iou'], camvid_iou=f['iou'])
    summary[m] = row

# ---- 영상 지표 (정답 없음: 시간 안정성, leave-one-out 합의도, 영역 비율) ----
maps = {m: dict(np.load(RES / 'video' / f'{m}_maps.npz')) for m in MODELS}
videos = list(maps[MODELS[0]])
walk = {m: {v: to_walk(maps[m][v]) for v in videos} for m in MODELS}
H, W = walk[MODELS[0]][videos[0]].shape[1:]
roi = (slice(int(H * 0.75), H), slice(int(W * 0.3), int(W * 0.7)))  # 진행 방향 바로 앞 지면


def iou(a, b):
    u = np.logical_or(a, b).sum()
    return np.logical_and(a, b).sum() / u if u else np.nan


CHUNK = 50   # 메모리 때문에 다수결은 50프레임씩 계산 (결과는 한 번에 계산한 것과 같음)
for v in videos:
    stack = np.stack([walk[m][v] for m in MODELS])            # M, T, H, W
    T = stack.shape[1]
    eq = np.zeros(len(MODELS)); cw_iou = [[] for _ in MODELS]
    for t0 in range(0, T, CHUNK):
        S = stack[:, t0:t0 + CHUNK]
        onehot = np.stack([(S == k) for k in range(len(WALK))])   # K, M, t, H, W
        votes = onehot.sum(1, dtype=np.int16)                      # K, t, H, W
        for i in range(len(MODELS)):
            cons = (votes - onehot[:, i]).argmax(0)                # 자기 자신 제외 다수결
            eq[i] += (S[i] == cons).sum()
            cw_iou[i] += [iou(S[i][t] <= 1, cons[t] <= 1) for t in range(S.shape[1])]
    for i, m in enumerate(MODELS):
        w = stack[i]
        walkable = w <= 1
        stab_walk = [iou(walkable[t], walkable[t + 1]) for t in range(len(w) - 1)]
        stab_pix = float((w[1:] == w[:-1]).mean())
        summary[m][f'{v}_consensus_acc'] = float(eq[i] / w.size)
        summary[m][f'{v}_consensus_walk_iou'] = float(np.nanmean(cw_iou[i]))
        summary[m][f'{v}_stab_walk_iou'] = float(np.nanmean(stab_walk))
        summary[m][f'{v}_stab_pix'] = stab_pix
        summary[m][f'{v}_frac'] = {k: float((w == j).mean()) for j, k in enumerate(WALK)}
        summary[m][f'{v}_roi_walkable'] = float((walkable[:, roi[0], roi[1]].mean((1, 2)) > 0.5).mean())

for m in MODELS:   # 영상 4개 평균
    for k in ('consensus_acc', 'consensus_walk_iou', 'stab_walk_iou', 'stab_pix', 'roi_walkable'):
        summary[m][f'mean_{k}'] = float(np.mean([summary[m][f'{v}_{k}'] for v in videos]))

json.dump(summary, open(RES / 'summary.json', 'w'), indent=1, default=float)

# ---- 시각화: 대표 프레임 grid ----
COL = np.array([[128, 64, 128], [244, 35, 232], [220, 20, 60], [0, 0, 142], [0, 0, 0]], np.uint8)  # RGB
frames = {v: np.load(ROOT / 'work' / 'frames' / f'{v}.npy', mmap_mode='r') for v in videos}


def overlay(rgb, wmap):
    small = cv2.resize(np.ascontiguousarray(rgb), (W, H), interpolation=cv2.INTER_AREA)
    col = COL[wmap]
    mask = (wmap < 4)[..., None]
    return np.where(mask, (0.45 * small + 0.55 * col).astype(np.uint8), small)


def label(img, text):
    img = img.copy()
    cv2.rectangle(img, (0, 0), (W, 20), (0, 0, 0), -1)
    cv2.putText(img, text, (4, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (255, 255, 255), 1, cv2.LINE_AA)
    return img


vis = RES / 'vis'
vis.mkdir(exist_ok=True)
cols = []
for v, t in PICKS:
    col = [label(cv2.resize(np.ascontiguousarray(frames[v][t]), (W, H)), f'{v} t={t / 10:.1f}s input')]
    col += [label(overlay(frames[v][t], walk[m][v][t]), summary[m]['name']) for m in MODELS]
    cols.append(np.vstack(col))
grid = np.hstack(cols)
legend = np.full((26, grid.shape[1], 3), 255, np.uint8)
for j, k in enumerate(WALK[:4]):
    cv2.rectangle(legend, (10 + j * 130, 6), (30 + j * 130, 20), COL[j].tolist(), -1)
    cv2.putText(legend, k, (36 + j * 130, 19), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1, cv2.LINE_AA)
cv2.imwrite(str(vis / 'grid_walk.jpg'), cv2.cvtColor(np.vstack([legend, grid]), cv2.COLOR_RGB2BGR),
            [cv2.IMWRITE_JPEG_QUALITY, 88])

# ---- 비교 영상: 입력 + 8개 모델 3x3 타일 ----
for v in videos:
    vw = cv2.VideoWriter(str(vis / f'{v}_mosaic.mp4'), cv2.VideoWriter_fourcc(*'mp4v'), 10, (W * 3, H * 3))
    for t in range(len(frames[v])):
        tiles = [label(cv2.resize(np.ascontiguousarray(frames[v][t]), (W, H)), f'{v} input')]
        tiles += [label(overlay(frames[v][t], walk[m][v][t]), summary[m]['name']) for m in MODELS]
        mosaic = np.vstack([np.hstack(tiles[r * 3:r * 3 + 3]) for r in range(3)])
        vw.write(cv2.cvtColor(mosaic, cv2.COLOR_RGB2BGR))
    vw.release()

# ---- 지연 vs 정확도 산점도 ----
cw, ch, pad = 900, 560, 70
img = np.full((ch, cw, 3), 255, np.uint8)
xs = [summary[m]['infer_p50'] for m in MODELS]
x0, x1 = 0, max(xs) * 1.1
y0, y1 = 0.3, 0.8
X = lambda x: int(pad + (x - x0) / (x1 - x0) * (cw - 2 * pad))
Y = lambda y: int(ch - pad - (y - y0) / (y1 - y0) * (ch - 2 * pad))
cv2.rectangle(img, (pad, pad), (cw - pad, ch - pad), (180, 180, 180), 1)
for gx in range(0, int(x1) + 1, 25):
    cv2.putText(img, str(gx), (X(gx) - 10, ch - pad + 20), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (60, 60, 60), 1)
for gy in np.arange(y0, y1 + 1e-6, 0.1):
    cv2.putText(img, f'{gy:.1f}', (pad - 35, Y(gy) + 5), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (60, 60, 60), 1)
    cv2.line(img, (pad, Y(gy)), (cw - pad, Y(gy)), (235, 235, 235), 1)
cv2.putText(img, 'NPU infer p50 (ms)', (cw // 2 - 80, ch - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 0), 1)
cv2.putText(img, 'CamVid mIoU (11 cls)', (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 0), 1)
for m in MODELS:
    s = summary[m]
    p = (X(s['infer_p50']), Y(s['camvid_miou']))
    c = (40, 90, 200) if s['dataset'] == 'cityscapes' else (200, 110, 30)
    cv2.circle(img, p, 7, c, -1)
    cv2.putText(img, s['name'], (p[0] + 9, p[1] - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0), 1, cv2.LINE_AA)
cv2.imwrite(str(vis / 'latency_vs_miou.png'), img)

# ---- 콘솔 표 ----
print(f"{'model':22s} {'in':>9} {'infer':>7} {'p95':>6} {'pre':>5} {'pf':>5} {'pfull':>6} {'aihub':>6} "
      f"{'mIoU':>5} {'road':>5} {'pave':>5} {'walk':>5} {'pers':>5} {'stab':>5} {'stabN':>5} {'cons':>5} {'consN':>5}")  # 4개 평균, N = 야간(NIGHT)
for m in MODELS:
    s = summary[m]
    print(f"{s['name'][:22]:22s} {s['input']:>9} {s['infer_p50']:7.1f} {s['infer_p95']:6.1f} {s['pre_p50']:5.1f} "
          f"{s['post_fast_p50']:5.1f} {s['post_full_p50']:6.1f} {s['aihub_ms']:6.1f} {s['camvid_miou']:5.3f} "
          f"{s['camvid_road']:5.3f} {s['camvid_pavement']:5.3f} {s['camvid_walkable']:5.3f} {s['camvid_person']:5.3f} "
          f"{s['mean_stab_walk_iou']:5.3f} {s[NIGHT + '_stab_walk_iou']:5.3f} {s['mean_consensus_acc']:5.3f} {s[NIGHT + '_consensus_acc']:5.3f}")
