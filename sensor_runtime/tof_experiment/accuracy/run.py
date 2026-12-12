"""Measure ToF distance accuracy against a known flat target (one capture, one true distance).

Per-frame CSV goes to stdout, a summary to stderr. With --truth the error columns and the
accuracy summary are filled; without it only precision (temporal spread) is reported.
"""

from math import isfinite
import argparse
import csv
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from tof_zone import (DEFAULT_COLS, DEFAULT_FOV_DEG, DEFAULT_MAX_M, DEFAULT_MIN_M, DEFAULT_ROWS,
                      DEFAULT_STATUS, SIDE, PersonSelector, ZoneFilter, background_model, error_stats,
                      percentile, read_frames, zone_indices, zone_label, zone_truth)

FRAME_COLUMNS = ['frame', 't_ms', 'temp_c', 'zone_valid', 'zone_total', 'median_m', 'min_m',
                 'sigma_median_mm', 'error_median_m', 'error_min_m', 'target_row', 'target_col']


def median(values):
    return percentile(values, 50)


def analyse(frames, zones, zfilter, truth_m=None, model='perpendicular', fov_deg=DEFAULT_FOV_DEG,
            skip=0, writer=None, selector=None):
    """Return the summary dict; optionally write per-frame rows.

    selector(frame, valid) -> subset of valid zones (e.g. PersonSelector); None keeps all of them.
    """
    truths = {i: zone_truth(i, truth_m, model, fov_deg) for i in zones} if truth_m else {}
    per_zone = {i: [] for i in zones}
    med_vals, min_vals, med_err, min_err, sigmas, temps = [], [], [], [], [], []
    frame_count = detected = valid_total = 0
    t0 = None
    first_frame = last_frame = None
    for k, frame in enumerate(frames):
        if k < skip:
            continue
        if t0 is None:
            t0 = frame['t_meas_ns']
            first_frame = frame['frame']
        last_frame = frame['frame']
        frame_count += 1
        temps.append(frame.get('temp_c', 0))
        valid = {}
        for i in zones:
            d = zfilter.distance(frame, i)
            if d is not None:
                valid[i] = d
        if selector is not None:
            valid = selector(frame, valid)
        for i, d in valid.items():
            per_zone[i].append(d)
        valid_total += len(valid)
        row = [frame['frame'], f"{(frame['t_meas_ns'] - t0) / 1e6:.1f}", frame.get('temp_c', ''),
               len(valid), len(zones)] + [''] * 7
        if valid:
            detected += 1
            dists = list(valid.values())
            med, mn = median(dists), min(dists)
            sig = median([frame['sigma_mm'][i] for i in valid])
            med_vals.append(med)
            min_vals.append(mn)
            sigmas.append(sig)
            row[5:8] = [f'{med:.4f}', f'{mn:.4f}', f'{sig:.0f}']
            row[10:12] = [f'{median([i // SIDE for i in valid]):.1f}', f'{median([i % SIDE for i in valid]):.1f}']
            if truth_m:
                # 프레임 대표값의 오차: 각 zone 을 자기 기대값으로 정규화한 뒤 중앙값/최솟값
                rel = [d - truths[i] for i, d in valid.items()]
                e_med, e_min = median(rel), min(rel)
                med_err.append(e_med)
                min_err.append(e_min)
                row[8:10] = [f'{e_med:+.4f}', f'{e_min:+.4f}']
        if writer:
            writer.writerow(row)

    summary = {
        'frames': frame_count, 'first_frame': first_frame, 'last_frame': last_frame,
        'zones': [zone_label(i) for i in zones], 'target': 'person' if selector else 'fixed', 'truth_m': truth_m, 'truth_model': model if truth_m else None,
        'fov_deg': fov_deg, 'statuses': sorted(zfilter.statuses), 'max_sigma_mm': zfilter.max_sigma_mm,
        'detection_rate': detected / frame_count if frame_count else 0.0,
        'zone_valid_fraction': valid_total / (frame_count * len(zones)) if frame_count else 0.0,
        'median_m': {'mean': sum(med_vals) / len(med_vals) if med_vals else None,
                     'std': error_stats(med_vals).get('std_m'),
                     'p05': percentile(med_vals, 5), 'p95': percentile(med_vals, 95)},
        'sigma_median_mm': median(sigmas),
        'temp_c': {'min': min(temps) if temps else None, 'max': max(temps) if temps else None},
    }
    zone_rows = []
    all_zone_err = []
    for i in zones:
        vals = per_zone[i]
        z = {'zone': zone_label(i), 'valid_fraction': len(vals) / frame_count if frame_count else 0.0,
             'mean_m': sum(vals) / len(vals) if vals else None, 'std_m': error_stats(vals).get('std_m')}
        if truth_m:
            errs = [d - truths[i] for d in vals]
            all_zone_err.extend(errs)
            z['truth_m'] = truths[i]
            z.update({k: v for k, v in error_stats(errs, truths[i]).items() if k != 'n'})
        zone_rows.append(z)
    summary['per_zone'] = zone_rows
    if truth_m:
        summary['frame_median_error'] = error_stats(med_err, truth_m)
        summary['frame_min_error'] = error_stats(min_err, truth_m)
        summary['zone_sample_error'] = error_stats(all_zone_err, truth_m)
    return summary


