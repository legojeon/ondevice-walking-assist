"""Unit tests with synthetic frames: python3 -B -m unittest -v (run inside accuracy/)."""

import json
from math import sqrt, tan
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
from run import analyse  # noqa: E402
from tof_zone import (PersonSelector, ZoneFilter, background_model, linear_fit, zone_angles,  # noqa: E402
                      zone_indices, zone_truth)


def frame(k, dist_mm, status=5, sigma=3, nb=1):
    return {'frame': k, 't_meas_ns': k * 66_666_667, 't_recv_ns': k * 66_666_667 + 60_000_000, 'temp_c': 40,
            'distance_mm': list(dist_mm), 'status': [status] * 64 if isinstance(status, int) else list(status),
            'nb_target': [nb] * 64, 'sigma_mm': [sigma] * 64}


class ZoneTests(unittest.TestCase):
    def test_centre_indices(self):
        z = zone_indices((2, 5), (2, 5))
        self.assertEqual(len(z), 16)
        self.assertEqual(z[0], 18)
        self.assertEqual(z[-1], 45)
        with self.assertRaises(ValueError):
            zone_indices((0, 8), (0, 7))

    def test_angles_symmetric(self):
        ax0, ay0 = zone_angles(0, 60)
        ax63, ay63 = zone_angles(63, 60)
        self.assertAlmostEqual(ax0, -ax63)
        self.assertAlmostEqual(ay0, -ay63)
        self.assertAlmostEqual(ax0, -0.4581489, places=5)   # -26.25°

    def test_radial_truth(self):
        ax, ay = zone_angles(18, 60)
        self.assertAlmostEqual(zone_truth(18, 1.0, 'radial', 60), sqrt(1 + tan(ax) ** 2 + tan(ay) ** 2))
        self.assertEqual(zone_truth(18, 1.0, 'perpendicular'), 1.0)

    def test_filter(self):
        f = frame(0, [1000] * 64, status=[5] * 32 + [6] * 16 + [255] * 16, sigma=3)
        zf = ZoneFilter((5,))
        self.assertEqual(zf.distance(f, 0), 1.0)
        self.assertIsNone(zf.distance(f, 40))
        self.assertEqual(ZoneFilter((5, 6)).distance(f, 40), 1.0)
        self.assertIsNone(ZoneFilter((5,), max_sigma_mm=2).distance(f, 0))
        f['distance_mm'][1] = 3600
        self.assertIsNone(zf.distance(f, 1))  # beyond VL53L7CX 3.5 m


class AccuracyTests(unittest.TestCase):
    def test_known_bias_and_noise(self):
        rng = random.Random(1)
        frames = [frame(k, [1000 + 20 + rng.gauss(0, 5) for _ in range(64)]) for k in range(400)]
        zones = zone_indices()
        s = analyse(frames, zones, ZoneFilter(), truth_m=1.0)
        e = s['frame_median_error']
        self.assertEqual(s['frames'], 400)
        self.assertAlmostEqual(s['detection_rate'], 1.0)
        self.assertAlmostEqual(e['bias_m'], 0.020, delta=0.001)
        self.assertAlmostEqual(s['zone_sample_error']['std_m'], 0.005, delta=0.0005)
        self.assertAlmostEqual(e['rel_bias_pct'], 2.0, delta=0.1)
        self.assertLess(s['frame_min_error']['bias_m'], e['bias_m'])

    def test_radial_model_removes_angle_bias(self):
        zones = zone_indices((0, 7), (0, 7))
        dist = [zone_truth(i, 1.5, 'radial', 60) * 1000 for i in range(64)]
        frames = [frame(k, dist) for k in range(10)]
        radial = analyse(frames, zones, ZoneFilter(), 1.5, 'radial', 60)
        perp = analyse(frames, zones, ZoneFilter(), 1.5, 'perpendicular', 60)
        self.assertLess(radial['zone_sample_error']['rmse_m'], 1e-3)
        self.assertGreater(perp['zone_sample_error']['rmse_m'], 0.05)

    def test_invalid_frames_and_skip(self):
        frames = [frame(k, [800] * 64, status=255) for k in range(5)] + [frame(k, [800] * 64) for k in range(5, 10)]
        s = analyse(frames, zone_indices(), ZoneFilter(), 0.8, skip=2)
        self.assertEqual(s['frames'], 8)
        self.assertAlmostEqual(s['detection_rate'], 5 / 8)
        self.assertAlmostEqual(s['frame_median_error']['bias_m'], 0.0)

    def test_linear_fit(self):
        fit = linear_fit([0.5, 1.0, 2.0], [0.52, 1.03, 2.05])
        self.assertAlmostEqual(fit['slope'], 1.02, places=6)
        self.assertGreater(fit['r2'], 0.999)


class PersonTests(unittest.TestCase):
    def room(self):
        d = [2500.0] * 64          # back wall 2.5 m
        st = [5] * 32 + [255] * 32  # lower half: no return
        return d, st

    def test_person_against_background(self):
        d, st = self.room()
        bg = background_model([frame(k, d, st) for k in range(10)], ZoneFilter())
        person = list(d)
        pst = list(st)
        for r in range(8):          # person: columns 3-4, all rows, 1.0 m
            for c in (3, 4):
                person[r * 8 + c] = 1000 + r * 5
                pst[r * 8 + c] = 5
        person[0] = 2000            # wall zone 0.5 m closer than background but far from the person
        frames = [frame(k, person, pst) for k in range(20)]
        s = analyse(frames, zone_indices((0, 7), (0, 7)), ZoneFilter(), 1.0,
                    selector=PersonSelector(bg, 0.3, 0.3, 2))
        self.assertAlmostEqual(s['detection_rate'], 1.0)
        self.assertEqual(s['zone_valid_fraction'], 16 / 64)
        self.assertAlmostEqual(s['frame_median_error']['bias_m'], 0.0175, delta=1e-6)

    def test_no_person(self):
        d, st = self.room()
        bg = background_model([frame(k, d, st) for k in range(10)], ZoneFilter())
        s = analyse([frame(k, d, st) for k in range(5)], zone_indices((0, 7), (0, 7)), ZoneFilter(), 1.0,
                    selector=PersonSelector(bg))
        self.assertEqual(s['detection_rate'], 0.0)


class CliTests(unittest.TestCase):
    def test_run_and_sweep(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = []
            for truth in (0.5, 1.0, 2.0):
                p = Path(tmp) / f'tof_{truth:.3f}m_test.jsonl'
                p.write_text(''.join(json.dumps(frame(k, [truth * 1010] * 64)) + '\n' for k in range(30)))
                paths.append(str(p))
            out = subprocess.run([sys.executable, '-B', str(HERE / 'run.py'), paths[1], '--truth', '1.0'],
                                 capture_output=True, text=True, check=True)
            self.assertEqual(len(out.stdout.strip().splitlines()), 31)
            self.assertIn('bias=+10.0mm', out.stderr)
            sweep = subprocess.run([sys.executable, '-B', str(HERE / 'sweep.py'), *paths],
                                   capture_output=True, text=True, check=True)
            self.assertEqual(len(sweep.stdout.strip().splitlines()), 4)
            self.assertIn('measured = 1.0100 * truth', sweep.stderr)


if __name__ == '__main__':
    unittest.main()
