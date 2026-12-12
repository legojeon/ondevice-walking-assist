"""양자화 손실 확인: 같은 CamVid 부분집합에서 float DLC(QNN CPU, qnn-net-run) vs w8a8(HTP).

python3 quant_check.py MODEL_BASE [N]   예) ddrnet23_slim 20
"""
import json
import subprocess
import sys
import zipfile
from pathlib import Path

import cv2
import numpy as np

from common import CAMVID, ROOT, SUB, QnnModel, lut

base_id = sys.argv[1]
n = int(sys.argv[2]) if len(sys.argv) > 2 else 20
dataset = 'ade20k' if base_id.startswith('segformer') else 'cityscapes'
REL = 'https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models'
work = ROOT / 'work' / 'quant_check' / base_id
work.mkdir(parents=True, exist_ok=True)
zp = ROOT / 'downloads' / f'{base_id}-qnn_dlc-float.zip'
if not zp.exists():
    subprocess.run(['curl', '-fsSL', f'{REL}/{base_id}/releases/v0.67.0/{zp.name}', '-o', str(zp)], check=True)
with zipfile.ZipFile(zp) as z:
    z.extractall(work)
dlc = next(work.rglob('*.dlc'))
meta = json.load(open(next(work.rglob('metadata.json'))))['model_files'][0]
in_name, (_, IH, IW, _) = meta['inputs'][0]['name'], meta['inputs'][0]['shape']

cam = SUB / 'datasets' / 'camvid'
items = json.load(open(cam / 'manifest.json'))['items']
items = items[::max(1, len(items) // n)][:n]
q = QnnModel(f'{base_id}_w8a8')
table = lut(dataset)
N = 12
conf = {'float': np.zeros((N, N), np.int64), 'w8a8': np.zeros((N, N), np.int64)}
lst = open(work / 'inputs.txt', 'w')
gts, w8 = [], []
for k, it in enumerate(items):
    rgb = cv2.cvtColor(cv2.imread(str(cam / it['image'])), cv2.COLOR_BGR2RGB)
    gt = cv2.imread(str(cam / it['mask']), cv2.IMREAD_UNCHANGED)
    q.preprocess(rgb)
    (q.inp.astype(np.float32) / 255).tofile(work / f'in{k}.raw')   # 동일 letterbox 입력
    lst.write(f'{in_name}:={work / f"in{k}.raw"}\n')
    q.execute()
    w8.append(q.post_full(*gt.shape)); gts.append(gt)
lst.close()
geom = q.geom
q.close()
subprocess.run(['qnn-net-run', '--backend', 'libQnnCpu.so', '--dlc_path', str(dlc), '--model', '/usr/lib/libQnnModelDlc.so',
                '--input_list', str(work / 'inputs.txt'), '--output_dir', str(work / 'out')],
               check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
oname = meta['outputs'][0]['name']
oh, ow, oc = meta['outputs'][0]['shape'][1:]
sy, sx = oh / IH, ow / IW
y0, y1 = round(geom['top'] * sy), round((geom['top'] + geom['size'][0]) * sy)
x0, x1 = round(geom['left'] * sx), round((geom['left'] + geom['size'][1]) * sx)
for k, gt in enumerate(gts):
    raw = next((work / 'out' / f'Result_{k}').glob(f'{oname}*.raw'))
    lg = np.fromfile(raw, np.float32).reshape(oh, ow, oc)[y0:y1, x0:x1]
    fp = table[np.argmax(cv2.resize(lg, (gt.shape[1], gt.shape[0])), -1)]
    v = gt != 11
    for key, p in (('float', fp), ('w8a8', w8[k])):
        conf[key] += np.bincount(N * gt[v].astype(np.int64) + p[v], minlength=N * N).reshape(N, N)


def miou(c):
    ious = [c[i, i] / (c[i].sum() + c[:, i].sum() - c[i, i]) for i in range(11)]
    tp = c[3:5, 3:5].sum()
    return dict(miou11=float(np.mean(ious)), road=float(ious[3]), pavement=float(ious[4]),
                walkable=float(tp / (c[3:5].sum() + c[:, 3:5].sum() - tp)))


res = dict(model=base_id, images=len(items), float=miou(conf['float']), w8a8=miou(conf['w8a8']))
json.dump(res, open(ROOT / 'results' / f'quant_check_{base_id}.json', 'w'), indent=1)
print(json.dumps(res))
