#!/usr/bin/env python3
"""Run the Rubik Pi camera–radar demo and its loopback viewer."""
import argparse
from base64 import b64encode
from contextlib import closing, contextmanager, nullcontext
import fcntl
from glob import glob
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import select
import signal
import stat
import struct
import subprocess
import sys
from tempfile import TemporaryFile
from threading import Event, Thread
from time import monotonic, monotonic_ns, time
from urllib.error import URLError

import cv2
import numpy as np

from fusion import Calibration, RadarFrame, RadarHistory, associate
from radar import play_capture, poll_http, radar_http_opener, read_http_frame, tracking_profile

HERE = Path(__file__).resolve().parent
CAMERA_DEVICES = ('/dev/video0', '/dev/video1', '/dev/media*', '/dev/v4l-subdev*')
NPU_DEVICES = ('/dev/fastrpc*cdsp*', '/dev/adsprpc-smd-secure', '/dev/adsprpc-smd')
VISION_BINARIES = {'rpm_pipeline', 'fusion_camera', 'camera_probe', 'qnn_probe'}


def device_access():
    return {
        pattern: sorted(glob(pattern)) for pattern in (*CAMERA_DEVICES, *NPU_DEVICES, '/dev/ttyACM*', '/dev/ttyUSB*')
    }


def process_roles(argv):
    if not argv:
        return False, False
    executable = Path(argv[0]).name
    if executable in VISION_BINARIES:
        return True, False
    if executable.startswith('gst-launch'):
        return any('qtiqmmfsrc' in arg for arg in argv[1:]), False
    if not (executable.startswith('python') or executable in ('bash', 'dash', 'sh')):
        return False, False
    for arg in argv[1:]:
        if arg.startswith('-'):
            if arg in ('-c', '-m') or 'c' in arg.lstrip('-') and not arg.startswith('--'):
                return False, False
            continue
        script = Path(arg)
        if executable.startswith('python'):
            camera = script.name.startswith('tof_camera_overlay') or (
                script.name == 'run.py' and script.parent.name == 'visual-assist-realtime')
            return camera, script.name in ('iwrl6432_uart.py', 'radar_uart.py')
        return script.name == 'run_board.sh' and 'visual-assist-realtime' in script.parts, False
    return False, False


def preflight(hardware, uart):
    devices = device_access()
    if hardware and not devices['/dev/video0']:
        raise RuntimeError('Camera node /dev/video0 is not visible. Use the Rubik Pi host shell.')
    paths = [path for key in (*CAMERA_DEVICES, *NPU_DEVICES) for path in devices[key]] if hardware else []
    if uart:
        if not Path(uart).is_char_device() or not os.access(uart, os.R_OK | os.W_OK):
            raise RuntimeError(f'UART unavailable to this user: {uart}. Use the existing radar HTTP service.')
        paths.append(uart)

    users = set()
    if paths:
        result = subprocess.run(['fuser', *paths], text=True, capture_output=True, check=False)
        if result.returncode not in (0, 1):
            raise RuntimeError(f'Cannot check device owners: {result.stderr.strip()}')
        users.update(int(pid) for pid in result.stdout.split() if pid.isdecimal())
    conflicts = {}
    for proc in Path('/proc').iterdir():
        if not proc.name.isdecimal() or int(proc.name) in (os.getpid(), os.getppid()):
            continue
        try:
            name = (proc / 'comm').read_text().strip()
            args = (proc / 'cmdline').read_bytes().rstrip(b'\0').decode(errors='replace')
        except OSError:
            continue
        if not args:
            continue
        pid = int(proc.name)
        # The Qualcomm camera service is part of the expected camera stack.
        camera_service = name in ('cam-server', 'qmmf-server') and pid in users
        vision_client, radar_client = process_roles(args.split('\0'))
        if ((pid in users and not camera_service) or
                (hardware and vision_client) or (uart and radar_client)):
            conflicts[pid] = name
    if users - set(conflicts):
        for pid in users - set(conflicts):
            try:
                name = Path(f'/proc/{pid}/comm').read_text().strip()
            except (FileNotFoundError, ProcessLookupError):
                continue
            except OSError:
                name = 'unknown'
            if name not in ('cam-server', 'qmmf-server'):
                conflicts[pid] = name
    if conflicts:
        raise RuntimeError('Stop the conflicting camera/NPU/UART client first: ' +
                           ', '.join(f'{pid} ({name})' for pid, name in sorted(conflicts.items())))
    return devices


