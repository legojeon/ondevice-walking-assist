#!/usr/bin/env python3
"""공유 버퍼 사용/미사용 지연 비교: 같은 빌드에서 pipeline.shared_buffers 만 바꿔 번갈아 실행하고 표로 모은다.

    python3 scripts/bench_shared.py --video data/mot17/MOT17-02.mp4 --input-fps 30 --out results/shared/MOT17-02
    python3 scripts/bench_shared.py --report-only --out results/shared/MOT17-02

배치: shared   = rpcmem + QNN memhandle 등록 (복사 없이 CPU 와 NPU 가 같은 메모리 사용, v2 기본)
      noshared = 일반 힙 + QNN RAW 등록 (실행마다 QNN 이 입출력 복사) + 프레임 전체 NV12→RGB 변환 후 전처리
결과: <out>/<배치>/trial<N>/, 요약: <out>/comparison.csv, comparison.md (값은 회차별 p50/p95 의 중앙값).
측정하는 동안 scripts/thermal_log.py 로 온도·클럭을 <out>/thermal_*.csv 에 기록한다.
"""
import argparse
import csv
import json
import os
import signal
import statistics
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results' / 'shared'
CONFIGS = {'shared': 'on', 'noshared': 'off'}
NAMES = {'shared': '공유 버퍼 사용 (v2 기본)', 'noshared': '공유 버퍼 미사용'}
# (열 이름, 지표 키, 통계) — 통계가 None 이면 summary 최상위 값 또는 계산값
METRICS = [
    ('처리 fps', 'aligned_fps', None),
    ('버린 프레임 %', 'dropped_pct', None),
    ('카메라→정렬 p50 ms', 'frame.camera_to_alignment_ms', 'p50'),
    ('카메라→정렬 p95 ms', 'frame.camera_to_alignment_ms', 'p95'),
    ('카메라→모델 끝 p50 ms', 'frame.camera_to_models_done_ms', 'p50'),
    ('버퍼 복사(+RGB) p50 ms', 'frame.staging_ms', 'p50'),
    ('전처리 YOLOX p50 ms', 'model.yolox.preprocess_ms', 'p50'),
    ('전처리 MiDaS p50 ms', 'model.midas.preprocess_ms', 'p50'),
    ('YOLOX 실행 p50 ms', 'model.yolox.exec_ms', 'p50'),
    ('MiDaS 실행 p50 ms', 'model.midas.exec_ms', 'p50'),
    ('YOLOX 실행 p95 ms', 'model.yolox.exec_ms', 'p95'),
    ('SLM 호출 p50 ms', 'slm.total_ms', 'p50'),
    ('카메라→SLM 끝 p50 ms', 'slm.camera_to_end_ms', 'p50'),
    ('최고 CPU °C', 'thermal_cpu', None),
    ('클럭 상한 내려간 회차', 'throttled', None),
]


# 측정에 사용한 Rubik Pi 3의 클럭 상한 (ENVIRONMENT.md 1장)
RUBIK_MAX_MHZ = {
    'policy0_max_mhz': 1958,
    'policy4_max_mhz': 2400,
    'policy7_max_mhz': 2707,
    'gpu_max_mhz': 812,
}


def thermal_of(trial_dir):
    tj = trial_dir / 'timing.json'
    if not tj.exists():
        return {}
    t = json.loads(tj.read_text())
    rows = [r for tc in sorted(OUT.glob('thermal*.csv')) for r in csv.DictReader(open(tc)) if t['start'] <= float(r['t']) <= t['end']]
    if not rows:
        return {}
    caps = RUBIK_MAX_MHZ.keys() & rows[0].keys()
    thr = any(int(r[c]) < RUBIK_MAX_MHZ[c] for r in rows for c in caps) or any(r['gpu_throttling'] not in ('0', '') for r in rows)
    return {'thermal_cpu': max(float(r['cpu_c']) for r in rows if r['cpu_c']), 'throttled': int(thr)}


def value(summary, key, stat):
    m = summary['metrics']
    if key in ('thermal_cpu', 'throttled'):
        return summary['_thermal'].get(key)
    if key == 'dropped_pct':
        p = summary['pipeline']
        return 100.0 * p['dropped'] / p['offered'] if p['offered'] else None
    if stat is None:
        return summary.get(key)
    return m.get(key, {}).get(stat)


def dump_threads(pgid, path):
    """멈춘 회차 진단용: 같은 프로세스 그룹의 rpm_pipeline 스레드별 이름·대기 위치(wchan)·CPU 틱"""
    lines = []
    for d in Path('/proc').glob('[0-9]*'):
        try:
            if os.getpgid(int(d.name)) != pgid or (d / 'comm').read_text().strip() != 'rpm_pipeline':
                continue
            for t in sorted((d / 'task').iterdir(), key=lambda x: int(x.name)):
                st = (t / 'stat').read_text().rsplit(')', 1)[1].split()
                lines.append(f"{t.name}\t{(t / 'comm').read_text().strip()}\t{(t / 'wchan').read_text().strip()}\t"
                             f"cpu_ticks={int(st[11]) + int(st[12])}")
        except (OSError, ProcessLookupError):
            continue
    path.write_text('\n'.join(lines) + '\n')


