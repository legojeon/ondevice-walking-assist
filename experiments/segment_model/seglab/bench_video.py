"""모델 1개를 MOT17 영상 프레임(common.VIDEOS)에 대해 실행: 단계별 지연 + 예측 맵 저장.

python3 bench_video.py MODEL_ID --trial N [--timing-only]
"""
import argparse
import json
import time

import cv2
import numpy as np

from common import ROOT, VIDEOS, QnnModel, pss_mib, soc_temp_c, stats

ap = argparse.ArgumentParser()
ap.add_argument('model')
ap.add_argument('--trial', type=int, default=0)
ap.add_argument('--timing-only', action='store_true')
ap.add_argument('--warmup', type=int, default=10)
args = ap.parse_args()

frames = {v: np.load(ROOT / 'work' / 'frames' / f'{v}.npy', mmap_mode='r') for v in VIDEOS}
out = ROOT / 'results' / 'video' / f'trial{args.trial}'
out.mkdir(parents=True, exist_ok=True)

pss0 = pss_mib()
m = QnnModel(args.model)
pss_loaded = pss_mib()
temp0 = soc_temp_c()

warm = np.ascontiguousarray(frames[VIDEOS[0]][0])
for _ in range(args.warmup):
    m.preprocess(warm); m.execute(); m.post_fast()

rows, maps = [], {}
for video, arr in frames.items():
    vm = []
    for i in range(len(arr)):
        rgb = np.ascontiguousarray(arr[i])
        t0 = time.perf_counter(); m.preprocess(rgb)
        t1 = time.perf_counter(); m.execute()
        t2 = time.perf_counter(); fast = m.post_fast()
        t3 = time.perf_counter()
        full = m.post_full(360, 640)
        t4 = time.perf_counter()
        rows.append(dict(video=video, i=i, pre=(t1 - t0) * 1e3, infer=(t2 - t1) * 1e3,
                         post_fast=(t3 - t2) * 1e3, post_full=(t4 - t3) * 1e3))
        if not args.timing_only:
            vm.append(cv2.resize(full, (320, 180), interpolation=cv2.INTER_NEAREST))
    if vm:
        maps[video] = np.stack(vm)

summary = dict(
    model=args.model, name=m.name, dataset=m.dataset, trial=args.trial,
    input=[m.in_h, m.in_w], output=[m.out_h, m.out_w, m.ncls], geometry=m.geom,
    load_ms=m.load_ms, pss_before_mib=pss0, pss_loaded_mib=pss_loaded, pss_end_mib=pss_mib(),
    temp_start=temp0, temp_end=soc_temp_c(),
    ctx_mib=(ROOT / 'models' / args.model / 'ctx.bin').stat().st_size / 2**20,
    timing={k: stats([r[k] for r in rows]) for k in ('pre', 'infer', 'post_fast', 'post_full')},
    e2e_fast=stats([r['pre'] + r['infer'] + r['post_fast'] for r in rows]),
    e2e_full=stats([r['pre'] + r['infer'] + r['post_full'] for r in rows]),
    per_video={v: stats([r['infer'] for r in rows if r['video'] == v]) for v in frames},
)
json.dump(dict(summary=summary, rows=rows), open(out / f'{args.model}.json', 'w'))
if maps:
    np.savez_compressed(ROOT / 'results' / 'video' / f'{args.model}_maps.npz', **maps)
m.close()
t = summary['timing']
print(f"{args.model:26s} trial{args.trial} infer p50 {t['infer']['p50']:6.1f}  pre {t['pre']['p50']:5.1f}  "
      f"post_fast {t['post_fast']['p50']:5.1f}  post_full {t['post_full']['p50']:5.1f} ms")