@contextmanager
def exclusive_demo(enabled):
    if not enabled:
        yield
        return
    path = Path(f'/tmp/rubik-radar-camera-fusion-{os.getuid()}.lock')
    flags = os.O_WRONLY | os.O_CREAT | os.O_NOFOLLOW | os.O_CLOEXEC
    fd = os.open(path, flags, 0o600)
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid():
            raise RuntimeError(f'Invalid lock file: {path}')
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise RuntimeError('Another live fusion demo is active') from error
        yield
    finally:
        os.close(fd)


class Viewer(ThreadingHTTPServer):
    def __init__(self, port):
        self.page = (HERE / 'viewer.html').read_bytes()
        self.frame = b'{"state":"waiting"}'
        super().__init__(('127.0.0.1', port), Handler)


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/':
            body, content_type = self.server.page, 'text/html; charset=utf-8'
        elif self.path == '/api/frame':
            body, content_type = self.server.frame, 'application/json'
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header('Content-Type', content_type)
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def log_message(self, *_):
        pass


def end_child(child, grace=7, shutdown_signal=signal.SIGTERM):
    if child.poll() is None:
        child.send_signal(shutdown_signal)
        try:
            child.wait(timeout=grace)
        except subprocess.TimeoutExpired:
            print(f'Worker {child.pid} did not exit on SIGTERM; stopping it', file=sys.stderr)
            child.kill()
            child.wait()


def ensure_worker(explicit):
    if explicit is not None:
        worker = explicit.resolve()
        if not worker.is_file() or not os.access(worker, os.X_OK):
            raise RuntimeError(f'Camera worker is not executable: {worker}')
        return worker
    build = HERE / 'build'
    worker = build / 'fusion_camera'
    if (worker.is_file() and os.access(worker, os.X_OK) and
            all((HERE / name).stat().st_mtime <= worker.stat().st_mtime
                for name in ('CMakeLists.txt', 'camera.cpp'))):
        return worker
    subprocess.run(['cmake', '-S', str(HERE), '-B', str(build), '-DCMAKE_BUILD_TYPE=Release'], check=True)
    subprocess.run(['cmake', '--build', str(build), '-j', '3'], check=True)
    return worker


