"""Serve synchronized tracking and stationary occupancy from one UART feed."""

import argparse
from collections import deque
from http.server import ThreadingHTTPServer
from pathlib import Path
import signal
import sys
from time import monotonic

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from radar_feed import CAPTURES, RadarFeed, make_handler, tracking_bounds
from radar_zone import StaticZone


class CombinedFeed(RadarFeed):
    def __init__(self, args):
        self.arrivals = deque(maxlen=17)
        super().__init__(args)
        if self.zone is None:
            self.zone = StaticZone()
        self.base.update(mode='combined', bounds=self.zone.bounds,
                         tracking_bounds=tracking_bounds())
        self.publish(status='waiting')

    def publish(self, **values):
        if len(self.arrivals) >= 2:
            elapsed = self.arrivals[-1] - self.arrivals[0]
            if elapsed > 0:
                values['frame_hz'] = round((len(self.arrivals) - 1) / elapsed, 1)
        super().publish(**values)

    def processing(self, frame):
        self.arrivals.append(monotonic())
        super().processing(frame)


def stop_server(_signum, _frame):
    raise KeyboardInterrupt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', default='/dev/ttyACM0', help='Radar USB UART device')
    parser.add_argument('--web-port', type=int, default=8988, help='Loopback HTTP port')
    parser.add_argument('--replay', choices=CAPTURES, help='Replay a saved capture without opening UART')
    parser.add_argument('--tracking-profile', type=Path,
                        help='Serve live people tracking with the specified radar configuration')
    args = parser.parse_args()
    if not 1024 <= args.web_port <= 65535:
        parser.error('--web-port must be between 1024 and 65535')
    if args.replay and args.tracking_profile is not None:
        parser.error('--tracking-profile is only available with live UART')
    args.profile = args.tracking_profile
    args.mode = 'tracking' if args.profile is not None else (args.replay or 'obstacle')

    feed = RadarFeed(args) if args.profile is not None else CombinedFeed(args)
    page = (HERE / 'index.html').read_bytes()
    with ThreadingHTTPServer(('127.0.0.1', args.web_port), make_handler(feed, page)) as server:
        feed.start()
        signal.signal(signal.SIGTERM, stop_server)
        label = 'Tracking' if args.profile is not None else 'Combined'
        print(f'{label} viewer: http://127.0.0.1:{args.web_port}/ (Ctrl+C to stop)', flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            feed.close()


if __name__ == '__main__':
    main()
