"""Radar sources. The default feed leaves the existing UART owner in control."""
import importlib
import json
from pathlib import Path
import sys
from time import monotonic_ns
from urllib.error import URLError
from urllib.request import ProxyHandler, build_opener

from fusion import RadarFrame


def tracking_profile(config):
    root = Path(config['root']).resolve()
    default = 'radar-combined/data/desk-sdk-5.5.3.cfg'
    profile = (root / config.get('profile', default)).resolve()
    legacy = root / 'ti-people-tracking/profiles/desk-sdk-5.5.3.cfg'
    return root / default if profile == legacy and not profile.exists() else profile


def existing_parser(root):
    sys.path.insert(0, str(Path(root) / 'pymmw-iwrl6432' / 'source' / 'lib'))
    return importlib.import_module('iwrl6432_uart')


def track_records(tlvs, parser):
    for kind, payload in tlvs:
        if kind == parser.TARGET_LIST and len(payload) % parser.TRACK.size == 0:
            for record in parser.TRACK.iter_unpack(payload):
                yield record[:10]  # ID, XYZ, VXYZ, AXYZ; remaining values are tracker internals.


def capture_frames(root, path):
    parser = existing_parser(root)
    return [(number, tuple(track_records(tlvs, parser)))
            for _, number, _, tlvs in parser.decode_frames(Path(path).read_bytes())]


def play_capture(history, stop, root, path, period_ms):
    try:
        frames = capture_frames(root, path)
        if not frames:
            raise ValueError('No complete frames in UART recording')
        if not 0 < period_ms <= 1000:
            raise ValueError('Expected replay_period_ms in (0, 1000]')
        while not stop.is_set():
            for number, tracks in frames:
                history.publish(RadarFrame.from_records(number, monotonic_ns(), tracks), 'UART recording replay')
                if stop.wait(period_ms / 1000):
                    return
    except (OSError, ValueError, ImportError) as error:
        history.publish(status=f'Replay error: {error}', reset=True)


def read_http_frame(opener, port, timeout=0.4):
    url = f'http://127.0.0.1:{port}/api/frame'
    with opener.open(url, timeout=timeout) as response:
        return json.loads(response.read(2_000_001))


def radar_http_opener():
    return build_opener(ProxyHandler({}))


def poll_http(history, stop, port, poll_ms):
    # Explicit loopback and no proxy. The legacy feed has no monotonic timestamp.
    opener = radar_http_opener()
    previous_number = None
    previous_start = None
    last_change = None
    while not stop.is_set():
        started = monotonic_ns()
        try:
            payload = read_http_frame(opener, port)
            ended = monotonic_ns()
            if (payload.get('status') != 'receiving' or payload.get('source') != 'live' or
                    type(payload.get('frame')) is not int or not isinstance(payload.get('tracks'), list)):
                raise ValueError('live frames unavailable: ' + str(payload.get('detail') or payload.get('status')))
            number = payload['frame']
            if previous_number is None:
                last_change = ended
                history.publish(status='Waiting for next live radar frame', reset=True)
            elif number != previous_number:
                # Publication was between the previous poll start and this response.
                # A long poll break gives an unreliable observation time.
                if ended - previous_start <= 100_000_000:
                    frame = RadarFrame.from_records(number, (previous_start + ended)//2, payload['tracks'])
                    profile = payload.get('profile') or payload.get('mode')
                    status = 'Live radar HTTP (estimated publication time)'
                    history.publish(frame, f'{status} · {profile}' if profile else status)
                else:
                    history.publish(status='Radar polling gap; waiting for next frame', reset=True)
                last_change = ended
            elif ended - last_change > 600_000_000:
                history.publish(status='Radar frame stream stalled', reset=True)
            previous_number, previous_start = number, started
        except (URLError, OSError, ValueError, TypeError, AttributeError) as error:
            previous_number, previous_start, last_change = None, None, None
            history.publish(status=f'Radar HTTP unavailable: {error}', reset=True)
        if stop.wait(poll_ms / 1000):
            return
