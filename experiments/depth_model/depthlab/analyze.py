"""집계: 지연(3 trial), DA-2K, 영상(시간 안정성, 지면 단조성, 객체 순서, 모델 간 일치), 시각화."""
import json

import cv2
import numpy as np

from common import CANDIDATES, DET, FRAMES, PICKS, ROOT, SEG_MAPS

RES = ROOT / 'results'
MODELS = [m for m in CANDIDATES if (RES / 'video' / f'{m}_maps.npz').exists()]
GROUND = (3, 4)            # CamVid road, pavement (FFNet-78S-LowRes 예측)
OBJ = {0, 2, 5, 7}         # person, car, bus, truck (YOLOv8n W8A16 검출)


def rank(a):
    r = np.empty(a.size, np.float64)
    r[np.argsort(a, kind='stable')] = np.arange(a.size)
    return r


def spearman(a, b):
    if a.size < 10:
        return np.nan
    ra, rb = rank(a), rank(b)
    ra -= ra.mean(); rb -= rb.mean()
    den = np.sqrt((ra ** 2).sum() * (rb ** 2).sum())
    return float((ra * rb).sum() / den) if den else np.nan


def trials(m):
    return [json.load(open(t / f'{m}.json'))['summary'] for t in sorted((RES / 'video').glob('trial*'))
            if (t / f'{m}.json').exists()]


summary = {}
for m in MODELS:
    tr = trials(m)
    s0 = tr[0]
    med = lambda f: float(np.median([f(s) for s in tr]))
    row = dict(name=CANDIDATES[m][0], trials=len(tr), ctx_mib=s0['ctx_mib'], load_ms=s0['load_ms'],
               pss_model_mib=s0['pss_loaded_mib'] - s0['pss_before_mib'],
               input=f"{s0['io']['inputs'][0]['shape'][2]}x{s0['io']['inputs'][0]['shape'][1]} {s0['io']['inputs'][0]['dtype']}",
               output_dtype=s0['io']['outputs'][0]['dtype'])
    for k in ('pre', 'infer', 'post'):
        row[f'{k}_p50'] = med(lambda s: s['timing'][k]['p50'])
        row[f'{k}_p95'] = med(lambda s: s['timing'][k]['p95'])
    row['infer_p50_range'] = [min(s['timing']['infer']['p50'] for s in tr), max(s['timing']['infer']['p50'] for s in tr)]
    row['e2e_p50'] = med(lambda s: s['e2e']['p50'])
    row['e2e_p95'] = med(lambda s: s['e2e']['p95'])
    da = json.load(open(RES / 'da2k' / f'{m}.json'))
    row['da2k'] = da['accuracy']
    summary[m] = row

maps = {m: {k: v.astype(np.float32) for k, v in np.load(RES / 'video' / f'{m}_maps.npz').items()} for m in MODELS}
seg = dict(np.load(SEG_MAPS))
dets = dict(np.load(DET))
videos = list(maps[MODELS[0]])

for m in MODELS:
    for v in videos:
        D = maps[m][v]
        n = len(D)
        # 1) 시간 안정성: t+1을 t에 최소제곱 scale·shift 정렬 후 상대 오차 (작을수록 안정)
        errs = []
        for t in range(n - 1):
            a, b = D[t].ravel(), D[t + 1].ravel()
            A = np.c_[b, np.ones_like(b)]
            coef, *_ = np.linalg.lstsq(A, a, rcond=None)
            errs.append(float(np.mean(np.abs(A @ coef - a)) / (np.mean(np.abs(a)) + 1e-6)))
        # 2) 지면 단조성: 지면 픽셀에서 행(아래쪽일수록 큼)과 역깊이의 Spearman 상관
        rhos = []
        for t in range(n):
            g = np.isin(seg[v][t], GROUND)
            if g.sum() < 200:
                continue
            ys = np.nonzero(g)[0].astype(np.float64)
            rhos.append(spearman(ys, D[t][g].astype(np.float64)))
        rhos = np.array([r for r in rhos if not np.isnan(r)])
        # 3) 객체 순서: 박스 바닥 y가 30px 이상 아래인 객체가 더 가까워야 함 (평지 가정)
        ok = tot = 0
        for t in range(n):
            d = dets[f'{v}/{t}']
            d = d[np.isin(d[:, 5], list(OBJ)) & ((d[:, 3] - d[:, 1]) >= 30)]
            if len(d) < 2:
                continue
            vals = []
            for x0, y0, x1, y1, *_ in d:
                roi = D[t][int(y0 / 2):max(int(y0 / 2) + 1, int(y1 / 2)), int(x0 / 2):max(int(x0 / 2) + 1, int(x1 / 2))]
                vals.append(np.quantile(roi, 0.9))
            for i in range(len(d)):
                for j in range(i + 1, len(d)):
                    dy = d[i, 3] - d[j, 3]
                    if abs(dy) < 30:
                        continue
                    tot += 1
                    ok += int((vals[i] > vals[j]) == (dy > 0))
        summary[m][v] = dict(temporal_rel_err=float(np.mean(errs)), temporal_rel_err_p95=float(np.percentile(errs, 95)),
                             ground_rho_mean=float(rhos.mean()), ground_rho_frac_gt05=float((rhos > 0.5).mean()),
                             ground_frames=int(rhos.size), object_order_acc=ok / tot if tot else None, object_pairs=tot)

