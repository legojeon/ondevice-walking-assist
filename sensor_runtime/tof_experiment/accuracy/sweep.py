"""Combine captures taken at several known distances into one accuracy / linearity table.

Each capture is FILE:TRUTH_M, or a file whose name contains the distance as `_<metres>m`
(e.g. captures/tof_1.50m_20261129_101500.jsonl, as written by record.py).
"""

import argparse
import csv
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
from run import add_common_args, analyse, check_common_args  # noqa: E402
from tof_zone import error_stats, linear_fit, read_frames  # noqa: E402

NAME_TRUTH = re.compile(r'_(\d+(?:\.\d+)?)m(?:_|\.|$)')
COLUMNS = ['truth_m', 'capture', 'frames', 'detection_rate', 'zone_valid_fraction', 'measured_median_m',
           'bias_mm', 'rel_bias_pct', 'temporal_std_mm', 'rmse_mm', 'rel_rmse_pct', 'p95_abs_mm',
           'min_bias_mm', 'zone_rmse_mm', 'sigma_median_mm']


def parse_item(item):
    if ':' in item and not Path(item).exists():
        path, truth = item.rsplit(':', 1)
        return Path(path), float(truth)
    match = NAME_TRUTH.search(Path(item).name)
    if not match:
        raise ValueError(f'{item}: give FILE:TRUTH_M or put _<metres>m in the file name')
    return Path(item), float(match.group(1))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('captures', nargs='+', help='FILE:TRUTH_M or files named *_<metres>m*.jsonl')
    cli.add_argument('--zones-csv', type=Path, help='Write per-zone bias for every distance to this CSV')
    add_common_args(cli)
    args = cli.parse_args()
    zones, zfilter, selector = check_common_args(cli, args)
    try:
        items = sorted((parse_item(c) for c in args.captures), key=lambda t: t[1])
    except ValueError as error:
        cli.error(str(error))

    writer = csv.writer(sys.stdout)
    writer.writerow(COLUMNS)
    truths, measured, frame_errors, zone_out = [], [], [], []
    for path, truth in items:
        s = analyse(read_frames(path), zones, zfilter, truth, args.truth_model, args.fov_deg, args.skip,
                     selector=selector)
        e, e_min, ez = s['frame_median_error'], s['frame_min_error'], s['zone_sample_error']

        def mm(d, key):
            return '' if not d.get('n') or d.get(key) is None else f'{d[key] * 1000:.1f}'

        def pct(d, key):
            return '' if not d.get('n') else f'{d[key]:.2f}'
        mean_med = s['median_m']['mean']
        writer.writerow([f'{truth:.3f}', path.name, s['frames'], f"{s['detection_rate']:.3f}",
                         f"{s['zone_valid_fraction']:.3f}", '' if mean_med is None else f'{mean_med:.4f}',
                         mm(e, 'bias_m'), pct(e, 'rel_bias_pct'), mm(e, 'std_m'), mm(e, 'rmse_m'),
                         pct(e, 'rel_rmse_pct'), mm(e, 'p95_abs_m'), mm(e_min, 'bias_m'), mm(ez, 'rmse_m'),
                         '' if s['sigma_median_mm'] is None else f"{s['sigma_median_mm']:.0f}"])
        sys.stdout.flush()
        if e.get('n'):
            truths.append(truth)
            measured.append(truth + e['bias_m'])
            frame_errors.append(e['bias_m'])
        for z in s['per_zone']:
            zone_out.append([f'{truth:.3f}', z['zone'], f"{z['valid_fraction']:.3f}",
                             '' if z.get('bias_m') is None else f"{z['bias_m'] * 1000:.1f}",
                             '' if z.get('std_m') is None else f"{z['std_m'] * 1000:.1f}"])
        print(f'{path.name}: truth={truth:.3f} m frames={s["frames"]} detection={s["detection_rate"]:.3f}',
              file=sys.stderr)

    fit = linear_fit(truths, measured)
    overall = error_stats(frame_errors)
    if fit:
        print(f"linearity: measured = {fit['slope']:.4f} * truth {fit['intercept_m'] * 1000:+.1f} mm "
              f"(R²={fit['r2']:.5f}, {len(truths)} distances)", file=sys.stderr)
    if overall.get('n'):
        print(f"bias across distances: mean={overall['bias_m'] * 1000:+.1f} mm "
              f"rms={overall['rmse_m'] * 1000:.1f} mm max|bias|={overall['max_abs_m'] * 1000:.1f} mm",
              file=sys.stderr)
    if args.zones_csv:
        with open(args.zones_csv, 'w', newline='') as out:
            w = csv.writer(out)
            w.writerow(['truth_m', 'zone', 'valid_fraction', 'bias_mm', 'std_mm'])
            w.writerows(zone_out)
    if not truths:
        cli.exit(1, 'No capture had valid zones.\n')


if __name__ == '__main__':
    main()
