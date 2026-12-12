"""Distance to a standing person from IWRL6432 frames (points + tracks), against a true distance.

Input: JSON lines written by pymmw-iwrl6432/source/lib/iwrl6432_uart.py (or '-' for stdin),
or a raw UART capture (.bin). Per-frame CSV goes to stdout, the summary to stderr.

Person points: points in the forward corridor whose (x, y) cell is not static clutter in the
empty-room background capture; then the nearest group of points within --cluster-m in range.
Range is horizontal, hypot(x, y): this firmware profile reports z = 0 for every point.
"""

from math import atan2, degrees, hypot, isfinite
import argparse
import csv
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
SUB = Path(__file__).resolve().parents[2]  # 제출본 맨 위 폴더 (센서 코드는 sensor_runtime/)
sys.path.insert(0, str(SUB / 'sensor_runtime' / 'tof_experiment'))
from tof_zone import error_stats, percentile  # noqa: E402

RADAR_LIB = SUB / 'sensor_runtime' / 'mmwave_experiment' / 'pymmw-iwrl6432' / 'source'
COLUMNS = ['frame', 'points', 'corridor_points', 'person_points', 'person_median_m', 'person_min_m',
           'person_azimuth_deg', 'track_id', 'track_range_m', 'error_median_m', 'error_min_m', 'error_track_m']


def read_frames(path):
    path = str(path)
    if path == '-':
        yield from (json.loads(line) for line in sys.stdin if line.strip())
        return
    if path.endswith('.bin'):
        sys.path.insert(0, str(RADAR_LIB))
        from lib.iwrl6432_uart import FrameStream
        decoder = FrameStream()
        with open(path, 'rb') as stream:
            while chunk := stream.read(65536):
                yield from decoder.feed(chunk)
        return
    with open(path, encoding='utf-8') as stream:
        for line in stream:
            line = line.strip()
            if line.startswith('{'):
                yield json.loads(line)


class Corridor:
    def __init__(self, half_width=0.8, y_min=0.3, y_max=4.5, snr_db=0.0):
        self.half_width, self.y_min, self.y_max, self.snr_db = half_width, y_min, y_max, snr_db

    def points(self, frame):
        return [p for p in frame['detected_points'].values()
                if abs(p['x']) <= self.half_width and self.y_min <= p['y'] <= self.y_max
                and p['snr_db'] >= self.snr_db]

    def tracks(self, frame):
        return [t for t in frame.get('tracks', [])
                if abs(t[1]) <= self.half_width and self.y_min <= t[2] <= self.y_max]


