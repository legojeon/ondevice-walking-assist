from dataclasses import replace
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from math import nan
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event, Thread
from time import monotonic, sleep
import unittest

from fusion import Calibration, RadarFrame, RadarHistory, Track, associate
from radar import capture_frames, poll_http, tracking_profile
from run import live_frames, process_roles

HERE = Path(__file__).resolve().parent
CONFIG = json.loads((HERE / 'demo.json').read_text())
CALIBRATION = CONFIG['calibration']


def detection(box, score=.9, class_id=0):
    return {'class_id': class_id, 'label': 'person' if class_id == 0 else 'other',
            'score': score, 'box': box}


def wait_for(predicate, timeout=2):
    deadline = monotonic() + timeout
    while monotonic() < deadline:
        if result := predicate():
            return result
        sleep(.01)
    raise AssertionError('Timed out waiting for test condition')


class Geometry(unittest.TestCase):
    def setUp(self):
        self.cal = Calibration(CALIBRATION, 1280, 720)
        self.track = Track.from_record([2, 0, 5, 0, 1, 2, 3, 4, 5, 6])

    def test_axes(self):
        centered = self.cal.project(self.track)['pixel']
        self.assertEqual(centered, (639.5, 359.5))
        for pos, axis, sign in [((1, 5, 0), 0, 1), ((-1, 5, 0), 0, -1),
                                ((0, 5, 1), 1, -1), ((0, 5, -1), 1, 1)]:
            point = self.cal.project(replace(self.track, position=pos))['pixel']
            self.assertGreater(sign * (point[axis] - centered[axis]), 0)
            self.assertEqual(point[1-axis], centered[1-axis])

    def test_bad_and_outside_points(self):
        for pos in ((0, -1, 0), (0, 0, 0), (nan, 1, 0), (12, 1, 0)):
            self.assertIsNone(self.cal.project(replace(self.track, position=pos)))

    def test_vehicle_vectors_and_ranges(self):
        cal = Calibration(dict(CALIBRATION, translation_radar_to_camera_m=[.5, 0, 1]), 1280, 720)
        point = cal.project(self.track)
        self.assertEqual(point['radar_range_m'], 5)
        self.assertEqual(point['camera_depth_m'], 6)
        self.assertEqual(point['camera_xyz_m'], (.5, 0, 6))
        self.assertEqual(point['camera_velocity_mps'], (1, -3, 2))
        self.assertEqual(point['camera_acceleration_mps2'], (4, -6, 5))
        legacy = Track.from_record([3, 0, 5, 0, 1, 2, 3])
        self.assertIsNone(cal.project(legacy)['camera_acceleration_mps2'])

    def test_distortion_and_bad_calibration(self):
        target = replace(self.track, position=(.8, 5, 0))
        cal = Calibration(dict(CALIBRATION, distortion=[.2, 0, 0, 0, 0]), 1280, 720)
        self.assertGreater(cal.project(target)['pixel'][0], self.cal.project(target)['pixel'][0])
        with self.assertRaises(ValueError):
            Calibration(CALIBRATION, 640, 480)
        with self.assertRaises(ValueError):
            Calibration(dict(CALIBRATION, rotation_radar_to_camera=[[1, 0, 0]] * 3), 1280, 720)

    def test_person_assignment_is_one_to_one(self):
        camera = [detection([450, 240, 750, 520]), detection([560, 240, 850, 510]),
                  detection([400, 220, 850, 600], class_id=2)]
        duplicate_id = replace(self.track, position=(.4, 5, 0))
        one = RadarFrame(0, 1, (self.track, duplicate_id))
        objects, points = associate(camera, one, self.cal)
        self.assertEqual(len(points), 2)
        self.assertEqual(sum(obj['association'] == 'matched' for obj in objects), 1)
        self.assertEqual(objects[2]['association'], 'camera_only')
        self.assertEqual(sum(obj['radar'] is None for obj in objects), 2)
        two = RadarFrame(1, 2, (self.track, replace(duplicate_id, id=3)))
        objects, _ = associate(camera, two, self.cal)
        self.assertEqual({obj['radar']['id'] for obj in objects if obj['radar']}, {2, 3})

    def test_nearest_time_and_empty_frame(self):
        history = RadarHistory(max_skew_ms=150, offset_ms=-10)
        first = RadarFrame(1, 960_000_000, (self.track,))
        latest = RadarFrame(2, 1_020_000_000, ())
        for radar in (first, latest):
            history.publish(radar)
        chosen, skew, _ = history.nearest(1_000_000_000)
        self.assertEqual(chosen.number, 2)
        self.assertFalse(chosen.tracks)
        self.assertEqual(skew, 10)
        objects, _ = associate([detection([500, 200, 800, 490])], chosen, self.cal)
        self.assertEqual(objects[0]['association'], 'no_radar_track')
        self.assertEqual(history.nearest(1_300_000_000)[:2], (None, None))
        objects, _ = associate([detection([500, 200, 800, 490])], None, self.cal)
        self.assertEqual(objects[0]['association'], 'no_time_match')


