"""공통: QNN 검출기 래퍼, letterbox, 디코더(yolo_raw / aihub), NMS."""
import ctypes as C
import glob
import json
import time
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SUB = ROOT.parents[1]                                            # 제출본 맨 위 폴더
BRIDGE = SUB / 'common' / 'qnn_bridge' / 'libvision_qnn.so'    # common/qnn_bridge/build.sh
FRAMES = SUB / 'experiments' / 'segment_model' / 'work' / 'frames'          # 분할 실험과 동일한 캐시
SEG_MAPS = SUB / 'experiments' / 'segment_model' / 'results' / 'video'       # 분할 예측(참조용)

# 영상 입력: 장치 배치·공유 버퍼 실험과 같은 MOT17 720p 영상 4개 (datasets/mot17_720p, scripts/setup_datasets.sh mot17)
# 02·09 고정 카메라 주간 거리, 04 높은 시점 야간 보행가, 05 걸으면서 찍은 주간 영상. 10 fps 640x360으로 캐시
VIDEOS = ['MOT17-02', 'MOT17-04', 'MOT17-05', 'MOT17-09']
NIGHT = 'MOT17-04'
PICKS = [('MOT17-02', 100), ('MOT17-04', 200), ('MOT17-05', 50), ('MOT17-05', 350), ('MOT17-09', 50), ('MOT17-09', 150)]
CAMVID = SUB / 'datasets' / 'camvid'                            # scripts/setup_datasets.sh

# 모델 ID → (표시명, 출력 형식, letterbox pad 값)
CANDIDATES = {
    'yolov8n_w8a16': ('YOLOv8n W8A16 (기준선)', 'yolo_raw', 114),
    'yolo11n_w8a8': ('YOLO11n W8A8 (AI Hub)', 'aihub', 0),
    'yolox_s_w8a8': ('YOLOX-S W8A8 (AI Hub)', 'aihub', 0),
    'yolox_s_w8a16': ('YOLOX-S W8A16 (AI Hub)', 'aihub', 0),
}
COCO = json.load(open(SUB / 'common' / 'coco80.json'))
if isinstance(COCO, dict):
    COCO = COCO.get('labels', list(COCO.values()))

# 보행 관련 그룹 (COCO80 index)
GROUP = {0: 'person', 1: 'two_wheeler', 3: 'two_wheeler', 2: 'vehicle', 5: 'vehicle', 7: 'vehicle',
         9: 'traffic', 11: 'traffic', 10: 'obstacle', 13: 'obstacle', 56: 'obstacle', 58: 'obstacle', 16: 'animal'}


