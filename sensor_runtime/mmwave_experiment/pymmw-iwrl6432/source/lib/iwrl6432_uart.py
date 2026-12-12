import argparse
from base64 import b64encode
import json
import math
from pathlib import Path
import signal
import struct
import sys
import time

import serial

TRACKING_PROFILE = Path(__file__).resolve().parents[1] / 'mss' / 'iwrl6432-tracking.cfg'
# TI MMWAVE-L-SDK compressed point-cloud TLV 301. Coordinates and Doppler are signed.
POINT_UNITS = struct.Struct('<4f2H')
POINT = struct.Struct('<4h2B')


MAGIC = bytes.fromhex('02 01 04 03 06 05 08 07')
PROMPT = b'mmwDemo:/>'
HEADER = struct.Struct('<8s8I')
TLV = struct.Struct('<II')
TRACK = struct.Struct('<I27f')
TARGET_LIST = 308
RANGE_AZIMUTH_TLVS = {304: "major", 305: "minor"}
HEATMAP_PERIOD_MS = 1000


def send_command(port, command):
    port.write((command + '\n').encode('ascii'))
    port.flush()
    reply = bytearray()
    until = time.monotonic() + 3.0
    while time.monotonic() < until and not reply.endswith(PROMPT):
        reply.extend(port.read(1))
    if not reply.endswith(PROMPT) or b'Done' not in reply:
        raise RuntimeError(f'{command}: {bytes(reply[:400])!r}')


def decode_frames(data):
    offset = 0
    while (start := data.find(MAGIC, offset)) >= 0 and start + HEADER.size <= len(data):
        _, version, length, _, frame, _, points, count, _ = HEADER.unpack_from(data, start)
        end = start + length
        if length < HEADER.size or end > len(data) or count > (length - HEADER.size) // TLV.size:
            offset = start + len(MAGIC)
            continue
        cursor = start + HEADER.size
        tlvs = []
        for _ in range(count):
            if cursor + TLV.size > end:
                break
            kind, size = TLV.unpack_from(data, cursor)
            cursor += TLV.size
            if cursor + size > end:
                break
            tlvs.append((kind, data[cursor:cursor + size]))
            cursor += size
        if len(tlvs) == count:
            yield version, frame, points, tlvs
            offset = end
        else:
            offset = start + len(MAGIC)


class FrameStream:
    def __init__(self):
        self.buffer = bytearray()

    def feed(self, chunk):
        self.buffer.extend(chunk)
        while True:
            start = self.buffer.find(MAGIC)
            if start < 0:
                del self.buffer[:-len(MAGIC) + 1]
                return
            del self.buffer[:start]
            if len(self.buffer) < HEADER.size:
                return
            length = HEADER.unpack_from(self.buffer)[2]
            if not HEADER.size <= length <= 65536:
                del self.buffer[:len(MAGIC)]
                continue
            if len(self.buffer) < length:
                return
            packets = list(decode_frames(bytes(self.buffer[:length])))
            if not packets:
                del self.buffer[:len(MAGIC)]
                continue
            del self.buffer[:length]
            for version, frame, point_count, tlvs in packets:
                decoded = plot_data(frame, tlvs)
                decoded['uart'] = {
                    'version': '.'.join(map(str, version.to_bytes(4, 'big'))),
                    'bytes': length,
                    'header_points': point_count,
                    'tlvs': [kind for kind, _ in tlvs],
                }
                yield decoded


