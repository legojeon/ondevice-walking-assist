"""VL53L7CX 8x8 zone geometry, validity and accuracy statistics (host side)."""

from math import radians, sqrt, tan
import json
import sys

ZONES = 64
SIDE = 8
DEFAULT_FOV_DEG = 60.0          # VL53L7CX 60°x60° (칩 ID는 L5CX로 읽히지만 L7CX 하드웨어 기준)
DEFAULT_ROWS = (2, 5)           # 파이프라인 안전 경고와 같은 중앙 4x4
DEFAULT_COLS = (2, 5)
DEFAULT_STATUS = (5,)           # ST: 5 = 유효. 6/9 = 신뢰도 낮은 유효
DEFAULT_MIN_M = 0.02            # VL53L7CX 유효 거리 범위
DEFAULT_MAX_M = 3.5


def read_frames(path):
    """tof_stream JSON lines: a capture file or '-' for stdin."""
    stream = sys.stdin if str(path) == '-' else open(path, encoding='utf-8')
    try:
        for line in stream:
            if line.strip():
                yield json.loads(line)
    finally:
        if stream is not sys.stdin:
            stream.close()


def zone_indices(rows=DEFAULT_ROWS, cols=DEFAULT_COLS):
    """Zone indices for inclusive row/column ranges."""
    (r0, r1), (c0, c1) = rows, cols
    if not (0 <= r0 <= r1 < SIDE and 0 <= c0 <= c1 < SIDE):
        raise ValueError('rows/cols must be inclusive ranges within 0..7')
    return [r * SIDE + c for r in range(r0, r1 + 1) for c in range(c0, c1 + 1)]


def zone_angles(index, fov_deg=DEFAULT_FOV_DEG):
    """Horizontal/vertical angle (rad) of the zone centre from the optical axis."""
    step = fov_deg / SIDE
    r, c = divmod(index, SIDE)
    return radians(-fov_deg / 2 + (c + 0.5) * step), radians(-fov_deg / 2 + (r + 0.5) * step)


def zone_truth(index, truth_m, model='perpendicular', fov_deg=DEFAULT_FOV_DEG):
    """Expected reading for a flat target perpendicular to the sensor axis at truth_m.

    perpendicular: every zone should read truth_m (sensor reports axial distance).
    radial: zone at angles (ax, ay) sees the plane along its ray, truth_m * sqrt(1+tan²ax+tan²ay).
    """
    if model == 'perpendicular':
        return truth_m
    if model == 'radial':
        ax, ay = zone_angles(index, fov_deg)
        return truth_m * sqrt(1 + tan(ax) ** 2 + tan(ay) ** 2)
    raise ValueError(f'unknown truth model {model!r}')


class ZoneFilter:
    def __init__(self, statuses=DEFAULT_STATUS, max_sigma_mm=None, min_m=DEFAULT_MIN_M, max_m=DEFAULT_MAX_M):
        self.statuses = frozenset(statuses)
        self.max_sigma_mm = max_sigma_mm
        self.min_m = min_m
        self.max_m = max_m

    def distance(self, frame, index):
        """Distance in metres if the zone is valid, else None."""
        if frame['nb_target'][index] <= 0 or frame['status'][index] not in self.statuses:
            return None
        if self.max_sigma_mm is not None and frame['sigma_mm'][index] > self.max_sigma_mm:
            return None
        d = frame['distance_mm'][index] / 1000.0
        return d if self.min_m <= d <= self.max_m else None


def percentile(values, q):
    if not values:
        return None
    s = sorted(values)
    k = (len(s) - 1) * q / 100.0
    lo = int(k)
    hi = min(lo + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (k - lo)


def error_stats(errors, truth_m=None):
    """bias/std/RMSE/MAE/p95 of signed errors (metres)."""
    n = len(errors)
    if not n:
        return {'n': 0}
    mean = sum(errors) / n
    std = sqrt(sum((e - mean) ** 2 for e in errors) / (n - 1)) if n > 1 else 0.0
    abs_e = [abs(e) for e in errors]
    out = {'n': n, 'bias_m': mean, 'std_m': std, 'rmse_m': sqrt(sum(e * e for e in errors) / n),
           'mae_m': sum(abs_e) / n, 'p95_abs_m': percentile(abs_e, 95), 'max_abs_m': max(abs_e)}
    if truth_m:
        out['rel_bias_pct'] = 100.0 * mean / truth_m
        out['rel_rmse_pct'] = 100.0 * out['rmse_m'] / truth_m
    return out


def linear_fit(xs, ys):
    """Least squares y = slope*x + intercept, with R²."""
    n = len(xs)
    if n < 2:
        return None
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    if sxx == 0:
        return None
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    intercept = my - slope * mx
    syy = sum((y - my) ** 2 for y in ys)
    sse = sum((y - (slope * x + intercept)) ** 2 for x, y in zip(xs, ys))
    return {'slope': slope, 'intercept_m': intercept, 'r2': 1 - sse / syy if syy else 1.0}


def zone_label(index):
    r, c = divmod(index, SIDE)
    return f'r{r}c{c}'


__all__ = ['ZONES', 'SIDE', 'DEFAULT_FOV_DEG', 'DEFAULT_ROWS', 'DEFAULT_COLS', 'DEFAULT_STATUS',
           'DEFAULT_MIN_M', 'DEFAULT_MAX_M', 'read_frames', 'zone_indices', 'zone_angles', 'zone_truth',
           'ZoneFilter', 'percentile', 'error_stats', 'linear_fit', 'zone_label',
           'background_model', 'PersonSelector']


def background_model(frames, zfilter, min_fraction=0.3):
    """Empty-room reference: zone -> median distance for zones valid in >= min_fraction of frames."""
    hits, count = {}, 0
    for frame in frames:
        count += 1
        for i in range(ZONES):
            d = zfilter.distance(frame, i)
            if d is not None:
                hits.setdefault(i, []).append(d)
    if not count:
        raise ValueError('background capture has no frames')
    return {i: percentile(v, 50) for i, v in hits.items() if len(v) >= min_fraction * count}


class PersonSelector:
    """Pick the zones that belong to a person (or any new object) in one frame.

    1. foreground: a valid zone with no stable background return, or closer than the background
       by more than bg_margin_m (needs a background capture; without one every valid zone counts).
    2. nearest cluster: from the nearest foreground zone outward, the first group of zones lying
       within cluster_m of each other in distance and holding at least min_zones zones.
    """

    def __init__(self, background=None, bg_margin_m=0.3, cluster_m=0.3, min_zones=2):
        self.background = background
        self.bg_margin_m = bg_margin_m
        self.cluster_m = cluster_m
        self.min_zones = min_zones

    def foreground(self, valid):
        if self.background is None:
            return dict(valid)
        return {i: d for i, d in valid.items()
                if i not in self.background or d < self.background[i] - self.bg_margin_m}

    def __call__(self, frame, valid):
        fg = sorted(self.foreground(valid).items(), key=lambda t: t[1])
        for start in range(len(fg)):
            group = [(i, d) for i, d in fg[start:] if d - fg[start][1] <= self.cluster_m]
            if len(group) >= self.min_zones:
                return dict(group)
        return {}