def format_summary(s):
    def m(v, unit='m', scale=1.0, fmt='.3f'):
        return '-' if v is None else f'{v * scale:{fmt}}{unit}'
    lines = [f"frames={s['frames']} detection_rate={s['detection_rate']:.3f} "
             f"zone_valid_fraction={s['zone_valid_fraction']:.3f} zones={len(s['zones'])} "
             f"sigma_median={m(s['sigma_median_mm'], 'mm', 1, '.0f')}"]
    md = s['median_m']
    lines.append(f"median distance mean={m(md['mean'])} temporal_std={m(md['std'], 'mm', 1000, '.1f')} "
                 f"p05..p95={m(md['p05'])}..{m(md['p95'])}")
    if s.get('truth_m'):
        for key, name in (('frame_median_error', 'frame median'), ('frame_min_error', 'frame min'),
                          ('zone_sample_error', 'zone samples')):
            e = s[key]
            if not e.get('n'):
                lines.append(f'{name}: no valid samples')
                continue
            lines.append(f"{name} vs truth {s['truth_m']:.3f} m ({s['truth_model']}): n={e['n']} "
                         f"bias={m(e['bias_m'], 'mm', 1000, '+.1f')} ({e['rel_bias_pct']:+.2f}%) "
                         f"std={m(e['std_m'], 'mm', 1000, '.1f')} rmse={m(e['rmse_m'], 'mm', 1000, '.1f')} "
                         f"({e['rel_rmse_pct']:.2f}%) mae={m(e['mae_m'], 'mm', 1000, '.1f')} "
                         f"p95|e|={m(e['p95_abs_m'], 'mm', 1000, '.1f')}")
    return '\n'.join(lines)


def write_zone_csv(path, summary):
    keys = ['zone', 'valid_fraction', 'mean_m', 'std_m', 'truth_m', 'bias_m', 'rmse_m', 'mae_m',
            'p95_abs_m', 'rel_bias_pct']
    with open(path, 'w', newline='') as out:
        w = csv.writer(out)
        w.writerow(keys)
        for z in summary['per_zone']:
            w.writerow(['' if z.get(k) is None else (f'{z[k]:.4f}' if isinstance(z[k], float) else z[k])
                        for k in keys])


