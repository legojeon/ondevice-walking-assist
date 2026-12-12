"""MOT17 영상 4개(분할·검출 실험과 동일한 캐시, common.VIDEOS): 단계별 지연 + 깊이 맵 저장.

python3 bench_video.py MODEL_ID --trial N [--timing-only]
"""
import argparse
import json
import time

import cv2
import numpy as np

from common import FRAMES, ROOT, VIDEOS, QnnDepth, pss_mib, soc_temp_c, stats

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
m = QnnDepth(args.model)
pss_loaded = pss_mib()
temp0 = soc_temp_c()
warm = np.ascontiguousarray(frames[VIDEOS[0]][0])
for _ in range(args.warmup):
    m.preprocess(warm); m.execute(); m.depth()

rows, maps = [], {}
for video, arr in frames.items():
    vm = []
    for i in range(len(arr)):
        rgb = np.ascontiguousarray(arr[i])
        t0 = time.perf_counter(); m.preprocess(rgb)
        t1 = time.perf_counter(); m.execute()
        t2 = time.perf_counter(); d = m.depth()          # 역양자화 + padding 제거 (앱의 map 좌표 방식)
        t3 = time.perf_counter()
        rows.append(dict(video=video, i=i, pre=(t1 - t0) * 1e3, infer=(t2 - t1) * 1e3, post=(t3 - t2) * 1e3))
        if not args.timing_only:
            vm.append(cv2.resize(d, (320, 180), interpolation=cv2.INTER_AREA).astype(np.float16))
    if vm:
        maps[video] = np.stack(vm)

summary = dict(
    model=args.model, name=m.name, trial=args.trial, geometry=m.geom, io=m.info,
    load_ms=m.load_ms, pss_before_mib=pss0, pss_loaded_mib=pss_loaded, pss_end_mib=pss_mib(),
    temp_start=temp0, temp_end=soc_temp_c(),
    ctx_mib=(ROOT / 'models' / args.model / 'ctx.bin').stat().st_size / 2**20,
    timing={k: stats([r[k] for r in rows]) for k in ('pre', 'infer', 'post')},
    e2e=stats([r['pre'] + r['infer'] + r['post'] for r in rows]),
)
json.dump(dict(summary=summary, rows=rows), open(out / f'{args.model}.json', 'w'), default=float)
if maps:
    np.savez_compressed(ROOT / 'results' / 'video' / f'{args.model}_maps.npz', **maps)
m.close()
t = summary['timing']
print(f"{args.model:22s} trial{args.trial} infer p50 {t['infer']['p50']:6.2f}  pre {t['pre']['p50']:5.2f}  "
      f"post {t['post']['p50']:5.2f}  e2e p50 {summary['e2e']['p50']:6.2f} p95 {summary['e2e']['p95']:6.2f} ms")
