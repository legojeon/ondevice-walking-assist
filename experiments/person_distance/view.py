"""Live browser view of ToF + mmWave person detection, during recording or as a replay.

    python3 -B view.py data/20261206 2.4             # replay a recording (loops)
    python3 -B view.py data/20261206 2.4 --follow    # follow files while record.py writes them
    (record.py --demo starts the --follow mode for you)

PC: ssh -N -L 8992:127.0.0.1:8992 ubuntu@BOARD_IP  ->  http://127.0.0.1:8992/
The person selection is the same as analyze.py (same defaults and radar options, e.g. --y-max 4.0).
"""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from math import hypot, sqrt
import argparse
import json
from pathlib import Path
import sys
import threading
import time

HERE = Path(__file__).resolve().parent
SUB = Path(__file__).resolve().parents[2]  # 제출본 맨 위 폴더 (센서 코드는 sensor_runtime/)
sys.path.insert(0, str(SUB / 'sensor_runtime' / 'tof_experiment'))
sys.path.insert(0, str(HERE))
import radar_person as radar  # noqa: E402
from tof_zone import PersonSelector, ZoneFilter, background_model, percentile, read_frames as tof_frames  # noqa: E402

HISTORY_S = 60


def follow_lines(path, follow, stop):
    """JSON frames from a file; with follow, wait for the file and for new lines like tail -f."""
    while follow and not path.exists():
        if stop.wait(0.1):
            return
    with open(path, encoding='utf-8') as f:
        part = ''
        while not stop.is_set():
            part += f.readline()
            if not part.endswith('\n'):
                if not follow:
                    return
                stop.wait(0.05)
                continue
            line, part = part.strip(), ''
            if line.startswith('{'):
                try:
                    yield json.loads(line)
                except json.JSONDecodeError:
                    pass


class Track:
    """Per-sensor running numbers since the start (or the last replay loop)."""

    def __init__(self):
        self.frames, self.dists, self.history, self.last = 0, [], [], None

    def add(self, t, dist, frame):
        self.frames += 1
        if dist is not None:
            self.dists.append(dist)
        self.history.append((round(t, 3), None if dist is None else round(dist, 4)))
        while self.history and self.history[0][0] < t - HISTORY_S:
            self.history.pop(0)
        self.last = frame

    def summary(self, truth):
        d, n = self.dists, len(self.dists)
        out = {'frames': self.frames, 'detected': n, 'last': self.last, 'history': self.history}
        if n:
            mean = sum(d) / n
            out.update(mean=mean, sd=sqrt(sum((x - mean) ** 2 for x in d) / (n - 1)) if n > 1 else 0.0)
            if truth:
                out.update(bias=mean - truth, rmse=sqrt(sum((x - truth) ** 2 for x in d) / n))
        return out


class Viewer:
    def __init__(self, args, corridor, clutter, selector):
        self.args, self.corridor, self.clutter, self.selector = args, corridor, clutter, selector
        self.zfilter = ZoneFilter()
        self.lock = threading.Lock()
        self.reset()

    def reset(self):
        with self.lock:
            self.t0 = time.monotonic()
            self.tracks = {'radar': Track(), 'tof': Track()}

    def radar_frame(self, frame):
        pts = []
        fg = []
        inside = {id(p) for p in self.corridor.points(frame)}
        for p in frame['detected_points'].values():
            kind = 0 if id(p) not in inside else 1 if self.clutter and self.clutter.is_clutter(p) else 2
            pts.append([round(p['x'], 3), round(p['y'], 3), round(p['snr_db'], 1), kind])
            if kind == 2:
                fg.append(p)
        group = {id(p) for p in radar.person_cluster(fg, self.args.cluster_m, self.args.min_points)}
        for p, row in zip(frame['detected_points'].values(), pts):
            if id(p) in group:
                row[3] = 3
        dist = percentile([hypot(r[0], r[1]) for r in pts if r[3] == 3], 50) if group else None
        tracks = [[t[0], round(t[1], 3), round(t[2], 3)] for t in frame.get('tracks', [])]
        return dist, {'frame': frame['frame'], 'points': pts, 'tracks': tracks, 'dist': dist}

    def tof_frame(self, frame):
        valid = {i: d for i in range(64) if (d := self.zfilter.distance(frame, i)) is not None}
        fg = self.selector.foreground(valid)
        person = self.selector(frame, valid)
        dist = percentile(list(person.values()), 50) if person else None
        # zone state: 0 invalid, 1 background, 2 foreground, 3 person
        state = [3 if i in person else 2 if i in fg else 1 if i in valid else 0 for i in range(64)]
        mm = [frame['distance_mm'][i] if frame['nb_target'][i] > 0 else 0 for i in range(64)]
        return dist, {'frame': frame['frame'], 'mm': mm, 'status': frame['status'], 'state': state, 'dist': dist}

    def run(self, name, path, stop, barrier):
        handle = self.radar_frame if name == 'radar' else self.tof_frame
        while not stop.is_set():
            prev = None
            for frame in follow_lines(path, self.args.follow, stop):
                if not self.args.follow:  # replay at the recorded pace
                    if name == 'radar':
                        dt = 0.25 * (frame['frame'] - prev) if prev is not None else 0
                        prev = frame['frame']
                    else:
                        dt = (frame['t_meas_ns'] - prev) / 1e9 if prev is not None else 0
                        prev = frame['t_meas_ns']
                    if stop.wait(min(max(dt, 0), 1) / self.args.speed):
                        return
                dist, info = handle(frame)
                with self.lock:
                    self.tracks[name].add(time.monotonic() - self.t0, dist, info)
            if self.args.follow:
                return
            try:
                barrier.wait()  # replay: restart both sensors together
            except threading.BrokenBarrierError:
                return

    def state(self):
        truth = self.args.truth
        with self.lock:
            return {'truth': truth, 'tag': self.args.tag, 'follow': self.args.follow,
                    'corridor': vars(self.corridor),
                    'clutter': {'cell_m': self.clutter.cell_m, 'cells': sorted(self.clutter.cells)} if self.clutter else None,
                    **{k: t.summary(truth) for k, t in self.tracks.items()}}