class Clutter:
    """Cells (cell_m x cell_m in x, y) holding a point in >= min_fraction of background frames."""

    def __init__(self, frames, corridor, cell_m=0.2, min_fraction=0.2):
        self.cell_m = cell_m
        counts, n = {}, 0
        for frame in frames:
            n += 1
            for cell in {self.cell(p) for p in corridor.points(frame)}:
                counts[cell] = counts.get(cell, 0) + 1
        if not n:
            raise ValueError('background capture has no frames')
        self.frames = n
        self.cells = {c for c, k in counts.items() if k >= min_fraction * n}

    def cell(self, p):
        return int(p['x'] // self.cell_m), int(p['y'] // self.cell_m)

    def is_clutter(self, p):
        cx, cy = self.cell(p)
        return any((cx + dx, cy + dy) in self.cells for dx in (-1, 0, 1) for dy in (-1, 0, 1))


def person_cluster(points, cluster_m=0.4, min_points=2):
    pts = sorted(points, key=lambda p: hypot(p['x'], p['y']))
    for start in range(len(pts)):
        r0 = hypot(pts[start]['x'], pts[start]['y'])
        group = [p for p in pts[start:] if hypot(p['x'], p['y']) - r0 <= cluster_m]
        if len(group) >= min_points:
            return group
    return []


def analyse(frames, corridor, clutter=None, truth_m=None, cluster_m=0.4, min_points=2, skip=0, writer=None):
    count = with_person = with_track = 0
    med, mn, trk, e_med, e_min, e_trk, sizes = [], [], [], [], [], [], []
    for k, frame in enumerate(frames):
        if k < skip:
            continue
        count += 1
        corridor_pts = corridor.points(frame)
        fg = [p for p in corridor_pts if clutter is None or not clutter.is_clutter(p)]
        group = person_cluster(fg, cluster_m, min_points)
        row = [frame['frame'], len(frame['detected_points']), len(corridor_pts), len(group)] + [''] * 8
        if group:
            with_person += 1
            ranges = [hypot(p['x'], p['y']) for p in group]
            m, lo = percentile(ranges, 50), min(ranges)
            az = percentile([degrees(atan2(p['x'], p['y'])) for p in group], 50)
            med.append(m)
            mn.append(lo)
            sizes.append(len(group))
            row[4:7] = [f'{m:.4f}', f'{lo:.4f}', f'{az:+.1f}']
            if truth_m:
                e_med.append(m - truth_m)
                e_min.append(lo - truth_m)
                row[9:11] = [f'{m - truth_m:+.4f}', f'{lo - truth_m:+.4f}']
        tracks = corridor.tracks(frame)
        if tracks:
            with_track += 1
            tid, x, y = min(tracks, key=lambda t: hypot(t[1], t[2]))[:3]
            r = hypot(x, y)
            trk.append(r)
            row[7:9] = [tid, f'{r:.4f}']
            if truth_m:
                e_trk.append(r - truth_m)
                row[11] = f'{r - truth_m:+.4f}'
        if writer:
            writer.writerow(row)
    s = {'frames': count, 'truth_m': truth_m,
         'person_rate': with_person / count if count else 0.0,
         'track_rate': with_track / count if count else 0.0,
         'person_points_median': percentile(sizes, 50),
         'person_median_m': {'mean': sum(med) / len(med) if med else None, 'std': error_stats(med).get('std_m'),
                             'p05': percentile(med, 5), 'p95': percentile(med, 95)},
         'track_range_m': {'mean': sum(trk) / len(trk) if trk else None, 'std': error_stats(trk).get('std_m')},
         'clutter_cells': len(clutter.cells) if clutter else None}
    if truth_m:
        s['points_median_error'] = error_stats(e_med, truth_m)
        s['points_min_error'] = error_stats(e_min, truth_m)
        s['track_error'] = error_stats(e_trk, truth_m)
    return s


def format_summary(s):
    def mm(v, fmt='+.1f'):
        return '-' if v is None else f'{v * 1000:{fmt}}mm'
    lines = [f"frames={s['frames']} person_rate={s['person_rate']:.3f} track_rate={s['track_rate']:.3f} "
             f"person_points_median={s['person_points_median']} clutter_cells={s['clutter_cells']}"]
    pm = s['person_median_m']
    if pm['mean'] is not None:
        lines.append(f"person range mean={pm['mean']:.3f}m temporal_std={mm(pm['std'], '.1f')} "
                     f"p05..p95={pm['p05']:.3f}..{pm['p95']:.3f}m")
    if s.get('truth_m'):
        for key, name in (('points_median_error', 'points median'), ('points_min_error', 'points min'),
                          ('track_error', 'track')):
            e = s[key]
            if not e.get('n'):
                lines.append(f'{name}: no samples')
                continue
            lines.append(f"{name} vs truth {s['truth_m']:.3f} m: n={e['n']} bias={mm(e['bias_m'])} "
                         f"({e['rel_bias_pct']:+.2f}%) std={mm(e['std_m'], '.1f')} rmse={mm(e['rmse_m'], '.1f')} "
                         f"p95|e|={mm(e['p95_abs_m'], '.1f')}")
    return '\n'.join(lines)


def add_args(cli):
    cli.add_argument('--background', help='Empty-room radar capture (same placement) for clutter removal')
    cli.add_argument('--half-width', type=float, default=0.8, help='Corridor half width |x| in metres')
    cli.add_argument('--y-min', type=float, default=0.3)
    cli.add_argument('--y-max', type=float, default=4.5)
    cli.add_argument('--snr-db', type=float, default=0.0, help='Minimum point SNR')
    cli.add_argument('--cell-m', type=float, default=0.2, help='Background clutter cell size')
    cli.add_argument('--clutter-fraction', type=float, default=0.2,
                     help='A cell is clutter if it has points in this fraction of background frames')
    cli.add_argument('--cluster-m', type=float, default=0.4, help='Range spread of one person')
    cli.add_argument('--min-points', type=int, default=2, help='Points needed to call it a person')
    cli.add_argument('--skip', type=int, default=0, help='Frames to drop at the start')


def build(cli, args):
    values = (args.half_width, args.y_min, args.y_max, args.snr_db, args.cell_m, args.clutter_fraction,
              args.cluster_m)
    if not all(isfinite(v) for v in values) or not (args.half_width > 0 and 0 <= args.y_min < args.y_max
                                                     and args.cell_m > 0 and 0 < args.clutter_fraction <= 1
                                                     and args.cluster_m > 0 and args.min_points >= 1
                                                     and args.skip >= 0):
        cli.error('invalid corridor / clutter / cluster parameters')
    corridor = Corridor(args.half_width, args.y_min, args.y_max, args.snr_db)
    clutter = None
    if args.background:
        try:
            clutter = Clutter(read_frames(args.background), corridor, args.cell_m, args.clutter_fraction)
        except (OSError, ValueError) as error:
            cli.error(f'--background: {error}')
    return corridor, clutter


def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument('capture', help='Radar JSON lines, raw UART .bin, or - for stdin')
    cli.add_argument('--truth', type=float, help='True distance (m) from the sensor face to the body front')
    cli.add_argument('--summary-json', type=Path)
    add_args(cli)
    args = cli.parse_args()
    if args.truth is not None and not (isfinite(args.truth) and args.truth > 0):
        cli.error('--truth must be a positive distance in metres')
    corridor, clutter = build(cli, args)
    writer = csv.writer(sys.stdout)
    writer.writerow(COLUMNS)
    s = analyse(read_frames(args.capture), corridor, clutter, args.truth, args.cluster_m, args.min_points,
                args.skip, writer)
    if not s['frames']:
        cli.exit(1, 'No radar frames.\n')
    print(format_summary(s), file=sys.stderr)
    if args.summary_json:
        args.summary_json.write_text(json.dumps(s, indent=2))


if __name__ == '__main__':
    main()
