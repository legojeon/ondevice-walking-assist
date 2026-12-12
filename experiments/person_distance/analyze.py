"""Analyse one session: ToF and mmWave distance to a standing person at every recorded distance.

    python3 -B analyze.py data/20261129

Uses data/<session>/tof_background.jsonl and radar_background.jsonl as empty-room references.
Writes results.csv (one row per sensor x distance), per-frame CSVs under frames/, summary.json,
and prints a comparison table plus each sensor's linearity across distances.
"""

import argparse
import csv
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
SUB = Path(__file__).resolve().parents[2]  # 제출본 맨 위 폴더 (센서 코드는 sensor_runtime/)
sys.path.insert(0, str(SUB / 'sensor_runtime' / 'tof_experiment'))
sys.path.insert(0, str(SUB / 'sensor_runtime' / 'tof_experiment' / 'accuracy'))
sys.path.insert(0, str(HERE))
import radar_person as radar  # noqa: E402
from run import FRAME_COLUMNS as TOF_COLUMNS, analyse as tof_analyse  # noqa: E402
from tof_zone import (PersonSelector, ZoneFilter, background_model, linear_fit, read_frames as tof_frames,  # noqa: E402
                      zone_indices)

TRUTH = re.compile(r'^(tof|radar)_(\d+(?:\.\d+)?)m\.jsonl$')
COLUMNS = ['sensor', 'truth_m', 'frames', 'detection_rate', 'measured_mean_m', 'bias_mm', 'rel_bias_pct',
           'std_mm', 'rmse_mm', 'p95_abs_mm', 'min_bias_mm', 'track_rate', 'track_bias_mm', 'track_rmse_mm']


def mm(e, key):
    return '' if not e or not e.get('n') else f'{e[key] * 1000:.1f}'


def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument('session', type=Path)
    cli.add_argument('--tof-accept-status', type=int, nargs='+', default=[5])
    cli.add_argument('--tof-bg-margin-m', type=float, default=0.3)
    cli.add_argument('--tof-cluster-m', type=float, default=0.3)
    cli.add_argument('--tof-min-zones', type=int, default=2)
    radar.add_args(cli)
    args = cli.parse_args()
    sess = args.session
    found = {}
    for p in sorted(sess.glob('*_*m.jsonl')):
        m = TRUTH.match(p.name)
        if m:
            found.setdefault(float(m.group(2)), {})[m.group(1)] = p
    if not found:
        cli.error(f'no tof_<d>m.jsonl / radar_<d>m.jsonl files in {sess}')

    frames_dir = sess / 'frames'
    frames_dir.mkdir(exist_ok=True)
    zfilter = ZoneFilter(args.tof_accept_status)
    tof_bg_path, radar_bg_path = sess / 'tof_background.jsonl', sess / 'radar_background.jsonl'
    tof_bg = background_model(tof_frames(tof_bg_path), zfilter) if tof_bg_path.exists() else None
    selector = PersonSelector(tof_bg, args.tof_bg_margin_m, args.tof_cluster_m, args.tof_min_zones)
    if args.background is None and radar_bg_path.exists():
        args.background = str(radar_bg_path)
    corridor, clutter = radar.build(cli, args)
    for name, ok in (('ToF', tof_bg is not None), ('radar', clutter is not None)):
        if not ok:
            print(f'warning: no {name} background capture; every return counts as the person', file=sys.stderr)

    rows, summary, fits = [], {}, {'tof': ([], []), 'radar': ([], []), 'radar_track': ([], [])}
    for truth in sorted(found):
        files = found[truth]
        if 'tof' in files:
            with open(frames_dir / f'tof_{truth:.3f}m.csv', 'w', newline='') as f:
                w = csv.writer(f)
                w.writerow(TOF_COLUMNS)
                s = tof_analyse(tof_frames(files['tof']), zone_indices((0, 7), (0, 7)), zfilter, truth,
                                writer=w, selector=selector)
            e = s['frame_median_error']
            rows.append(['ToF', f'{truth:.3f}', s['frames'], f"{s['detection_rate']:.3f}",
                         '' if s['median_m']['mean'] is None else f"{s['median_m']['mean']:.4f}",
                         mm(e, 'bias_m'), '' if not e.get('n') else f"{e['rel_bias_pct']:.2f}",
                         mm(e, 'std_m'), mm(e, 'rmse_m'), mm(e, 'p95_abs_m'), mm(s['frame_min_error'], 'bias_m'),
                         '', '', ''])
            summary[f'tof_{truth:.3f}'] = s
            if e.get('n'):
                fits['tof'][0].append(truth)
                fits['tof'][1].append(truth + e['bias_m'])
        if 'radar' in files:
            with open(frames_dir / f'radar_{truth:.3f}m.csv', 'w', newline='') as f:
                w = csv.writer(f)
                w.writerow(radar.COLUMNS)
                s = radar.analyse(radar.read_frames(files['radar']), corridor, clutter, truth, args.cluster_m,
                                  args.min_points, args.skip, w)
            e, et = s['points_median_error'], s['track_error']
            rows.append(['mmWave', f'{truth:.3f}', s['frames'], f"{s['person_rate']:.3f}",
                         '' if s['person_median_m']['mean'] is None else f"{s['person_median_m']['mean']:.4f}",
                         mm(e, 'bias_m'), '' if not e.get('n') else f"{e['rel_bias_pct']:.2f}",
                         mm(e, 'std_m'), mm(e, 'rmse_m'), mm(e, 'p95_abs_m'), mm(s['points_min_error'], 'bias_m'),
                         f"{s['track_rate']:.3f}", mm(et, 'bias_m'), mm(et, 'rmse_m')])
            summary[f'radar_{truth:.3f}'] = s
            if e.get('n'):
                fits['radar'][0].append(truth)
                fits['radar'][1].append(truth + e['bias_m'])
            if et.get('n'):
                fits['radar_track'][0].append(truth)
                fits['radar_track'][1].append(truth + et['bias_m'])

    with open(sess / 'results.csv', 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(COLUMNS)
        w.writerows(rows)
    lin = {k: linear_fit(*v) for k, v in fits.items()}
    summary['linearity'] = lin
    (sess / 'summary.json').write_text(json.dumps(summary, indent=2, ensure_ascii=False))

    widths = [7, 7, 6, 7, 9, 9, 8, 7, 8, 8, 8]
    head = ['sensor', 'truth', 'frames', 'detect', 'measured', 'bias_mm', 'bias_%', 'std_mm', 'rmse_mm',
            'p95_mm', 'track']
    print(' '.join(h.rjust(n) for h, n in zip(head, widths)))
    for r in rows:
        cells = r[:10] + ([r[11]] if r[11] else ['-'])
        print(' '.join(str(c or '-').rjust(n) for c, n in zip(cells, widths)))
    for k, fit in lin.items():
        if fit:
            print(f"{k:12s} measured = {fit['slope']:.4f} * truth {fit['intercept_m'] * 1000:+.1f} mm "
                  f"(R²={fit['r2']:.4f}, {len(fits[k][0])} distances)")
    print(f'-> {sess / "results.csv"}, {sess / "summary.json"}, {frames_dir}/')


if __name__ == '__main__':
    main()