def serve(viewer, port):
    page = (HERE / 'view.html').read_bytes()

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.headers.get('Host', '').split(':')[0] not in ('localhost', '127.0.0.1'):
                return self.send_error(403)
            if self.path == '/':
                body, kind = page, 'text/html; charset=utf-8'
            elif self.path == '/state':
                body, kind = json.dumps(viewer.state(), separators=(',', ':')).encode(), 'application/json'
            else:
                return self.send_error(404)
            self.send_response(200)
            self.send_header('Content-Type', kind)
            self.send_header('Content-Length', str(len(body)))
            self.send_header('Cache-Control', 'no-store')
            self.end_headers()
            try:
                self.wfile.write(body)
            except (BrokenPipeError, ConnectionResetError):
                pass

        def log_message(self, *_):
            pass

    return ThreadingHTTPServer(('127.0.0.1', port), Handler)


def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument('session', type=Path, help='data/<session> folder')
    cli.add_argument('distance', help="True distance in metres, or 'background'")
    cli.add_argument('--follow', action='store_true', help='Follow files being recorded (record.py --demo)')
    cli.add_argument('--port', type=int, default=8992)
    cli.add_argument('--speed', type=float, default=1.0, help='Replay speed')
    radar.add_args(cli)
    args = cli.parse_args()
    if args.distance == 'background':
        args.tag, args.truth = 'background', None
    else:
        try:
            args.truth = float(args.distance)
        except ValueError:
            cli.error("distance must be a number in metres or 'background'")
        args.tag = f'{args.truth:.3f}m'
    if not args.speed > 0:
        cli.error('--speed must be positive')
    paths = {'radar': args.session / f'radar_{args.tag}.jsonl', 'tof': args.session / f'tof_{args.tag}.jsonl'}
    if not args.follow:
        paths = {k: p for k, p in paths.items() if p.exists()}
        if not paths:
            cli.error(f'no tof_{args.tag}.jsonl / radar_{args.tag}.jsonl in {args.session}')

    # empty-room references, as in analyze.py (not used when viewing the background itself)
    radar_bg, tof_bg = args.session / 'radar_background.jsonl', args.session / 'tof_background.jsonl'
    use_bg = args.tag != 'background'
    if args.background is None and use_bg and radar_bg.exists():
        args.background = str(radar_bg)
    corridor, clutter = radar.build(cli, args)
    tof_model = background_model(tof_frames(tof_bg), ZoneFilter()) if use_bg and tof_bg.exists() else None
    viewer = Viewer(args, corridor, clutter, PersonSelector(tof_model))

    stop = threading.Event()
    barrier = threading.Barrier(len(paths), action=viewer.reset)
    threads = [threading.Thread(target=viewer.run, args=(k, p, stop, barrier), daemon=True) for k, p in paths.items()]
    try:
        server = serve(viewer, args.port)
    except OSError as error:
        cli.exit(1, f'port {args.port}: {error}\n')
    for t in threads:
        t.start()
    print(f'[view] http://127.0.0.1:{args.port}/  ({"following" if args.follow else "replaying"} {args.tag}; '
          f'PC: ssh -N -L {args.port}:127.0.0.1:{args.port} ubuntu@BOARD_IP)', file=sys.stderr, flush=True)
    try:
        server.serve_forever(poll_interval=0.2)
    except KeyboardInterrupt:
        pass
    finally:
        stop.set()
        barrier.abort()
        server.server_close()


if __name__ == '__main__':
    main()