def plot_data(frame, tlvs):
    points = {}
    point_counts = (0, 0)
    tracks = []
    heatmaps = {}
    for kind, payload in tlvs:
        if kind == 301:
            if len(payload) < POINT_UNITS.size or (len(payload) - POINT_UNITS.size) % POINT.size:
                continue
            xyz, doppler, snr, noise, major, minor = POINT_UNITS.unpack_from(payload)
            if major + minor != (len(payload) - POINT_UNITS.size) // POINT.size:
                continue
            if xyz <= 0 or not all(math.isfinite(unit) and unit >= 0 for unit in (xyz, doppler, snr, noise)):
                continue
            point_counts = (major, minor)
            for index, (x, y, z, v, s, n) in enumerate(POINT.iter_unpack(payload[POINT_UNITS.size:])):
                points[index] = {'x': x * xyz, 'y': y * xyz, 'z': z * xyz,
                                 'v': v * doppler, 'snr_db': s * snr, 'noise_db': n * noise}
        if kind == TARGET_LIST and not len(payload) % TRACK.size:
            for tid, x, y, z, vx, vy, vz, *_ in TRACK.iter_unpack(payload):
                if all(math.isfinite(value) for value in (x, y, z, vx, vy, vz)):
                    tracks.append([tid, x, y, z, vx, vy, vz])
        mode = RANGE_AZIMUTH_TLVS.get(kind)
        if mode and payload and len(payload) % 4 == 0:
            heatmaps[mode] = b64encode(payload).decode('ascii')
    return {'frame': frame, 'detected_points': points, 'point_counts': point_counts,
            'tracks': tracks, 'range_azimuth': heatmaps}


def profile_commands(profile=None):
    path = TRACKING_PROFILE if profile is None else Path(profile)
    commands = (line.split() for line in path.read_text().splitlines())
    return [fields for fields in commands if fields and not fields[0].startswith(('%', '#'))]


def stream_uart(device, seconds, heatmap=False, *, static_returns=False, profile=None):
    commands = []
    for fields in profile_commands(profile):
        name = fields[0]
        if name == 'sensorStop':
            continue
        if heatmap:
            if name == 'guiMonitor':
                fields[4] = '1'  # Major-motion range–azimuth matrix.
            elif name == 'frameCfg':
                # One uncompressed matrix takes about 0.72 s at 115200 baud.
                fields[5] = str(HEATMAP_PERIOD_MS)
            elif name == 'trackingCfg':
                fields[7] = str(HEATMAP_PERIOD_MS)
        if name == 'clutterRemoval' and static_returns:
            fields[1] = '0'  # Preserve zero-Doppler returns as documented by TI.
        if name == 'frameCfg' and seconds:
            fields[6] = str(math.ceil((seconds + 0.5) * 1000 / float(fields[5])))
        commands.append(' '.join(fields))
    decoder = FrameStream()
    with serial.Serial(device, 115200, timeout=0.12, write_timeout=1, exclusive=True) as port:
        port.reset_input_buffer()
        if MAGIC in b''.join(port.read(4096) for _ in range(10)):
            raise RuntimeError('The radar is already streaming. Stop the other capture first.')
        port.reset_input_buffer()
        started = False
        try:
            for command in commands:
                if command.startswith('sensorStart '):
                    started = True
                send_command(port, command)
            start = time.monotonic()
            last_frame = start
            while not seconds or time.monotonic() < start + seconds:
                chunk = port.read(port.in_waiting or 1)
                for frame in decoder.feed(chunk):
                    last_frame = time.monotonic()
                    print(json.dumps(frame), flush=True)
                if time.monotonic() - last_frame > 5:
                    raise RuntimeError('No complete radar frames in the last five seconds.')
        finally:
            if started:
                try:
                    port.write(b'\n')
                    port.read(512)
                    send_command(port, 'sensorStop 0')
                    print('IWRL6432 stopped.', file=sys.stderr, flush=True)
                except RuntimeError as error:
                    print(f'IWRL6432 stop not acknowledged: {error}', file=sys.stderr, flush=True)


def interrupt(_signum, _frame):
    raise KeyboardInterrupt


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Read IWRL6432 frames as JSON lines.')
    parser.add_argument('device')
    parser.add_argument('seconds', type=float)
    parser.add_argument('--heatmap', action='store_true')
    parser.add_argument('--static', action='store_true')
    parser.add_argument('--profile', type=Path, help='Use an alternate sensor cfg for this process')
    args = parser.parse_args()
    signal.signal(signal.SIGTERM, interrupt)
    try:
        stream_uart(args.device, args.seconds, heatmap=args.heatmap,
                    static_returns=args.static, profile=args.profile)
    except (KeyboardInterrupt, BrokenPipeError):
        pass
    except (RuntimeError, OSError) as error:
        print(error, file=sys.stderr)
        raise SystemExit(1)