class QnnDetector:
    def __init__(self, model_id):
        self.id = model_id
        self.name, self.fmt, self.pad = CANDIDATES[model_id]
        lib = C.CDLL(str(BRIDGE))
        lib.va_error.restype = C.c_char_p
        lib.va_open.argtypes = [C.c_char_p, C.c_char_p]
        lib.va_open.restype = C.c_void_p
        lib.va_info.argtypes = [C.c_void_p]
        lib.va_info.restype = C.c_char_p
        lib.va_execute.argtypes = [C.c_void_p]
        lib.va_execute.restype = C.c_int
        lib.va_close.argtypes = [C.c_void_p]
        for fn in (lib.va_input, lib.va_output):
            fn.argtypes = [C.c_void_p, C.c_uint32]
            fn.restype = C.c_void_p
        self.lib = lib
        t = time.perf_counter()
        self.h = lib.va_open(str(ROOT / 'models' / model_id / 'ctx.bin').encode(), b'libQnnHtp.so')
        if not self.h:
            raise RuntimeError(lib.va_error().decode())
        self.load_ms = (time.perf_counter() - t) * 1000
        self.info = json.loads(lib.va_info(self.h))
        im = self.info['inputs'][0]
        self.inp = self._view(lib.va_input, 0, im)[0]
        self.outs = [self._view(lib.va_output, i, m) for i, m in enumerate(self.info['outputs'])]
        self.in_h, self.in_w = self.inp.shape[:2]
        # uint8 픽셀 → 입력 정수값 배율 (uint8 입력: 1, uint16 입력(scale=1/65535): 257)
        self.mult = (1 / 255) / im['scale']
        assert abs(self.mult - round(self.mult)) < 1e-3 * self.mult and im['offset'] == 0, im
        self.mult = int(round(self.mult))
        self.geom = None
        self.tmp = None

    def _view(self, fn, idx, meta):
        dt = np.dtype(meta['dtype'])
        n = int(np.prod(meta['shape']))
        ptr = fn(self.h, idx)
        return np.ctypeslib.as_array((C.c_uint8 * (n * dt.itemsize)).from_address(ptr)).view(dt).reshape(meta['shape'])

    def _set_geometry(self, h, w):
        r = min(self.in_h / h, self.in_w / w)
        nh, nw = int(round(h * r)), int(round(w * r))
        top, left = (self.in_h - nh) // 2, (self.in_w - nw) // 2
        self.inp[...] = self.pad * self.mult
        self.tmp = np.empty((nh, nw, 3), np.uint8)
        self.geom = dict(src=(h, w), r=r, size=(nh, nw), top=top, left=left)

    def preprocess(self, rgb):
        h, w = rgb.shape[:2]
        if self.geom is None or self.geom['src'] != (h, w):
            self._set_geometry(h, w)
        g = self.geom
        nh, nw = g['size']
        dst = self.inp[g['top']:g['top'] + nh, g['left']:g['left'] + nw]
        if self.mult == 1:
            cv2.resize(rgb, (nw, nh), dst=dst, interpolation=cv2.INTER_LINEAR)
        else:
            cv2.resize(rgb, (nw, nh), dst=self.tmp, interpolation=cv2.INTER_LINEAR)
            np.multiply(self.tmp, self.mult, out=dst, casting='unsafe')

    def execute(self):
        if self.lib.va_execute(self.h):
            raise RuntimeError(self.lib.va_error().decode())

    def decode(self, conf=0.25, iou=0.45, max_det=100, pre_nms=3000):
        """→ boxes(N,4 xyxy, 원본 픽셀), scores(N), classes(N)."""
        if self.fmt == 'yolo_raw':
            meta = self.info['outputs'][0]
            raw = self.outs[0][0]                                   # 84 x 8400 (정수)
            cls_q = raw[4:]
            best = cls_q.max(0)
            keep = np.nonzero(best >= conf / meta['scale'])[0]
            if keep.size > pre_nms:
                keep = keep[np.argsort(-best[keep])[:pre_nms]]
            v = (raw[:, keep].astype(np.float32) + meta['offset']) * meta['scale']
            cx, cy, bw, bh = v[0], v[1], v[2], v[3]
            boxes = np.stack([cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2], 1)
            cls = v[4:].argmax(0)
            scores = v[4:][cls, np.arange(keep.size)]
        else:
            bm, sm = self.info['outputs'][0], self.info['outputs'][1]
            sq = self.outs[1][0]
            keep = np.nonzero(sq >= conf / sm['scale'] - sm['offset'])[0]
            if keep.size > pre_nms:
                keep = keep[np.argsort(-sq[keep])[:pre_nms]]
            boxes = (self.outs[0][0][keep].astype(np.float32) + bm['offset']) * bm['scale']
            scores = (sq[keep].astype(np.float32) + sm['offset']) * sm['scale']
            cls = self.outs[2][0][keep].astype(np.int64)
            m = scores >= conf
            boxes, scores, cls = boxes[m], scores[m], cls[m]
        if len(scores) == 0:
            return np.zeros((0, 4), np.float32), np.zeros(0, np.float32), np.zeros(0, np.int64)
        # class별 NMS (좌표 offset 트릭)
        off = boxes + (cls[:, None] * 4096).astype(np.float32)
        wh = np.c_[off[:, :2], off[:, 2:] - off[:, :2]]
        idx = cv2.dnn.NMSBoxes(wh.tolist(), scores.tolist(), conf, iou, top_k=max_det)
        idx = np.asarray(idx, np.int64).reshape(-1)[:max_det]
        boxes, scores, cls = boxes[idx], scores[idx], cls[idx]
        g = self.geom
        boxes = (boxes - [g['left'], g['top'], g['left'], g['top']]) / g['r']
        h, w = g['src']
        boxes = boxes.clip(0, [w, h, w, h])
        return boxes.astype(np.float32), scores.astype(np.float32), cls

    def close(self):
        if self.h:
            self.lib.va_close(self.h)
            self.h = None


def iou_matrix(a, b):
    if len(a) == 0 or len(b) == 0:
        return np.zeros((len(a), len(b)), np.float32)
    lt = np.maximum(a[:, None, :2], b[None, :, :2])
    rb = np.minimum(a[:, None, 2:], b[None, :, 2:])
    inter = np.prod(np.clip(rb - lt, 0, None), 2)
    area = lambda x: np.prod(x[:, 2:] - x[:, :2], 1)
    return inter / (area(a)[:, None] + area(b)[None] - inter + 1e-9)


def pss_mib():
    try:
        for line in open('/proc/self/smaps_rollup'):
            if line.startswith('Pss:'):
                return int(line.split()[1]) / 1024
    except OSError:
        return None


def soc_temp_c():
    out = {}
    for z in glob.glob('/sys/class/thermal/thermal_zone*'):
        try:
            name = open(f'{z}/type').read().strip()
            if any(k in name for k in ('cpu', 'nsp', 'cdsp', 'q6')):
                out[name] = int(open(f'{z}/temp').read()) / 1000
        except OSError:
            pass
    return out


def stats(xs):
    a = np.asarray(xs, np.float64)
    if a.size == 0:
        return None
    return dict(n=int(a.size), mean=float(a.mean()), p50=float(np.percentile(a, 50)),
                p95=float(np.percentile(a, 95)), max=float(a.max()))