class Inputs(unittest.TestCase):
    def test_default_profile_is_the_preserved_tracking_profile(self):
        profile = tracking_profile(CONFIG['radar'])
        if not profile.exists():
            self.skipTest('Rubik Pi tracking profile absent')
        commands = profile.read_text().splitlines()
        self.assertIn('sigProcChainCfg 32 2 3 2 8 8 1 0.3', commands)
        self.assertIn('clutterRemoval 1', commands)

    def test_existing_uart_recording(self):
        root = Path(CONFIG['radar']['root'])
        path = root / 'radar-combined' / 'data' / 'motion-uart.bin'
        if not path.exists():
            self.skipTest('Rubik Pi UART recording absent')
        frames = capture_frames(root, path)
        self.assertEqual(len(frames), 83)
        tracks = [Track.from_record(row) for _, records in frames for row in records]
        self.assertEqual(len(tracks), 80)
        self.assertTrue(all(track.velocity is not None and track.acceleration is not None for track in tracks))

    def test_live_http_tracks_pub_time_and_no_duplicate(self):
        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                body = json.dumps(self.server.payload).encode()
                self.send_response(200)
                self.send_header('Content-Length', str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *_):
                pass

        stop = Event()
        history = RadarHistory(150, 0)
        with ThreadingHTTPServer(('127.0.0.1', 0), Handler) as server:
            server.payload = {'status': 'receiving', 'source': 'live', 'frame': 19,
                              'tracks': [[0, 0, 3, 0, 0, 0, 0]]}
            server_thread = Thread(target=server.serve_forever, kwargs={'poll_interval': .02})
            poller = Thread(target=poll_http, args=(history, stop, server.server_port, 15))
            server_thread.start()
            poller.start()
            try:
                wait_for(lambda: history.status == 'Waiting for next live radar frame')
                self.assertFalse(history.frames)
                server.payload = {**server.payload, 'frame': 20}
                chosen = wait_for(lambda: tuple(history.frames))
                self.assertEqual(chosen[0].number, 20)
                self.assertIsNone(chosen[0].tracks[0].acceleration)
                sleep(.08)
                self.assertEqual(tuple(history.frames), chosen)
                wait_for(lambda: history.status == 'Radar frame stream stalled')
                self.assertFalse(history.frames)
                server.payload = {**server.payload, 'source': 'replay'}
                wait_for(lambda: history.status.startswith('Radar HTTP unavailable'))
                self.assertFalse(history.frames)
            finally:
                stop.set()
                poller.join(2)
                server.shutdown()
                server_thread.join(2)
                self.assertFalse(poller.is_alive())

    def test_process_roles_ignore_shell_diagnostic_text(self):
        self.assertEqual(process_roles(['/bin/bash', '-lc', 'ps | grep fusion_camera']), (False, False))
        self.assertEqual(process_roles(['/usr/bin/python3', '-c', 'print("rpm_pipeline")']), (False, False))
        self.assertEqual(process_roles(['/some/build/rpm_pipeline', 'configs/pipeline.json']), (True, False))
        self.assertEqual(process_roles(['/usr/bin/python3', '-B', '/some/lib/iwrl6432_uart.py']), (False, True))
        self.assertEqual(process_roles(['/usr/bin/gst-launch-1.0', 'qtiqmmfsrc', '!', 'fakesink']), (True, False))

    def test_frame_pipe_and_shutdown(self):
        with TemporaryDirectory() as work:
            work = Path(work)
            worker = work / 'worker'
            done = work / 'done'
            source = """#!/usr/bin/python3
from pathlib import Path
import json
import os
import signal
import struct
import sys
def stop(*_):
    Path(sys.argv[1]).touch()
    sys.exit()
signal.signal(signal.SIGTERM, stop)
header = json.dumps(dict(frame_id=7, capture_ns=10, width=2, height=2)).encode()
os.write(int(sys.argv[2]), struct.pack('>I', len(header)) + header + bytes([16,16,16,16,128,128]))
signal.pause()
"""
            worker.write_text(source)
            worker.chmod(0o755)
            for _ in range(2):
                done.unlink(missing_ok=True)
                frames = live_frames(done, worker, Event(), 2, 2)
                try:
                    meta, image = next(frames)
                    self.assertEqual((meta['frame_id'], meta['capture_ns']), (7, 10))
                    self.assertEqual(image.shape, (2, 2, 3))
                finally:
                    frames.close()
                self.assertTrue(done.exists())


if __name__ == '__main__':
    unittest.main()
