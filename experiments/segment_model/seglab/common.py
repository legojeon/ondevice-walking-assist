"""공통: QNN 실행기, 전처리(letterbox), 후처리, 클래스 매핑."""
import ctypes as C
import glob
import json
import os
import time
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SUB = ROOT.parents[1]                                            # 제출본 맨 위 폴더
BRIDGE = SUB / 'common' / 'qnn_bridge' / 'libvision_qnn.so'    # common/qnn_bridge/build.sh
MODELS = ROOT / 'models'
MOT17_720P = SUB / 'datasets' / 'mot17_720p'

# 영상 입력: 장치 배치·공유 버퍼 실험과 같은 MOT17 720p 영상 4개 (datasets/mot17_720p, scripts/setup_datasets.sh mot17)
# 02·09 고정 카메라 주간 거리, 04 높은 시점 야간 보행가, 05 걸으면서 찍은 주간 영상. 10 fps 640x360으로 캐시
VIDEOS = ['MOT17-02', 'MOT17-04', 'MOT17-05', 'MOT17-09']
NIGHT = 'MOT17-04'
PICKS = [('MOT17-02', 100), ('MOT17-04', 200), ('MOT17-05', 50), ('MOT17-05', 350), ('MOT17-09', 50), ('MOT17-09', 150)]

# 실험 대상 (모델 ID → 표시명, 학습 데이터셋)
CANDIDATES = {
    'ddrnet23_slim_w8a8': ('DDRNet23-Slim', 'cityscapes'),
    'pidnet_w8a8': ('PIDNet-S', 'cityscapes'),
    'ffnet_40s_w8a8': ('FFNet-40S', 'cityscapes'),
    'ffnet_54s_w8a8': ('FFNet-54S', 'cityscapes'),
    'ffnet_78s_w8a8': ('FFNet-78S', 'cityscapes'),
    'ffnet_78s_lowres_w8a8': ('FFNet-78S-LowRes', 'cityscapes'),
    'ffnet_122ns_lowres_w8a8': ('FFNet-122NS-LowRes', 'cityscapes'),
    'segformer_base_w8a8': ('SegFormer-B0 (ADE20K)', 'ade20k'),
}

# ---- 공통 라벨 공간: CamVid SegNet 11 클래스 (+11 = other/void) ----
CAMVID = ['sky', 'building', 'pole', 'road', 'pavement', 'tree', 'signsymbol',
          'fence', 'car', 'pedestrian', 'bicyclist']
OTHER = 11

# Cityscapes trainId → CamVid
_CS = {0: 3, 1: 4, 2: 1, 3: 1, 4: 7, 5: 2, 6: 6, 7: 6, 8: 5, 9: 5, 10: 0,
       11: 9, 12: 10, 13: 8, 14: 8, 15: 8, 16: 8, 17: 10, 18: 10}
# ADE20K(0-based, SegFormer id2label) → CamVid
_ADE = {2: 0, 0: 1, 1: 1, 25: 1, 48: 1, 84: 1, 61: 1, 93: 2, 87: 2, 42: 2,
        6: 3, 11: 4, 52: 4, 4: 5, 17: 5, 9: 5, 66: 5, 43: 6, 136: 6, 100: 6,
        32: 7, 38: 7, 20: 8, 80: 8, 83: 8, 102: 8, 12: 9, 127: 10, 116: 10}


def lut(dataset):
    table = np.full(256, OTHER, np.uint8)
    for k, v in (_CS if dataset == 'cityscapes' else _ADE).items():
        table[k] = v
    return table


# 보행 판단용 축약 그룹: 0 road, 1 sidewalk, 2 person, 3 vehicle, 4 other
WALK = ['road', 'sidewalk', 'person', 'vehicle', 'other']
_CAMVID_TO_WALK = np.full(256, 4, np.uint8)
_CAMVID_TO_WALK[3], _CAMVID_TO_WALK[4], _CAMVID_TO_WALK[9] = 0, 1, 2
_CAMVID_TO_WALK[8] = 3
_CAMVID_TO_WALK[10] = 3


def to_walk(camvid_map):
    return _CAMVID_TO_WALK[camvid_map]