def start_legacy_radar(root, port, profile, log):
    try:
        read_http_frame(radar_http_opener(), port)
        return None  # An existing HTTP server owns its lifecycle.
    except URLError as error:
        if not isinstance(error.reason, ConnectionRefusedError):
            raise RuntimeError(f'Cannot reach the radar HTTP endpoint: {error.reason}') from error

    device = Path('/dev/ttyACM0')
    if not device.is_char_device():
        raise RuntimeError(f'Radar UART is missing: {device}')
    if not profile.is_file():
        raise RuntimeError(f'People-tracking radar profile not found: {profile}')
    fuser = ['fuser']
    if not os.access(device, os.R_OK | os.W_OK):
        reader = Path(root) / 'pymmw-iwrl6432' / 'source' / 'lib' / 'iwrl6432_uart.py'
        permission = subprocess.run(
            ['sudo', '-n', '-l', '/usr/bin/python3', '-B', str(reader), str(device), '0',
             '--profile', str(profile)],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
        if permission.returncode != 0:
            print('The existing radar server needs sudo for its UART reader.', flush=True)
            if not sys.stdin.isatty() or subprocess.run(['sudo', '-v'], check=False).returncode != 0:
                raise RuntimeError('UART reader requires sudo authentication in the host terminal')
        fuser = ['sudo', '-n', *fuser]
    result = subprocess.run([*fuser, '-s', str(device)], stderr=subprocess.PIPE, text=True, check=False)
    if result.returncode == 0:
        raise RuntimeError(f'UART is occupied: {device}. Use the current reader or stop it first.')
    if result.returncode != 1 or result.stderr:
        detail = result.stderr.strip() or f'fuser exit {result.returncode}'
        raise RuntimeError(f'Could not check the UART owner: {detail}')
    program = Path(root) / 'radar-combined' / 'run.py'
    if not program.is_file():
        raise RuntimeError(f'Radar server was not found: {program}')
    return subprocess.Popen([sys.executable, '-B', str(program), '--port', str(device),
                             '--web-port', str(port), '--tracking-profile', str(profile)],
                            stdout=log, stderr=subprocess.STDOUT, start_new_session=True)


@contextmanager
def legacy_radar(root, port, profile):
    with TemporaryFile() as log:
        try:
            child = start_legacy_radar(root, port, profile, log)
        except (OSError, RuntimeError, ValueError) as error:
            print(f'Radar startup: {error}', file=sys.stderr, flush=True)
            child = None
        try:
            yield
        finally:
            if child is not None:
                end_child(child, grace=9, shutdown_signal=signal.SIGINT)
                log.seek(max(0, log.seek(0, os.SEEK_END) - 4096))
                if output := log.read().decode(errors='replace').strip():
                    print('Radar server log\n' + output, file=sys.stderr, flush=True)


def wait_for_live_radar(port, stop):
    opener = radar_http_opener()
    deadline = monotonic() + 10
    detail = 'no response'
    while not stop.is_set() and monotonic() < deadline:
        try:
            value = read_http_frame(opener, port)
            detail = str(value.get('detail') or value.get('status'))
            if value.get('source') == 'live' and value.get('status') == 'receiving':
                return
            if value.get('source') == 'replay' or value.get('status') == 'error':
                break
        except (OSError, ValueError, AttributeError):
            pass
        stop.wait(.25)
    if not stop.is_set():
        raise RuntimeError(f'Live radar feed unavailable: {detail}')


def report_camera_journal(started_at):
    command = ['journalctl', '-b', '-k', '--since', f'@{int(started_at)}', '--no-pager',
               '-g', 'No free ctx in free list node cam-lrme']
    try:
        result = subprocess.run(command, text=True, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                timeout=2, check=False)
    except (OSError, subprocess.TimeoutExpired):
        return
    lines = result.stdout.strip().splitlines()
    if result.returncode == 0 and lines:
        print('Camera kernel error: ' + lines[-1], file=sys.stderr, flush=True)
        print('All camera LRME contexts are occupied. Check host camera users and reboot the '
              'Rubik Pi before retrying if the contexts remain exhausted.', file=sys.stderr, flush=True)


def read_exact(pipe, count, stop, deadline):
    result = bytearray()
    while len(result) < count:
        if stop.is_set():
            return None
        if monotonic() >= deadline:
            raise TimeoutError('Timed out waiting for a complete camera/YOLOX frame')
        if not select.select([pipe], [], [], 0.15)[0]:
            continue
        chunk = os.read(pipe, count - len(result))
        if not chunk:
            raise EOFError('Camera worker closed its frame stream; see its stderr')
        result.extend(chunk)
    return result


def live_frames(config_path, worker, stop, width, height):
    started_at = time()
    reader, writer = os.pipe()
    try:
        try:
            child = subprocess.Popen([str(worker), str(config_path), str(writer)],
                                     pass_fds=(writer,), start_new_session=True)
        finally:
            os.close(writer)
        try:
            first = True
            while not stop.is_set():
                deadline = monotonic() + (17 if first else 6)
                prefix = read_exact(reader, 4, stop, deadline)
                if prefix is None:
                    return
                length, = struct.unpack('>I', prefix)
                if not 0 < length <= 64 * 1024:
                    raise RuntimeError('Invalid camera frame header size')
                head = read_exact(reader, length, stop, deadline)
                if head is None:
                    return
                meta = json.loads(head)
                if (meta['width'], meta['height']) != (width, height):
                    raise RuntimeError('Worker frame dimensions changed')
                pixels = read_exact(reader, width * height * 3 // 2, stop, deadline)
                if pixels is None:
                    return
                nv12 = np.frombuffer(pixels, np.uint8).reshape(height * 3 // 2, width)
                first = False
                yield meta, cv2.cvtColor(nv12, cv2.COLOR_YUV2BGR_NV12)
        except (EOFError, TimeoutError):
            report_camera_journal(started_at)
            raise
        finally:
            end_child(child)
    finally:
        os.close(reader)


def synthetic_frames(stop, width, height, fps, history, mock_radar):
    image = np.full((height, width, 3), (37, 28, 23), dtype=np.uint8)
    for y in range(max(1, height // 8), height, max(1, height // 8)):
        cv2.line(image, (0, y), (width, y), (58, 43, 35), 1)
    boxes = [
        [width * 0.34, height * 0.20, width * 0.61, height * 0.86],
        [width * 0.45, height * 0.22, width * 0.72, height * 0.83],
        [width * 0.73, height * 0.29, width * 0.88, height * 0.80],
    ]
    # Make two sample trajectories whose projections exercise distinct matches.
    tracks = [[17, 0, 4, 0, 0.35, 0, 0, 0.1, 0, 0],
              [32, 1.65, 4, 0, 0, -0.4, 0, 0, 0, 0]]
    dets = [dict(class_id=0, label='person', score=0.9-i*0.04, box=box) for i, box in enumerate(boxes)]
    number = 0
    start = monotonic()
    while not stop.is_set():
        now = monotonic_ns()
        if mock_radar and number % max(1, round(fps / 4)) == 0:
            history.publish(RadarFrame.from_records(number, now, tracks), 'Synthetic radar')
        yield dict(frame_id=number, width=width, height=height, capture_ns=now,
                   dequeue_ns=now, qnn_ms=None, detections=dets), image
        number += 1
        stop.wait(max(0, start + number / fps - monotonic()))


def uart_context(history, stop, root, device, profile):
    child = subprocess.Popen([sys.executable, '-B', str(HERE / 'uart_source.py'), root, device, str(profile)],
                             stdout=subprocess.PIPE, start_new_session=True)

    def consume():
        try:
            for line in child.stdout:
                if stop.is_set():
                    break
                frame = json.loads(line)
                sample = RadarFrame.from_records(frame['frame'], frame['observed_ns'], frame['tracks'])
                history.publish(sample, 'Live UART (host receive time)')
            if not stop.is_set():
                history.publish(status=f'UART reader exited ({child.poll()}); see stderr', reset=True)
        except (OSError, ValueError, TypeError, KeyError) as error:
            history.publish(status=f'UART error: {error}', reset=True)

    return child, Thread(target=consume, name='radar', daemon=True)


def run(args):
    config_path = args.config.resolve()
    cfg = json.loads(config_path.read_text())
    camera, radar_cfg, viewer_cfg = (cfg[k] for k in ('camera', 'radar', 'viewer'))
    width, height, fps = (camera[k] for k in ('width', 'height', 'fps'))
    if not (2 <= width <= 4096 and 2 <= height <= 2160 and width % 2 == height % 2 == 0 and 1 <= fps <= 60):
        raise ValueError('Invalid NV12 dimensions or camera FPS')
    calibration = Calibration(cfg['calibration'], width, height)
    source_port = radar_cfg['http_port']
    poll_ms = radar_cfg['poll_ms']
    port = args.port or viewer_cfg['port']
    quality = viewer_cfg['jpeg_quality']
    if not 1024 <= port <= 65535 or not 1024 <= source_port <= 65535 or not 5 <= poll_ms <= 100 or not 1 <= quality <= 100:
        raise ValueError('Invalid HTTP port, radar poll interval, or JPEG quality')
    use_http_radar = not (args.synthetic or args.camera_only or args.radar_capture or args.uart)
    if use_http_radar and port == source_port:
        raise ValueError('Radar and viewer ports must differ')
    stop = Event()
    for signum in (signal.SIGINT, signal.SIGTERM):
        signal.signal(signum, lambda *_: stop.set())
    with exclusive_demo(not args.synthetic or args.uart), Viewer(port) as viewer:
        preflight(not args.synthetic, args.uart)
        worker = None if args.synthetic else ensure_worker(args.worker)
        source = (legacy_radar(radar_cfg['root'], source_port, tracking_profile(radar_cfg))
                  if use_http_radar else nullcontext())
        with source:
            if args.check_live:
                wait_for_live_radar(source_port, stop)
            frame_limits = (112, 42) if args.check_live else (args.frames,)
            for index, limit in enumerate(frame_limits, start=1):
                if stop.is_set():
                    break
                if args.check_live:
                    print(f'Live run {index} of 2. Checking camera, YOLOX and radar.', flush=True)
                serve(args, cfg, calibration, viewer, worker, stop, limit, use_http_radar)
    return 0


def serve(args, cfg, calibration, viewer, worker, stop, frame_limit, use_http_radar):
    camera, radar_cfg = cfg['camera'], cfg['radar']
    width, height, fps = (camera[k] for k in ('width', 'height', 'fps'))
    source_port, poll_ms = radar_cfg['http_port'], radar_cfg['poll_ms']
    quality = cfg['viewer']['jpeg_quality']
    history = RadarHistory(radar_cfg['max_skew_ms'], radar_cfg['observation_offset_ms'])
    radar_stop = Event()
    viewer.frame = b'{"state":"waiting"}'
    server_thread = Thread(target=viewer.serve_forever, kwargs={'poll_interval': 0.1}, name='viewer')
    server_thread.start()
    radar_thread = None
    radar_child = None
    stats = dict(frames=0, detections=0, person_detections=0, matched=0,
                 with_radar_frame=0, radar_observations=0)
    fusion_ms = qnn_ms = jpeg_ms = latency_ms = qnn_frames = 0
    previous_observation = first_seen = last_seen = None
    print(f'Fusion viewer http://127.0.0.1:{viewer.server_port}/ (waiting for camera frames)', flush=True)
    try:
        if args.uart:
            radar_child, radar_thread = uart_context(
                history, radar_stop, radar_cfg['root'], args.uart, tracking_profile(radar_cfg))
        elif args.radar_capture:
            radar_thread = Thread(target=play_capture, args=(history, radar_stop, radar_cfg['root'],
                args.radar_capture, radar_cfg['replay_period_ms']), name='radar')
        elif args.camera_only:
            history.publish(status='Radar off (camera only)')
        elif use_http_radar:
            radar_thread = Thread(target=poll_http, args=(history, radar_stop, source_port, poll_ms), name='radar')
        if radar_thread:
            radar_thread.start()
        if args.synthetic:
            frames = synthetic_frames(stop, width, height, fps, history,
                                      not (args.radar_capture or args.uart or args.camera_only))
        else:
            frames = live_frames(args.config.resolve(), worker, stop, width, height)
        with closing(frames):
            for meta, image in frames:
                measure = monotonic_ns()
                radar, skew, radar_status = history.nearest(meta['capture_ns'])
                detections, points = associate(meta['detections'], radar, calibration)
                elapsed = monotonic_ns() - measure
                measure = monotonic_ns()
                ok, jpeg = cv2.imencode('.jpg', image, [cv2.IMWRITE_JPEG_QUALITY, quality])
                if not ok:
                    raise RuntimeError('JPEG encoding failed')
                jpeg_elapsed = (monotonic_ns() - measure) / 1e6
                last_seen = monotonic()
                if first_seen is None:
                    first_seen = last_seen
                viewer.frame = json.dumps({
                    **meta, 'state': 'ready', 'mode': 'synthetic camera' if args.synthetic else 'live camera',
                    'calibrated': calibration.calibrated and not args.synthetic and not bool(args.radar_capture),
                    'detections': detections, 'projections': points, 'radar_status': radar_status,
                    'radar_frame': radar.number if radar else None, 'radar_skew_ms': skew,
                    'radar_track_count': len(radar.tracks) if radar else None,
                    'radar_observed_ns': radar.observed_ns if radar else None,
                    'fusion_ms': elapsed / 1e6, 'jpeg_ms': jpeg_elapsed,
                    'fps': stats['frames'] / max(.001, last_seen - first_seen),
                    'jpeg': b64encode(jpeg).decode('ascii'),
                }, separators=(',', ':'), allow_nan=False).encode()
                stats['frames'] += 1
                stats['detections'] += len(detections)
                stats['person_detections'] += sum(d['class_id'] == 0 for d in detections)
                stats['matched'] += sum(d['radar'] is not None for d in detections)
                stats['with_radar_frame'] += radar is not None
                if radar is not None and radar.observed_ns != previous_observation:
                    stats['radar_observations'] += 1
                    previous_observation = radar.observed_ns
                fusion_ms += elapsed / 1e6
                jpeg_ms += jpeg_elapsed
                latency_ms += (monotonic_ns() - meta['capture_ns']) / 1e6
                if meta['qnn_ms'] is not None:
                    qnn_frames += 1
                    qnn_ms += meta['qnn_ms']
                if frame_limit and stats['frames'] >= frame_limit:
                    break
    finally:
        radar_stop.set()
        if radar_child:
            end_child(radar_child)
        if radar_thread and radar_thread.ident is not None:
            radar_thread.join(timeout=2)
        if radar_child:
            radar_child.stdout.close()
        viewer.shutdown()
        server_thread.join()
        if stats['frames']:
            print(json.dumps({
                **stats, 'fps': (stats['frames'] - 1) / max(last_seen - first_seen, .001),
                'mean_fusion_ms': fusion_ms / stats['frames'],
                'mean_qnn_ms': qnn_ms / qnn_frames if qnn_frames else None,
                'mean_jpeg_ms': jpeg_ms / stats['frames'],
                'mean_capture_to_publish_ms': latency_ms / stats['frames'],
            }), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', type=Path, default=HERE / 'demo.json')
    parser.add_argument('--worker', type=Path, help='Use an existing camera worker executable')
    parser.add_argument('--port', type=int, help='Viewer port on loopback')
    parser.add_argument('--synthetic', action='store_true', help='Mock camera and detections')
    sources = parser.add_mutually_exclusive_group()
    sources.add_argument('--camera-only', action='store_true', help='Run the viewer without a radar connection')
    sources.add_argument('--radar-capture', type=Path, help='Replay an existing raw radar UART capture')
    sources.add_argument('--uart', help='Explicitly own and use a host UART device instead of radar HTTP')
    parser.add_argument('--frames', type=int, default=0, help='Exit after this many rendered frames')
    parser.add_argument('--check-live', action='store_true', help='Run the default live pipeline twice and verify reopen')
    parser.add_argument('--check-devices', action='store_true', help='Report visible device nodes and conflicts')
    args = parser.parse_args()
    try:
        if args.check_live and (args.synthetic or args.camera_only or args.radar_capture or args.uart or args.frames):
            raise ValueError('--check-live requires the default live inputs and frame limits')
        if args.frames < 0:
            raise ValueError('--frames must be nonnegative')
        if args.check_devices:
            print(json.dumps(device_access(), indent=2), flush=True)
            preflight(True, args.uart)
            print('Device preflight passed.')
            return 0
        return run(args)
    except (OSError, RuntimeError, ValueError, EOFError, KeyError, TypeError, subprocess.CalledProcessError) as error:
        print(f'fusion: {error}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
