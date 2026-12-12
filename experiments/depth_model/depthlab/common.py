"""공통: QNN 깊이 모델 래퍼(일반 양자화 입력 LUT), 전처리(stretch/letterbox), 출력 역양자화."""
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
FRAMES = SUB / 'experiments' / 'segment_model' / 'work' / 'frames'                 # 분할·검출 실험과 동일
SEG_MAPS = SUB / 'experiments' / 'segment_model' / 'results' / 'video' / 'ffnet_78s_lowres_w8a8_maps.npz'
DET = SUB / 'experiments' / 'detection_model' / 'results' / 'video' / 'yolov8n_w8a16_dets.npz'

# 영상 입력: 장치 배치·공유 버퍼 실험과 같은 MOT17 720p 영상 4개 (datasets/mot17_720p, scripts/setup_datasets.sh mot17)
# 02·09 고정 카메라 주간 거리, 04 높은 시점 야간 보행가, 05 걸으면서 찍은 주간 영상. 10 fps 640x360으로 캐시
VIDEOS = ['MOT17-02', 'MOT17-04', 'MOT17-05', 'MOT17-09']
NIGHT = 'MOT17-04'
PICKS = [('MOT17-02', 100), ('MOT17-04', 200), ('MOT17-05', 50), ('MOT17-05', 350), ('MOT17-09', 50), ('MOT17-09', 150)]
DA2K = SUB / 'datasets' / 'da2k'                                # scripts/setup_datasets.sh

# 모델 ID → (표시명, 전처리 방식). 출력은 모두 "값이 클수록 가까움"(상대 역깊이)
CANDIDATES = {
    'team_dav2s_w8a16': ('DAv2-Small W8A16 (팀, 현 권장)', 'stretch'),
    'team_midas_w8a8': ('MiDaS-v2.1 Small W8A8 (팀)', 'letterbox'),
    'aihub_midas_w8a8': ('MiDaS-v2.1 Small W8A8 (AI Hub v0.67)', 'letterbox'),
}
EXTRA = ROOT / 'models' / 'extra_candidates.json'     # 직접 양자화한 모델 등록
if EXTRA.exists():
    CANDIDATES.update({k: tuple(v) for k, v in json.load(open(EXTRA)).items()})


class QnnDepth:
    def __init__(self, model_id):
        self.id = model_id
        self.name, self.resize = CANDIDATES[model_id]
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
        im, om = self.info['inputs'][0], self.info['outputs'][0]
        self.inp = self._view(lib.va_input, im)[0]
        self.out = self._view(lib.va_output, om)[0]
        if self.out.ndim == 3:
            self.out = self.out[..., 0]
        self.in_h, self.in_w = self.inp.shape[:2]
        self.out_h, self.out_w = self.out.shape
        dt = np.dtype(im['dtype'])
        if np.issubdtype(dt, np.integer):
            # 0..255 픽셀 → 양자화 입력값 (QNN: real = (q + offset) * scale)
            q = np.floor(np.arange(256) / 255.0 / im['scale'] + 0.5) - im['offset']
            info = np.iinfo(dt)
            self.lut = q.clip(info.min, info.max).astype(dt)
            self.zero = self.lut[0]
        else:
            self.lut = (np.arange(256) / 255.0).astype(dt)
            self.zero = 0
        self.oscale, self.ooff = om.get('scale'), om.get('offset', 0)
        self.geom = None
        self.tmp = None

    def _view(self, fn, meta):
        dt = np.dtype(meta['dtype'])
        n = int(np.prod(meta['shape']))
        ptr = fn(self.h, 0)
        return np.ctypeslib.as_array((C.c_uint8 * (n * dt.itemsize)).from_address(ptr)).view(dt).reshape(meta['shape'])

    def _set_geometry(self, h, w):
        if self.resize == 'stretch':
            nh, nw, top, left = self.in_h, self.in_w, 0, 0
        else:  # AI Hub resize_pad: 비율 유지, floor, 중앙, pad 0
            r = min(self.in_h / h, self.in_w / w)
            nh, nw = int(h * r), int(w * r)
            top, left = (self.in_h - nh) // 2, (self.in_w - nw) // 2
        self.inp[...] = self.zero
        self.tmp = np.empty((nh, nw, 3), np.uint8)
        sy, sx = self.out_h / self.in_h, self.out_w / self.in_w
        crop = (int(round(top * sy)), int(round((top + nh) * sy)), int(round(left * sx)), int(round((left + nw) * sx)))
        self.geom = dict(src=(h, w), size=(nh, nw), top=top, left=left, crop=crop)

    def preprocess(self, rgb):
        h, w = rgb.shape[:2]
        if self.geom is None or self.geom['src'] != (h, w):
            self._set_geometry(h, w)
        g = self.geom
        nh, nw = g['size']
        cv2.resize(rgb, (nw, nh), dst=self.tmp, interpolation=cv2.INTER_LINEAR)
        self.inp[g['top']:g['top'] + nh, g['left']:g['left'] + nw] = self.lut[self.tmp]

    def execute(self):
        if self.lib.va_execute(self.h):
            raise RuntimeError(self.lib.va_error().decode())

    def depth(self):
        """출력 해상도의 영상 영역, float32 상대 역깊이 (클수록 가까움)."""
        y0, y1, x0, x1 = self.geom['crop']
        d = self.out[y0:y1, x0:x1]
        if self.oscale is not None:
            return (d.astype(np.float32) + self.ooff) * self.oscale
        return d.astype(np.float32)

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
