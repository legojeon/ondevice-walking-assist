"""Record a live ToF capture for one known target distance.

Runs build/tof_stream and saves its JSON lines as captures/tof_<truth>m_<time>.jsonl,
the name format sweep.py reads the true distance from. Never overwrites a file.
"""

import argparse
from datetime import datetime
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
STREAM = ROOT / 'build' / 'tof_stream'


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('truth', type=float, help='True distance (m) from the sensor face to the flat target')
    cli.add_argument('--seconds', type=float, default=20, help='Recording length (default 20 s)')
    cli.add_argument('--freq', type=int, default=15, help='Ranging frequency, 1..15 Hz (8x8)')
    cli.add_argument('--out-dir', type=Path, default=ROOT / 'captures')
    cli.add_argument('--label', default='', help='Optional tag added to the file name (e.g. white_wall)')
    args = cli.parse_args()
    if not (0 < args.truth <= 4.0 and 0 < args.seconds <= 600 and 1 <= args.freq <= 15):
        cli.error('truth must be in (0, 4] m, seconds in (0, 600], freq in 1..15')
    if not STREAM.exists():
        cli.error(f'{STREAM} not built: cmake -S {ROOT} -B {ROOT / "build"} && cmake --build {ROOT / "build"}')
    args.out_dir.mkdir(parents=True, exist_ok=True)
    tag = f'_{args.label}' if args.label else ''
    out = args.out_dir / f'tof_{args.truth:.3f}m{tag}_{datetime.now():%Y%m%d_%H%M%S}.jsonl'
    cmd = [str(STREAM), '--seconds', str(args.seconds), '--freq', str(args.freq)]
    print(f'Recording {args.seconds:g} s at truth {args.truth:.3f} m -> {out}', file=sys.stderr, flush=True)
    with open(out, 'x', encoding='utf-8') as sink:
        code = subprocess.run(cmd, stdout=sink).returncode
    lines = sum(1 for _ in open(out, encoding='utf-8'))
    print(f'{lines} frames saved (tof_stream exit {code})', file=sys.stderr)
    print(out)
    return 0 if code == 0 and lines else 1


if __name__ == '__main__':
    raise SystemExit(main())