def add_common_args(cli):
    cli.add_argument('--rows', type=int, nargs=2, metavar=('FIRST', 'LAST'),
                     help='Inclusive zone rows (default: centre 4x4 rows 2-5; all rows with --target person)')
    cli.add_argument('--cols', type=int, nargs=2, metavar=('FIRST', 'LAST'))
    cli.add_argument('--accept-status', type=int, nargs='+', default=list(DEFAULT_STATUS),
                     help='target_status values counted as valid (ST: 5 valid, 6/9 lower confidence)')
    cli.add_argument('--max-sigma-mm', type=float, help='Reject zones whose range sigma exceeds this')
    cli.add_argument('--min-m', type=float, default=DEFAULT_MIN_M)
    cli.add_argument('--max-m', type=float, default=DEFAULT_MAX_M)
    cli.add_argument('--truth-model', choices=('perpendicular', 'radial'), default='perpendicular',
                     help='Expected per-zone reading for a flat target normal to the sensor axis')
    cli.add_argument('--fov-deg', type=float, default=DEFAULT_FOV_DEG, help='Sensor FoV (VL53L7CX: 60)')
    cli.add_argument('--skip', type=int, default=0, help='Warm-up frames to drop at the start')
    cli.add_argument('--target', choices=('fixed', 'person'), default='fixed',
                     help='fixed: every valid zone in --rows/--cols (flat target). person: only the zones of '
                          'the nearest new object (a standing person), found against --background')
    cli.add_argument('--background', help='Empty-room capture for --target person')
    cli.add_argument('--bg-margin-m', type=float, default=0.3,
                     help='person: a zone must be this much closer than the background')
    cli.add_argument('--cluster-m', type=float, default=0.3, help='person: distance spread of one target')
    cli.add_argument('--min-zones', type=int, default=2, help='person: zones needed to call it a target')


def check_common_args(cli, args):
    if not (isfinite(args.min_m) and isfinite(args.max_m) and 0 <= args.min_m < args.max_m):
        cli.error('--min-m/--max-m require 0 <= MIN < MAX')
    if not (0 < args.fov_deg < 120) or args.skip < 0:
        cli.error('--fov-deg must be in (0, 120) and --skip >= 0')
    full = args.target == 'person'
    rows = tuple(args.rows) if args.rows else ((0, SIDE - 1) if full else DEFAULT_ROWS)
    cols = tuple(args.cols) if args.cols else ((0, SIDE - 1) if full else DEFAULT_COLS)
    try:
        zones = zone_indices(rows, cols)
    except ValueError as error:
        cli.error(str(error))
    zfilter = ZoneFilter(args.accept_status, args.max_sigma_mm, args.min_m, args.max_m)
    selector = None
    if args.target == 'person':
        if not (args.bg_margin_m >= 0 and args.cluster_m > 0 and args.min_zones >= 1):
            cli.error('--bg-margin-m >= 0, --cluster-m > 0 and --min-zones >= 1 are required')
        background = None
        if args.background:
            try:
                background = background_model(read_frames(args.background), zfilter)
            except (OSError, ValueError) as error:
                cli.error(f'--background: {error}')
        else:
            print('warning: --target person without --background uses every valid zone as foreground',
                  file=sys.stderr)
        selector = PersonSelector(background, args.bg_margin_m, args.cluster_m, args.min_zones)
    elif args.background:
        cli.error('--background is only used with --target person')
    return zones, zfilter, selector


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('capture', help='tof_stream JSON-lines capture, or - for a live stream on stdin')
    cli.add_argument('--truth', type=float, help='True distance (m) from the sensor face to the flat target')
    cli.add_argument('--zones-csv', type=Path, help='Write per-zone statistics to this CSV')
    cli.add_argument('--summary-json', type=Path, help='Write the summary to this JSON file')
    add_common_args(cli)
    args = cli.parse_args()
    if args.truth is not None and not (isfinite(args.truth) and args.truth > 0):
        cli.error('--truth must be a positive distance in metres')
    zones, zfilter, selector = check_common_args(cli, args)

    writer = csv.writer(sys.stdout)
    writer.writerow(FRAME_COLUMNS)
    summary = analyse(read_frames(args.capture), zones, zfilter, args.truth, args.truth_model,
                      args.fov_deg, args.skip, writer, selector)
    sys.stdout.flush()
    if not summary['frames']:
        cli.exit(1, 'No ToF frames.\n')
    summary['capture'] = str(args.capture)
    print(format_summary(summary), file=sys.stderr)
    if args.zones_csv:
        write_zone_csv(args.zones_csv, summary)
    if args.summary_json:
        args.summary_json.write_text(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