class QnnModel:
    """libvision_qnn.so 위의 얇은 래퍼. uint8 입력 버퍼에 직접 resize 결과를 쓴다."""

    def __init__(self, model_id):
        self.id = model_id
        self.name, self.dataset = CANDIDATES[model_id]
        self.lut = lut(self.dataset)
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
        self.h = lib.va_open(str(MODELS / model_id / 'ctx.bin').encode(), b'libQnnHtp.so')
        if not self.h:
            raise RuntimeError(lib.va_error().decode())
        self.load_ms = (time.perf_counter() - t) * 1000
        self.info = json.loads(lib.va_info(self.h))
        im, om = self.info['inputs'][0], self.info['outputs'][0]
        assert im['dtype'] == 'uint8' and om['dtype'] == 'uint8', self.info
        # uint8 원본 픽셀을 그대로 넣는다. scale이 1/255와 0.5% 이내로 같아야 의미가 보존된다.
        assert abs(im['scale'] * 255 - 1) < 5e-3 and im['offset'] == 0, im
        self.input_scale_error = im['scale'] * 255 - 1
        self.inp = self._view(lib.va_input, im)[0]       # H, W, 3
        self.out = self._view(lib.va_output, om)[0]      # h, w, C
        self.in_h, self.in_w = self.inp.shape[:2]
        self.out_h, self.out_w, self.ncls = self.out.shape
        self.geom = None

    def _view(self, fn, meta):
        size = int(np.prod(meta['shape']))
        ptr = fn(self.h, 0)
        return np.ctypeslib.as_array((C.c_uint8 * size).from_address(ptr)).reshape(meta['shape'])

    def _set_geometry(self, h, w):
        """AI Hub resize_pad 규칙: 비율 유지, floor, 중앙 정렬, pad 0."""
        s = min(self.in_h / h, self.in_w / w)
        nh, nw = int(h * s), int(w * s)
        top, left = (self.in_h - nh) // 2, (self.in_w - nw) // 2
        self.inp[...] = 0
        sy, sx = self.out_h / self.in_h, self.out_w / self.in_w
        # 출력 좌표에서 실제 영상 영역 (padding 제외)
        crop = (int(round(top * sy)), int(round((top + nh) * sy)),
                int(round(left * sx)), int(round((left + nw) * sx)))
        self.geom = dict(src=(h, w), size=(nh, nw), top=top, left=left, crop=crop)

    def preprocess(self, rgb):
        h, w = rgb.shape[:2]
        if self.geom is None or self.geom['src'] != (h, w):
            self._set_geometry(h, w)
        g = self.geom
        nh, nw = g['size']
        dst = self.inp[g['top']:g['top'] + nh, g['left']:g['left'] + nw]
        cv2.resize(rgb, (nw, nh), dst=dst, interpolation=cv2.INTER_LINEAR)

    def execute(self):
        if self.lib.va_execute(self.h):
            raise RuntimeError(self.lib.va_error().decode())

    def logits_crop(self):
        y0, y1, x0, x1 = self.geom['crop']
        return self.out[y0:y1, x0:x1]

    def post_fast(self):
        """저해상도 argmax (출력 해상도의 영상 영역). per-tensor 양자화라 uint8 argmax = float argmax."""
        return self.lut[np.argmax(self.logits_crop(), axis=-1)]

    def post_full(self, h, w):
        """AI Hub 방식: logits bilinear 업샘플 → argmax (원본 크기)."""
        lg = self.logits_crop().astype(np.float32)
        up = cv2.resize(lg, (w, h), interpolation=cv2.INTER_LINEAR)
        return self.lut[np.argmax(up, axis=-1)]

    def close(self):
        if self.h:
            self.lib.va_close(self.h)
            self.h = None


def pss_mib():
    try:
        for line in open('/proc/self/smaps_rollup'):
            if line.startswith('Pss:'):
                return int(line.split()[1]) / 1024
    except OSError:
        return None


def soc_temp_c():
    temps = []
    for z in glob.glob('/sys/class/thermal/thermal_zone*'):
        try:
            name = open(f'{z}/type').read().strip()
            if any(k in name for k in ('cpu', 'nsp', 'cdsp', 'q6')):
                temps.append((name, int(open(f'{z}/temp').read()) / 1000))
        except OSError:
            pass
    return dict(temps)


def stats(xs):
    a = np.asarray(xs, np.float64)
    if a.size == 0:
        return None
    return dict(n=int(a.size), mean=float(a.mean()), p50=float(np.percentile(a, 50)),
                p95=float(np.percentile(a, 95)), max=float(a.max()))
