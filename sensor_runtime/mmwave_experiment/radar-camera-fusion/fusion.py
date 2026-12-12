"""Object-level association on the camera's original pixel raster."""
from collections import deque
from dataclasses import dataclass
from math import dist, hypot, isfinite
from threading import Lock


def vector(values):
    if (not isinstance(values, (list, tuple)) or len(values) != 3 or
            not all(isinstance(v, (int, float)) and isfinite(v) for v in values)):
        return None
    return tuple(values)


@dataclass(frozen=True)
class Track:
    id: int
    position: tuple
    velocity: tuple | None = None
    acceleration: tuple | None = None

    @classmethod
    def from_record(cls, row):
        if (not isinstance(row, (list, tuple)) or len(row) < 4 or
                type(row[0]) is not int or not 0 <= row[0] < 2**32):
            return None
        position = vector(row[1:4])
        if position is None:
            return None
        return cls(row[0], position, vector(row[4:7]), vector(row[7:10]))


@dataclass(frozen=True)
class RadarFrame:
    number: int
    observed_ns: int
    tracks: tuple

    @classmethod
    def from_records(cls, number, observed_ns, records):
        return cls(number, observed_ns, tuple(track for row in records
                                             if (track := Track.from_record(row)) is not None))


class RadarHistory:
    def __init__(self, max_skew_ms, offset_ms):
        if not 0 < max_skew_ms <= 1000 or not isfinite(offset_ms) or abs(offset_ms) > 1000:
            raise ValueError("Expected max_skew_ms in (0, 1000] and observation_offset_ms in [-1000, 1000]")
        self.max_skew_ns = round(max_skew_ms * 1_000_000)
        self.offset_ns = round(offset_ms * 1_000_000)
        self.frames = deque(maxlen=128)
        self.lock = Lock()
        self.status = 'Waiting for radar'

    def publish(self, frame=None, status=None, reset=False):
        with self.lock:
            if reset:
                self.frames.clear()
            if frame is not None:
                self.frames.append(frame)
            self.status = status

    def nearest(self, capture_ns):
        with self.lock:
            if not self.frames:
                return None, None, self.status
            frame = min(self.frames,
                        key=lambda f: (abs(f.observed_ns + self.offset_ns - capture_ns), f.observed_ns))
            skew = frame.observed_ns + self.offset_ns - capture_ns
            if abs(skew) > self.max_skew_ns:
                return None, None, self.status
            return frame, skew / 1_000_000, self.status


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


class Calibration:
    def __init__(self, cfg, width, height):
        self.width, self.height = cfg['image_width'], cfg['image_height']
        if (self.width, self.height) != (width, height):
            raise ValueError('Camera resolution must equal calibration raster size')
        self.calibrated = cfg['calibrated'] is True
        self.fx, self.fy, self.cx, self.cy = (float(cfg[k]) for k in ('fx', 'fy', 'cx', 'cy'))
        if not all(map(isfinite, (self.fx, self.fy, self.cx, self.cy))) or min(self.fx, self.fy) <= 0:
            raise ValueError('Invalid focal length or principal point')
        self.rotation = tuple(vector(row) for row in cfg['rotation_radar_to_camera'])
        self.translation = vector(cfg['translation_radar_to_camera_m'])
        if len(self.rotation) != 3 or None in self.rotation or self.translation is None:
            raise ValueError('Expected a finite 3x3 rotation and 3D translation')
        a, b, c = self.rotation
        cross = (a[1]*b[2] - a[2]*b[1], a[2]*b[0] - a[0]*b[2], a[0]*b[1] - a[1]*b[0])
        if (dist(cross, c) > 1e-3 or
                any(abs(dot(r, s) - (i == j)) > 1e-3
                    for i, r in enumerate(self.rotation) for j, s in enumerate(self.rotation))):
            raise ValueError('Rotation must be orthonormal with determinant +1')
        lens = cfg['lens_model']
        self.distortion = tuple(map(float, cfg['distortion']))
        if (lens not in ('rectified', 'brown_conrady') or len(self.distortion) != 5 or
                not all(map(isfinite, self.distortion)) or (lens == 'rectified' and any(self.distortion))):
            raise ValueError('Expected five finite Brown coefficients or five zeros for rectified images')

    def rotate(self, values):
        if vector(values) is None:
            return None
        return vector(tuple(dot(row, values) for row in self.rotation))

    def project(self, track):
        rotated = self.rotate(track.position)
        if rotated is None:
            return None
        xyz = tuple(a + b for a, b in zip(rotated, self.translation))
        if vector(xyz) is None or xyz[2] <= 0.01:
            return None
        x, y, z = xyz
        x, y = x / z, y / z
        k1, k2, p1, p2, k3 = self.distortion
        r2 = x*x + y*y
        radial = 1 + r2 * (k1 + r2 * (k2 + r2 * k3))
        u = self.fx * (x*radial + 2*p1*x*y + p2*(r2 + 2*x*x)) + self.cx
        v = self.fy * (y*radial + p1*(r2 + 2*y*y) + 2*p2*x*y) + self.cy
        radar_range = hypot(*track.position)
        if not (0 <= u < self.width and 0 <= v < self.height and isfinite(radar_range)):
            return None
        velocity = self.rotate(track.velocity)
        speed = hypot(*velocity) if velocity is not None else None
        return {
            'id': track.id, 'pixel': (u, v), 'radar_xyz_m': track.position,
            'camera_xyz_m': xyz, 'radar_range_m': radar_range, 'camera_depth_m': z,
            'camera_velocity_mps': velocity, 'camera_acceleration_mps2': self.rotate(track.acceleration),
            'speed_mps': speed if speed is not None and isfinite(speed) else None,
        }


def associate(detections, radar_frame, calibration):
    if radar_frame is None:
        pending = 'no_time_match'
    elif not radar_frame.tracks:
        pending = 'no_radar_track'
    else:
        pending = 'no_track_match'
    objects = [{**d, 'radar': None, 'association': 'camera_only' if d['class_id'] != 0 else pending}
               for d in detections]
    if radar_frame is None:
        return objects, []
    projections = [p for track in radar_frame.tracks if (p := calibration.project(track)) is not None]
    candidates = []
    for index, obj in enumerate(objects):
        if obj['class_id'] != 0:
            continue
        x0, y0, x1, y1 = obj['box']
        if not all(map(isfinite, obj['box'])) or x0 >= x1 or y0 >= y1:
            continue
        for proj_index, projection in enumerate(projections):
            u, v = projection['pixel']
            if x0 <= u <= x1 and y0 <= v <= y1:
                score = hypot((u-x0)/(x1-x0)-0.5, (v-y0)/(y1-y0)-0.5)
                candidates.append((score, -obj['score'], projection['id'], index, proj_index))
    used_tracks = set()
    for _, _, tid, index, proj_index in sorted(candidates):
        if tid not in used_tracks and objects[index]['radar'] is None:
            used_tracks.add(tid)
            objects[index].update(radar=projections[proj_index], association='matched')
    return objects, projections