def run(cfg, trial, args):
    out = OUT / cfg / f'trial{trial}'
    cmd = [sys.executable, str(ROOT / 'run.py'), '--video', str(args.video), '--no-tof', '--duration', str(args.duration),
           '--shared', CONFIGS[cfg], '--out', str(out), f'run.warmup_s={args.warmup}', f'input.fps={args.input_fps}']
    print(f'[bench] {cfg} trial {trial} ...', flush=True)
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    with open(out / 'stdout.log', 'w') as so, open(out / 'stderr.log', 'w') as se:
        # 새 세션으로 띄워서, 멈추면 run.py 와 그 자식(rpm_pipeline)까지 한꺼번에 정리한다
        pr = subprocess.Popen(cmd, cwd=ROOT, stdout=so, stderr=se, start_new_session=True)
        try:
            code = pr.wait(timeout=args.duration + 180)
        except subprocess.TimeoutExpired:
            print(f'[bench] {cfg} trial {trial} timed out, killing', flush=True)
            dump_threads(pr.pid, out / 'hang_threads.txt')
            os.killpg(pr.pid, signal.SIGKILL)
            pr.wait()
            code = 'timeout'
    (out / 'timing.json').write_text(json.dumps({'start': t0, 'end': time.time()}))
    summary = out / 'summary.json'
    if code or not summary.is_file():
        summary.unlink(missing_ok=True)
        sys.exit(f'[bench] {cfg} trial {trial} failed ({code}), see {out}/stderr.log')
    if not json.loads(summary.read_text()).get('aligned_fps', 0) > 0:
        summary.unlink()
        sys.exit(f'[bench] no aligned frames, see {out}/stderr.log')


def report(configs):
    rows = []
    for cfg in configs:
        sums = []
        for p in sorted((OUT / cfg).glob('trial*/summary.json')):
            s = json.loads(p.read_text())
            s['_thermal'] = thermal_of(p.parent)
            sums.append(s)
        if not sums:
            continue
        row = {'배치': NAMES[cfg], '회차': len(sums)}
        for name, key, stat in METRICS:
            vals = [v for v in (value(s, key, stat) for s in sums) if v is not None]
            if key == 'throttled':
                row[name] = sum(vals) if vals else None
            elif key == 'thermal_cpu':
                row[name] = max(vals) if vals else None
            else:
                row[name] = round(statistics.median(vals), 1) if vals else None
        rows.append(row)
    if not rows:
        sys.exit('no results')
    cols = list(rows[0])
    with open(OUT / 'comparison.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, cols)
        w.writeheader()
        w.writerows(rows)
    md = ['| ' + ' | '.join(cols) + ' |', '|' + '---|' * len(cols)]
    md += ['| ' + ' | '.join('-' if r[c] is None else str(r[c]) for c in cols) + ' |' for r in rows]
    (OUT / 'comparison.md').write_text('\n'.join(md) + '\n')
    print('\n'.join(md))
    print(f'-> {OUT / "comparison.csv"}, {OUT / "comparison.md"}')


def main():
    global OUT
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--configs', nargs='+', default=list(CONFIGS), choices=list(CONFIGS))
    ap.add_argument('--trials', type=int, default=3)
    ap.add_argument('--duration', type=float, default=60)
    ap.add_argument('--warmup', type=float, default=10)
    ap.add_argument('--video', type=Path, required=False, default=ROOT / 'data' / 'mot17' / 'MOT17-02.mp4')
    ap.add_argument('--input-fps', type=int, default=30, help='입력 fps (영상의 원래 fps)')
    ap.add_argument('--out', type=Path, default=OUT, help='결과 폴더 (기본 results/shared)')
    ap.add_argument('--report-only', action='store_true')
    ap.add_argument('--skip-done', action='store_true', help='summary.json 이 이미 있는 회차는 건너뛴다')
    ap.add_argument('--no-thermal', action='store_true')
    args = ap.parse_args()
    OUT = args.out
    if not args.report_only:
        OUT.mkdir(parents=True, exist_ok=True)
        logger = None if args.no_thermal else subprocess.Popen(
            [sys.executable, str(ROOT / 'scripts' / 'thermal_log.py'), str(OUT / f'thermal_{int(time.time())}.csv')],
            stdout=subprocess.DEVNULL)
        try:
            # 회차를 배치 사이에 섞어 돌려 시간에 따른 발열·클럭 변화가 한 배치에 몰리지 않게 한다
            for t in range(1, args.trials + 1):
                for cfg in args.configs:
                    if args.skip_done and (OUT / cfg / f'trial{t}' / 'summary.json').exists():
                        continue
                    run(cfg, t, args)
        finally:
            if logger:
                logger.terminate()
                logger.wait()
    report(args.configs)


if __name__ == '__main__':
    main()
