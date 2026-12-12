"""Stream projected live radar frames to rpm_pipeline's private seqpacket socket."""
import argparse
from contextlib import contextmanager
import json
from pathlib import Path
import os
import select
import signal
import subprocess
import sys
from urllib.error import URLError


class Publisher:
    def __init__(self, calibration, timing, nominal_mount):
        self.calibration = calibration
        self.timing = timing
        self.nominal_mount = nominal_mount
        self.report_next_frame = True
        self.reset_sent = False

    def publish(self, frame=None, status=None, reset=False):
        if reset:
            if not self.reset_sent:
                os.write(1, b'null')
                print(f'[mmWave] {status}', file=sys.stderr, flush=True)
            self.report_next_frame = True
            self.reset_sent = True
        if frame is None:
            return
        tracks = []
        # An invalid identity can also make another track in the same box ambiguous.
        ids = {track.id for track in frame.tracks}
        usable = len(ids) == len(frame.tracks)
        for track in frame.tracks if usable else ():
            point = self.calibration.project(track)
            if point is None:
                continue
            row = dict(id=track.id, u=point['pixel'][0], v=point['pixel'][1],
                       camera_depth_m=point['camera_depth_m'])
            if point['speed_mps'] is not None:
                row.update(speed_mps=point['speed_mps'], camera_vx_mps=point['camera_velocity_mps'][0])
            tracks.append(row)
        packet = dict(observed_ns=frame.observed_ns + self.timing.offset_ns,
                      max_skew_ns=self.timing.max_skew_ns, width=self.calibration.width,
                      height=self.calibration.height, nominal_mount=self.nominal_mount, tracks=tracks)
        encoded = json.dumps(packet, separators=(',', ':'), allow_nan=False).encode()
        # Dropping a whole oversized observation avoids creating a false unique match.
        os.write(1, encoded if len(encoded) <= 65536 else b'null')
        if self.report_next_frame and len(encoded) <= 65536:
            print(f'[mmWave] live frame {frame.number} delivered, tracks={len(frame.tracks)}',
                  file=sys.stderr, flush=True)
            self.report_next_frame = False
        self.reset_sent = False


class ParentConnection:
    """Wake on parent exit, including when the HTTP source has never connected."""
    def __init__(self):
        self.stopping = False
        self.poller = select.poll()
        self.poller.register(1, select.POLLHUP | select.POLLERR)

    def stop(self, _signal, _frame):
        self.stopping = True

    def is_set(self):
        return self.stopping or bool(self.poller.poll(0))

    def wait(self, seconds):
        return self.stopping or bool(self.poller.poll(round(seconds * 1000)))


def start_receiver(settings):
    from radar import radar_http_opener, read_http_frame, tracking_profile

    port = settings['http_port']
    try:
        state = read_http_frame(radar_http_opener(), port)
    except URLError as error:
        if not isinstance(error.reason, ConnectionRefusedError):
            raise
    else:
        if not isinstance(state, dict) or state.get('source') != 'live':
            raise ValueError(f'port {port} already occupied by a non-live feed')
        print(f'[mmWave] reusing live service on port {port}', file=sys.stderr, flush=True)
        return None

    device = Path('/dev/ttyACM0')
    if not device.is_char_device():
        raise OSError(f'UART device missing: {device}')
    program = Path(settings['root']).resolve() / 'radar-combined/run.py'
    profile = tracking_profile(settings)
    if not program.is_file() or not profile.is_file():
        raise ValueError(f'missing receiver or tracking profile: {program}, {profile}')
    # The existing service runs its UART reader under sudo when the port requires it.
    check = ['fuser', '-s', str(device)]
    if not os.access(device, os.R_OK | os.W_OK):
        check = ['sudo', '-n', *check]
    owner = subprocess.run(check, capture_output=True, text=True, timeout=3, check=False)
    if owner.returncode == 0:
        raise OSError(f'UART in use: {device}')
    if owner.returncode != 1 or owner.stderr.strip():
        raise OSError(f'cannot check UART owner: {owner.stderr.strip()}')

    # radar-combined binds its HTTP port before it opens the exclusive UART.
    child = subprocess.Popen([sys.executable, '-B', str(program), '--port', str(device),
                              '--web-port', str(port), '--tracking-profile', str(profile)],
                             stdin=subprocess.DEVNULL, stdout=sys.stderr, start_new_session=True)
    print(f'[mmWave] starting receiver pid={child.pid}, {device} -> port {port}', file=sys.stderr, flush=True)
    return child


@contextmanager
def live_receiver(settings):
    child = None
    try:
        try:
            child = start_receiver(settings)
        except (OSError, ValueError, KeyError, subprocess.TimeoutExpired) as error:
            print(f'[mmWave] startup: {error}; continuing to poll', file=sys.stderr, flush=True)
        yield
    finally:
        if child is not None and child.poll() is None:
            child.send_signal(signal.SIGINT)
            try:
                child.wait(timeout=10)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('demo_dir', type=Path)
    parser.add_argument('config', type=Path)
    args = parser.parse_args()
    sys.path.insert(0, str(args.demo_dir.resolve()))
    from fusion import Calibration, RadarHistory
    from radar import poll_http

    cfg = json.loads(args.config.read_text())
    settings = cfg['radar']
    cal = Calibration(cfg['calibration'], cfg['camera']['width'], cfg['camera']['height'])
    nominal_mount = not cal.calibrated or cfg['calibration'].get('mounting_source') == 'nominal'
    if nominal_mount:
        print('[mmWave] matching with nominal mounting geometry', file=sys.stderr, flush=True)
    port, interval = settings['http_port'], settings['poll_ms']
    if not 1024 <= port <= 65535 or not 5 <= interval <= 100:
        raise ValueError('Invalid radar HTTP port or poll interval')
    timing = RadarHistory(settings['max_skew_ms'], settings['observation_offset_ms'])
    parent = ParentConnection()
    signal.signal(signal.SIGTERM, parent.stop)
    signal.signal(signal.SIGINT, parent.stop)
    with live_receiver(settings):
        poll_http(Publisher(cal, timing, nominal_mount), parent, port, interval)


if __name__ == '__main__':
    main()
