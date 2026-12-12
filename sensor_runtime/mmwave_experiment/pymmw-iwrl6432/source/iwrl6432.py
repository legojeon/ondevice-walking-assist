import argparse
import json
import math
import os
from pathlib import Path
import subprocess
import sys
from threading import Event, Thread

from lib.iwrl6432_uart import FrameStream, profile_commands


class RadarFeed:
    def __init__(self, args):
        self.args = args
        self.frame = None
        self.status = 'Waiting for IWRL6432 frames'
        self.finished = Event()
        self.worker = Thread(target=self.run, daemon=True)
        self.process = None

    def run(self):
        try:
            if self.args.replay:
                frames = list(FrameStream().feed(self.args.replay.read_bytes()))
                if not frames:
                    raise ValueError('No complete xWRL6432 frames in the capture file.')
                self.status = 'Replay · 4 Hz'
                while not self.finished.is_set():
                    for self.frame in frames:
                        if self.finished.wait(0.25):
                            return
            else:
                reader = Path(__file__).resolve().parent / 'lib' / 'iwrl6432_uart.py'
                python = [sys.executable]
                if not os.access(self.args.port, os.R_OK | os.W_OK):
                    python = ['sudo', '-n', '/usr/bin/python3']
                command = [*python, str(reader), self.args.port, str(self.args.seconds)]
                if self.args.heatmap:
                    command.append('--heatmap')
                if self.args.static:
                    command.append('--static')
                self.process = subprocess.Popen(command, stdout=subprocess.PIPE, text=True)
                if self.finished.is_set():
                    self.process.terminate()
                with self.process.stdout as output:
                    for line in output:
                        self.frame = json.loads(line)
                        self.status = 'Live'
                exit_code = self.process.wait()
                if exit_code and not self.finished.is_set():
                    self.status = f'UART worker exited with code {exit_code}. Check the terminal.'
                    print(self.status, file=sys.stderr, flush=True)
                elif not self.finished.is_set():
                    self.status = 'Capture finished'
        except (ValueError, OSError) as error:
            self.status = str(error)
            print(self.status, file=sys.stderr, flush=True)

    def stop(self):
        self.finished.set()
        if self.process and self.process.poll() is None:
            self.process.terminate()
        self.worker.join(timeout=5)


