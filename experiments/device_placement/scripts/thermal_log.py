#!/usr/bin/env python3
"""온도·클럭 기록기: 1초마다 sysfs 를 읽어 CSV 로 남긴다 (쓰로틀링 확인용, root 불필요).

    python3 scripts/thermal_log.py results/thermal.csv            # Ctrl+C / SIGTERM 까지
    python3 scripts/thermal_log.py results/thermal.csv --period 0.5

열: t(epoch s), 온도(°C: cpu 최대, gpu, nsp, ddr, skin), CPU 클러스터별 현재/상한 클럭(MHz),
GPU 현재/상한 클럭(MHz), kgsl throttling, 0 이 아닌 cooling device 수.
쓰로틀링이면 *_max_mhz(상한)가 하드웨어 최대보다 내려가거나 cooling_active 가 0 보다 커진다.
"""
import argparse
import csv
import glob
import signal
import sys
import time
from pathlib import Path


def rd(p, default=None):
    try:
        return Path(p).read_text().strip()
    except OSError:
        return default


def zones():
    z = {}
    for d in glob.glob('/sys/class/thermal/thermal_zone*'):
        z.setdefault(rd(f'{d}/type', ''), []).append(f'{d}/temp')
    return z


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('out', type=Path)
    ap.add_argument('--period', type=float, default=1.0)
    args = ap.parse_args()
    Z = zones()
    groups = {  # 열 이름 → zone type 접두어
        'cpu_c': [p for k, v in Z.items() if k.startswith(('cpu', 'cpuss')) for p in v],
        'gpu_c': [p for k, v in Z.items() if k.startswith('gpuss') for p in v],
        'nsp_c': [p for k, v in Z.items() if k.startswith('nspss') for p in v],
        'ddr_c': Z.get('ddr-thermal', []),
        'skin_c': Z.get('sdm-skin-thermal', []),
    }
    policies = sorted(glob.glob('/sys/devices/system/cpu/cpufreq/policy*'), key=lambda p: int(p.rsplit('policy', 1)[1]))
    kgsl = '/sys/class/kgsl/kgsl-3d0'
    cooling = glob.glob('/sys/class/thermal/cooling_device*/cur_state')
    cols = ['t'] + list(groups)
    for p in policies:
        n = Path(p).name
        cols += [f'{n}_cur_mhz', f'{n}_max_mhz']
    cols += ['gpu_cur_mhz', 'gpu_max_mhz', 'gpu_throttling', 'cooling_active']
    hw = {Path(p).name: int(rd(f'{p}/cpuinfo_max_freq', 0)) // 1000 for p in policies}
    print('hw max MHz:', hw, 'gpu', int(rd(f'{kgsl}/devfreq/available_frequencies', '0').split()[0]) // 1_000_000, flush=True)

    stop = False

    def on_sig(*_):
        nonlocal stop
        stop = True
    signal.signal(signal.SIGTERM, on_sig)
    signal.signal(signal.SIGINT, on_sig)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with open(args.out, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(cols)
        nxt = time.time()
        while not stop:
            row = [round(time.time(), 2)]
            for paths in groups.values():
                vals = [int(v) for v in (rd(p) for p in paths) if v not in (None, '')]
                row.append(round(max(vals) / 1000, 1) if vals else '')
            for p in policies:
                row += [int(rd(f'{p}/scaling_cur_freq', 0)) // 1000, int(rd(f'{p}/scaling_max_freq', 0)) // 1000]
            row += [int(rd(f'{kgsl}/gpuclk', 0)) // 1_000_000, int(rd(f'{kgsl}/max_gpuclk', 0)) // 1_000_000,
                    rd(f'{kgsl}/throttling', ''), sum(1 for c in cooling if rd(c, '0') not in ('0', ''))]
            w.writerow(row)
            f.flush()
            nxt += args.period
            time.sleep(max(0.0, nxt - time.time()))


if __name__ == '__main__':
    sys.exit(main())
