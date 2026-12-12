"""Record ToF (VL53L7CX) and mmWave (IWRL6432) at the same time for one standing distance.

    python3 -B record.py background          # nobody in front of the sensors
    python3 -B record.py 1.2                 # stand 1.2 m from the sensor face

Files go to data/<session>/: tof_<d>m.jsonl, radar_<d>m.jsonl (or *_background.jsonl), plus a
.log with both programs' messages. An existing recording for the same distance is overwritten.
The ToF needs ~12 s to load its firmware, so the radar starts only after the first ToF frame
and both then record for --seconds together.
"""

import argparse
from datetime import date
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
SUB = Path(__file__).resolve().parents[2]  # 제출본 맨 위 폴더 (센서 코드는 sensor_runtime/)
TOF_STREAM = SUB / 'sensor_runtime' / 'tof_experiment' / 'build' / 'tof_stream'
RADAR_UART = SUB / 'sensor_runtime' / 'mmwave_experiment' / 'pymmw-iwrl6432' / 'source' / 'lib' / 'iwrl6432_uart.py'


def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument('distance', help="True distance in metres (sensor face -> body front), or 'background'")
    cli.add_argument('--seconds', type=float, default=20, help='Recording length for both sensors (default 20)')
    cli.add_argument('--session', default=f'{date.today():%Y%m%d}', help='Sub-folder under data/')
    cli.add_argument('--radar-port', default='/dev/ttyACM0')
    cli.add_argument('--radar-profile', type=Path, help='Alternate radar cfg (default: tracking profile)')
    cli.add_argument('--no-static', action='store_true',
                     help='Keep radar clutter removal on (a still person may then vanish)')
    cli.add_argument('--tof-only', action='store_true')
    cli.add_argument('--radar-only', action='store_true')
    cli.add_argument('--demo', action='store_true', help='Show both sensors live in a browser (view.py --follow)')
    cli.add_argument('--port', type=int, default=8992, help='--demo port')
    args = cli.parse_args()
    if args.distance == 'background':
        tag = 'background'
    else:
        try:
            d = float(args.distance)
        except ValueError:
            cli.error("distance must be a number in metres or 'background'")
        if not 0.1 <= d <= 5.0:
            cli.error('distance must be within 0.1..5.0 m')
        tag = f'{d:.3f}m'
    if not 3 <= args.seconds <= 120:
        cli.error('--seconds must be within 3..120')
    use_tof, use_radar = not args.radar_only, not args.tof_only
    if not (use_tof or use_radar):
        cli.error('--tof-only and --radar-only exclude each other')
    if use_tof and not TOF_STREAM.exists():
        cli.error(f'{TOF_STREAM} missing: cmake -S sensor_runtime/tof_experiment -B sensor_runtime/tof_experiment/build && '
                  'cmake --build sensor_runtime/tof_experiment/build')

    out = HERE / 'data' / args.session
    out.mkdir(parents=True, exist_ok=True)
    tof_path, radar_path, log_path = out / f'tof_{tag}.jsonl', out / f'radar_{tag}.jsonl', out / f'{tag}.log'
    for p in (tof_path if use_tof else None, radar_path if use_radar else None):
        if p and p.exists():  # 덮어쓰기: 먼저 지워서 --demo 화면이 이전 내용을 읽지 않게 함
            print(f'Overwriting {p}', flush=True)
            p.unlink()

    log = open(log_path, 'w', encoding='utf-8')
    log.write(f'--- {time.strftime("%F %T")} distance={args.distance} seconds={args.seconds}\n')
    log.flush()
    procs, viewer = [], None
    try:
        if args.demo:  # waits for the files below and follows them while they are written
            viewer = subprocess.Popen([sys.executable, '-B', str(HERE / 'view.py'), str(out), args.distance,
                                       '--follow', '--port', str(args.port)])
        if use_tof:
            tof_out = open(tof_path, 'x', encoding='utf-8')
            tof = subprocess.Popen([str(TOF_STREAM), '--seconds', str(args.seconds + 60)],
                                   stdout=tof_out, stderr=log)
            procs.append(tof)
            print('ToF: loading firmware (~12 s)...', flush=True)
            deadline = time.monotonic() + 40
            while tof_path.stat().st_size == 0:
                if tof.poll() is not None or time.monotonic() > deadline:
                    raise RuntimeError(f'ToF did not start; see {log_path}')
                time.sleep(0.1)
        if use_radar:
            cmd = ['sudo', '-n', '/usr/bin/python3', '-B', str(RADAR_UART), args.radar_port, str(args.seconds)]
            if not args.no_static:
                cmd.append('--static')
            if args.radar_profile:
                cmd += ['--profile', str(args.radar_profile.resolve())]
            radar_out = open(radar_path, 'x', encoding='utf-8')
            radar = subprocess.Popen(cmd, stdout=radar_out, stderr=log)
            procs.append(radar)
        print(f'Recording {args.seconds:g} s at {args.distance} - stand still facing the sensors...', flush=True)
        if use_radar:
            code = radar.wait(timeout=args.seconds + 30)
            if code:
                raise RuntimeError(f'radar exited with {code}; see {log_path} '
                                   '(if it says "already streaming", press the IWRL6432 RESET button)')
        else:
            time.sleep(args.seconds)
    except KeyboardInterrupt:
        print('Interrupted.', flush=True)
    except (RuntimeError, OSError, subprocess.TimeoutExpired) as error:
        print(f'ERROR: {error}', file=sys.stderr)
    finally:
        for p in procs:
            if p.poll() is None:
                p.send_signal(signal.SIGINT)
        for p in procs:
            try:
                p.wait(timeout=10)
            except subprocess.TimeoutExpired:
                p.kill()
        log.close()
        if viewer:
            try:
                input('Recording done. Press Enter to close the live view...')
            except (EOFError, KeyboardInterrupt):
                pass
            viewer.send_signal(signal.SIGINT)
            try:
                viewer.wait(timeout=5)
            except subprocess.TimeoutExpired:
                viewer.kill()

    ok = True
    for name, p, used in (('ToF', tof_path, use_tof), ('radar', radar_path, use_radar)):
        if not used:
            continue
        lines = sum(1 for line in open(p, encoding='utf-8') if line.startswith('{')) if p.exists() else 0
        print(f'{name}: {lines} frames -> {p}')
        ok &= lines > 0
    print(f'log: {log_path}')
    return 0 if ok else 1


if __name__ == '__main__':
    os.chdir(HERE)
    raise SystemExit(main())