def show(args):
    import matplotlib
    matplotlib.use('WebAgg')
    matplotlib.rcParams.update({'webagg.address': '127.0.0.1', 'webagg.port': args.web_port,
                                'webagg.port_retries': 1, 'webagg.open_in_browser': False})
    import matplotlib.pyplot as plt
    from app import plot_detected_objects
    from app.plot_iwrl6432_measurements import MeasurementsPlot
    from matplotlib.backends.backend_webagg import WebAggApplication

    WebAggApplication.initialize()

    feed = RadarFeed(args)
    fig = plt.figure(figsize=(12.5, 8.0))
    grid = fig.add_gridspec(2, 2, height_ratios=(2.0, 1), bottom=0.08, top=0.95,
                           left=0.07, right=0.95, wspace=0.19, hspace=0.34)
    plan_axis = fig.add_subplot(grid[0, 0])
    ax = fig.add_subplot(grid[0, 1], projection='3d')
    profile_label = ('Replay measurements' if args.replay else
                     'Static returns enabled' if args.static else 'Motion-filtered returns')
    measurements = MeasurementsPlot(fig.add_subplot(grid[1, :]), profile_label)
    profile = {name: fields for name, *fields in profile_commands()}
    heatmap, top_down = None, None
    lateral_limits = (-args.range_m / 2, args.range_m / 2)
    if args.heatmap:
        from app.plot_iwrl6432_heatmap import RangeAzimuthPlot
        heatmap = RangeAzimuthPlot(plan_axis, profile, args.range_m)
    else:
        from app.plot_iwrl6432_topdown import TopDownPlot
        azimuth = tuple(map(float, profile['aoaFovCfg'][:2]))
        top_down = TopDownPlot(plan_axis, azimuth, args.range_m)
        lateral_limits = top_down.lateral_limits
    fig.canvas.manager.set_window_title('pymmw · IWRL6432BOOST')
    ax.set(xlabel='Lateral x (m)', ylabel='Forward y (m)', zlabel='Height z (m)',
           xlim=lateral_limits, ylim=(0, args.range_m),
           zlim=(-args.range_m / 2, args.range_m / 2))
    ax.view_init(elev=28, azim=-65)
    ax.set_box_aspect((1, 1, 1))
    fig.text(0.5, 0.029, 'Doppler points: blue approaching, red receding, gray near zero\n'
                        'Green arrows: tracked velocity × 0.5 s', ha='center', fontsize=10)
    if top_down is not None:
        from matplotlib.backend_bases import MouseButton
        focus_marker, = plan_axis.plot([], [], '+', color='#572a82', markersize=11,
                                      markeredgewidth=1.5, zorder=6)
        fig.text(0.07, 0.43, 'Click the top view to inspect nearby points. Right-click to reset.',
                 fontsize=9, color='#385268')

        def select_measurements(event):
            toolbar = getattr(event.canvas, 'toolbar', None)
            if event.inaxes is not plan_axis or getattr(toolbar, 'mode', ''):
                return
            if event.button == MouseButton.LEFT:
                measurements.focus = event.xdata, event.ydata
                focus_marker.set_data([event.xdata], [event.ydata])
            elif event.button == MouseButton.RIGHT:
                measurements.focus = None
                focus_marker.set_data([], [])
            else:
                return
            measurements.update(feed.frame, feed.status)
            fig.canvas.draw_idle()

        fig.canvas.mpl_connect('button_press_event', select_measurements)
    last_frame = None
    last_status = None

    def update():
        nonlocal last_frame, last_status
        frame, status = feed.frame, feed.status
        if frame is last_frame and status == last_status:
            return
        last_frame, last_status = frame, status
        measurements.update(frame, status)
        limits = ax.get_xlim3d(), ax.get_ylim3d(), ax.get_zlim3d()
        elevation, azimuth, roll = ax.elev, ax.azim, ax.roll
        ax.clear()
        ax.set(xlabel="Lateral x (m)", ylabel="Forward y (m)", zlabel="Height z (m)",
               xlim=limits[0], ylim=limits[1], zlim=limits[2])
        ax.view_init(elev=elevation, azim=azimuth, roll=roll)
        ax.set_box_aspect((1, 1, 1))
        if frame is None:
            ax.set_title(status)
        else:
            if heatmap is not None:
                heatmap.update(frame)
            points = frame['detected_points']
            for point in points.values():
                doppler = point['v']
                point['color'] = '#2166ac' if doppler < -0.05 else '#b2182b' if doppler > 0.05 else '#6b7280'
            plot_detected_objects.update(frame, axis=ax, fadeout=False)
            tracks = [track for track in frame['tracks']
                      if lateral_limits[0] <= track[1] <= lateral_limits[1]
                      and 0 <= track[2] <= args.range_m and abs(track[3]) <= args.range_m / 2]
            if top_down is not None:
                top_down.update(points, tracks)
            for tid, x, y, z, vx, vy, vz in tracks:
                ax.scatter(x, y, z, color='#18803d', marker='o', s=28)
                ax.quiver(x, y, z, vx, vy, vz, length=0.5, color='#18803d', linewidth=1.8)
                ax.text(x, y, z, f'#{tid} · {math.hypot(vx, vy, vz):.2f} m/s', fontsize=9)
            ax.set_title(f'{status}  |  frame {frame["frame"]}  |  {len(points)} points  |  '
                         f'{len(frame["tracks"])} tracks')
        fig.canvas.draw_idle()

    update()
    timer = fig.canvas.new_timer(interval=125)
    timer.add_callback(update)
    timer.start()
    feed.worker.start()
    try:
        plt.show()
    finally:
        timer.stop()
        feed.stop()


def main(argv=None):
    parser = argparse.ArgumentParser(prog='pymmw.py --iwrl6432',
                                     description='View IWRL6432BOOST detections and velocity in a browser.')
    parser.add_argument('--port', default='/dev/ttyACM0', help='Single USB UART port')
    parser.add_argument('--web-port', type=int, default=8988)
    views = parser.add_mutually_exclusive_group()
    views.add_argument('--heatmap', action='store_true', help='Show the range–azimuth heatmap and 3D plot at 1 Hz')
    views.add_argument('--no-heatmap', dest='heatmap', action='store_false',
                       help='Show the top view and 3D detections at 4 Hz (default)')
    parser.set_defaults(heatmap=False)
    parser.add_argument('--static', action='store_true',
                        help='Keep stationary radar returns by disabling static clutter removal')
    parser.add_argument('--seconds', type=float, default=0, help='Live capture duration, or 0 for continuous')
    parser.add_argument('--range-m', type=float, default=6, help='Depth of the 3D viewport in meters')
    parser.add_argument('--replay', type=Path, help='Replay an existing raw UART capture')
    args = parser.parse_args(argv)
    if not 0 <= args.seconds <= 600 or not 0 < args.range_m < 50 or not 1024 <= args.web_port <= 65535:
        parser.error('invalid duration, range, or web port')
    show(args)

