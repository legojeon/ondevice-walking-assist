"""Shared UART and HTTP support for the radar viewer."""

from http.server import BaseHTTPRequestHandler
import json
import os
from pathlib import Path
import subprocess
import sys
from threading import Event, Thread

from radar_zone import StaticZone, point_range

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PYMMW = ROOT / 'pymmw-iwrl6432' / 'source'
sys.path.insert(0, str(PYMMW))
from lib.iwrl6432_uart import FrameStream, profile_commands
CAPTURES = {
    'tracking': HERE / 'data' / 'motion-uart.bin',
    'obstacle': HERE / 'data' / 'static-uart.bin',
}


def tracking_bounds(profile=None):
    for name, *values in profile_commands(profile):
        if name == 'boundaryBox' and len(values) == 6:
            bounds = [float(value) for value in values]
            return {axis: bounds[index:index + 2] for axis, index in zip('xyz', (0, 2, 4))}
    return None


class RadarFeed:
    def __init__(self, args):
        self.args = args
        self.stop_event = Event()
        self.process = None
        self.profile = getattr(args, 'profile', None)
        self.zone = StaticZone() if args.mode == 'obstacle' else None
        self.base = {'mode': args.mode, 'source': 'replay' if args.replay else 'live',
                     'bounds': self.zone.bounds if self.zone else tracking_bounds(self.profile)}
        if self.profile is not None:
            self.base['profile'] = self.profile.name
        self.publish(status='waiting')

    def publish(self, **values):
        self.snapshot = json.dumps({**self.base, **values}, separators=(',', ':')).encode()

    def start(self):
        if not self.args.replay:
            python = [sys.executable] if os.access(self.args.port, os.R_OK | os.W_OK) else [
                'sudo', '-n', '/usr/bin/python3',
            ]
            command = [*python, '-B', str(PYMMW / 'lib' / 'iwrl6432_uart.py'), self.args.port, '0']
            if self.zone:
                command.append('--static')
            if self.profile is not None:
                command.extend(['--profile', str(self.profile)])
            self.process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                            text=True, start_new_session=True)
        self.thread = Thread(target=self.run, daemon=True)
        self.thread.start()

    def processing(self, frame):
        points = list(frame['detected_points'].values())
        zone = None
        if self.zone:
            returns = self.zone.update(frame['frame'], points)
            nearest = min(returns, key=point_range, default=None)
            zone = {'occupied': self.zone.occupied,
                    'returns': returns, 'nearest_range_m': point_range(nearest) if nearest else None}
        metadata = {'uart_tlvs': frame['uart']['tlvs']} if self.profile is not None else {}
        self.publish(status='receiving', frame=frame['frame'], uart=frame['uart']['version'],
                     points=points, tracks=frame['tracks'], zone=zone, **metadata)

    def run(self):
        try:
            if self.process:
                for line in self.process.stdout:
                    self.processing(json.loads(line))
                detail = self.process.stderr.read().strip()
                exit_code = self.process.wait()
                if not self.stop_event.is_set():
                    self.publish(status='error', detail=detail[-900:] or f'UART reader exited ({exit_code}).')
                return

            frames = tuple(FrameStream().feed(CAPTURES[self.args.mode].read_bytes()))
            if not frames:
                raise ValueError('No complete frames in the capture.')
            while not self.stop_event.is_set():
                for frame in frames:
                    self.processing(frame)
                    if self.stop_event.wait(0.25):
                        return
        except (OSError, ValueError) as error:
            self.publish(status='error', detail=str(error))

    def close(self):
        self.stop_event.set()
        if self.process and self.process.poll() is None:
            self.process.terminate()
            try:
                self.process.wait(timeout=6)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait()
        self.thread.join(timeout=1)


def make_handler(feed, page):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path == '/':
                body, content_type = page, 'text/html; charset=utf-8'
            elif self.path == '/api/frame':
                body, content_type = feed.snapshot, 'application/json; charset=utf-8'
            else:
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header('Content-Type', content_type)
            self.send_header('Content-Length', str(len(body)))
            self.send_header('Cache-Control', 'no-store')
            self.end_headers()
            try:
                self.wfile.write(body)
            except (BrokenPipeError, ConnectionResetError):
                pass

        def log_message(self, *_args):
            pass

    return Handler
