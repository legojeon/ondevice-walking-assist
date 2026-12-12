"""검출 헤드별(P3 80x80 / P4 40x40 / P5 20x20) 최대 점수·후보 수 진단 (CamVid 233장)."""
import json

import cv2
import numpy as np

from common import CAMVID, CANDIDATES, ROOT, QnnDetector

items = json.load(open(CAMVID / 'manifest.json'))['items']
HEADS = {'P3_80x80': slice(0, 6400), 'P4_40x40': slice(6400, 8000), 'P5_20x20': slice(8000, 8400)}
out = {}
for m in CANDIDATES:
    d = QnnDetector(m)
    acc = {k: dict(max=[], n25=[]) for k in HEADS}
    for it in items:
        d.preprocess(cv2.cvtColor(cv2.imread(str(CAMVID / it['image'])), cv2.COLOR_BGR2RGB)); d.execute()
        if d.fmt == 'aihub':
            sm = d.info['outputs'][1]
            s = (d.outs[1][0].astype(np.float32) + sm['offset']) * sm['scale']
        else:
            s = d.outs[0][0][4:].max(0) * d.info['outputs'][0]['scale']
        for k, sl in HEADS.items():
            acc[k]['max'].append(float(s[sl].max())); acc[k]['n25'].append(int((s[sl] >= 0.25).sum()))
    out[m] = {k: dict(mean_max_score=float(np.mean(v['max'])), mean_candidates_ge_025=float(np.mean(v['n25'])))
              for k, v in acc.items()}
    d.close()
    print(m, {k: (round(v['mean_max_score'], 3), round(v['mean_candidates_ge_025'], 1)) for k, v in out[m].items()})
json.dump(out, open(ROOT / 'results' / 'head_diagnostic.json', 'w'), indent=1)