# 4) 모델 간 일치 (프레임별 Spearman, 기준: 팀 DAv2)
ref = MODELS[0]
for m in MODELS[1:]:
    for v in videos:
        summary[m][v]['spearman_vs_ref'] = float(np.nanmean([spearman(maps[ref][v][t].ravel(), maps[m][v][t].ravel())
                                                             for t in range(len(maps[m][v]))]))
for m in MODELS:   # 영상 4개 평균. 객체 순서는 전체 쌍 기준
    xs = [summary[m][v] for v in videos]
    pairs = sum(x['object_pairs'] for x in xs)
    summary[m]['mean'] = dict(
        temporal_rel_err=float(np.mean([x['temporal_rel_err'] for x in xs])),
        ground_rho_mean=float(np.mean([x['ground_rho_mean'] for x in xs])),
        object_order_acc=(sum(x['object_order_acc'] * x['object_pairs'] for x in xs if x['object_pairs']) / pairs) if pairs else None,
        object_pairs=pairs)

json.dump(summary, open(RES / 'summary.json', 'w'), indent=1, default=float)

# ---- 시각화 ----
vis = RES / 'vis'
vis.mkdir(exist_ok=True)
frames = {v: np.load(FRAMES / f'{v}.npy', mmap_mode='r') for v in videos}


def colorize(d):
    lo, hi = np.percentile(d, 2), np.percentile(d, 98)
    u8 = (np.clip((d - lo) / (hi - lo + 1e-6), 0, 1) * 255).astype(np.uint8)
    return cv2.cvtColor(cv2.applyColorMap(u8, cv2.COLORMAP_INFERNO), cv2.COLOR_BGR2RGB)


def label(img, text):
    img = img.copy()
    cv2.rectangle(img, (0, 0), (320, 18), (0, 0, 0), -1)
    cv2.putText(img, text, (4, 13), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1, cv2.LINE_AA)
    return img


def tile(v, t):
    col = [label(cv2.resize(np.ascontiguousarray(frames[v][t]), (320, 180)), f'{v} {t / 10:.0f}s input')]
    col += [label(colorize(maps[m][v][t]), m) for m in MODELS]
    return np.vstack(col)


grid = np.hstack([tile(v, t) for v, t in PICKS])
cv2.imwrite(str(vis / 'grid_depth.jpg'), cv2.cvtColor(grid, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 88])
for v in videos:
    k = len(MODELS) + 1
    vw = cv2.VideoWriter(str(vis / f'{v}_side_by_side.mp4'), cv2.VideoWriter_fourcc(*'mp4v'), 10, (320 * k, 180))
    for t in range(len(frames[v])):
        row = [label(cv2.resize(np.ascontiguousarray(frames[v][t]), (320, 180)), 'input')]
        row += [label(colorize(maps[m][v][t]), m) for m in MODELS]
        vw.write(cv2.cvtColor(np.hstack(row), cv2.COLOR_RGB2BGR))
    vw.release()

for m, r in summary.items():
    print(f"{m}: infer {r['infer_p50']:.2f}/{r['infer_p95']:.2f} pre {r['pre_p50']:.2f} post {r['post_p50']:.2f} "
          f"e2e {r['e2e_p50']:.2f}/{r['e2e_p95']:.2f} | DA-2K {r['da2k']['all']:.3f} outdoor {r['da2k']['outdoor']:.3f}")
    for v in videos:
        print('   ', v, {k: (round(x, 3) if isinstance(x, float) else x) for k, x in r[v].items()})
