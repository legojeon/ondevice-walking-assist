"""MOT17 영상 4개(분할 실험과 동일한 10fps 640x360 캐시, common.VIDEOS): 단계별 지연 + 검출 결과 저장.

python3 bench_video.py MODEL_ID --trial N [--timing-only]
"""
import argparse
import json
import time

import numpy as np

from common import FRAMES, ROOT, VIDEOS, QnnDetector, pss_mib, soc_temp_c, stats

ap = argparse.ArgumentParser()
ap.add_argument('model')
ap.add_argument('--trial', type=int, default=0)
ap.add_argument('--timing-only', action='store_true')
ap.add_argument('--warmup', type=int, default=10)
args = ap.parse_args()

frames = {v: np.load(FRAMES / f'{v}.npy', mmap_mode='r') for v in VIDEOS}
out = ROOT / 'results' / 'video' / f'trial{args.trial}'
out.mkdir(parents=True, exist_ok=True)

pss0 = pss_mib()
d = QnnDetector(args.model)
pss_loaded = pss_mib()
temp0 = soc_temp_c()
warm = np.ascontiguousarray(frames[VIDEOS[0]][0])
for _ in range(args.warmup):
    d.preprocess(warm); d.execute(); d.decode()

rows, dets = [], {}
for video, arr in frames.items():
    for i in range(len(arr)):
        rgb = np.ascontiguousarray(arr[i])
        t0 = time.perf_counter(); d.preprocess(rgb)
        t1 = time.perf_counter(); d.execute()
        t2 = time.perf_counter(); b, s, c = d.decode(conf=0.25, iou=0.45, max_det=50)   # 앱 설정
        t3 = time.perf_counter()
        rows.append(dict(video=video, i=i, pre=(t1 - t0) * 1e3, infer=(t2 - t1) * 1e3, post=(t3 - t2) * 1e3, n=len(s)))
        if not args.timing_only:
            dets[f'{video}/{i}'] = np.c_[b, s, c].astype(np.float32)

summary = dict(
    model=args.model, name=d.name, trial=args.trial, geometry=d.geom, io=d.info,
    load_ms=d.load_ms, pss_before_mib=pss0, pss_loaded_mib=pss_loaded, pss_end_mib=pss_mib(),
    temp_start=temp0, temp_end=soc_temp_c(),
    ctx_mib=(ROOT / 'models' / args.model / 'ctx.bin').stat().st_size / 2**20,
    timing={k: stats([r[k] for r in rows]) for k in ('pre', 'infer', 'post')},
    e2e=stats([r['pre'] + r['infer'] + r['post'] for r in rows]),
    per_video={v: stats([r['infer'] for r in rows if r['video'] == v]) for v in frames},
)
json.dump(dict(summary=summary, rows=rows), open(out / f'{args.model}.json', 'w'), default=float)
if dets:
    np.savez_compressed(ROOT / 'results' / 'video' / f'{args.model}_dets.npz', **dets)
d.close()
t = summary['timing']
print(f"{args.model:16s} trial{args.trial} infer p50 {t['infer']['p50']:6.2f}  pre {t['pre']['p50']:5.2f}  "
      f"post {t['post']['p50']:5.2f}  e2e p50 {summary['e2e']['p50']:6.2f} p95 {summary['e2e']['p95']:6.2f} ms")
