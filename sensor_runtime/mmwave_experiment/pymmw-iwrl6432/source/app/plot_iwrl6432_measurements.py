"""Live decoded point values and UART packet diagnostics."""

from math import atan2, degrees, hypot


COLUMNS = ('X [m]', 'Y [m]', 'Z [m]', 'Range [m]', 'Azimuth [°]', 'Radial v [m/s]',
           'SNR [dB]', 'Noise [dB]')


class MeasurementsPlot:
    def __init__(self, axis, profile_label):
        axis.set_axis_off()
        self.rows = 6
        self.focus = None
        self.profile_label = profile_label
        self.header = axis.text(0, 0.98, '', transform=axis.transAxes, va='top', fontsize=11,
                                fontweight='semibold')
        self.detail = axis.text(0, 0.83, '', transform=axis.transAxes, va='top', fontsize=9,
                                color='#385268')
        self.empty = axis.text(0.5, 0.33, '', transform=axis.transAxes, ha='center', fontsize=10,
                               color='#496476', zorder=4)
        self.table = axis.table(cellText=[[''] * len(COLUMNS) for _ in range(self.rows)],
                                colLabels=COLUMNS, cellLoc='center', bbox=(0, 0, 1, 0.71))
        self.table.auto_set_font_size(False)
        self.table.set_fontsize(9)
        for (row, _), cell in self.table.get_celld().items():
            cell.set_facecolor('#e3ecf5' if not row else '#f4f8fc' if row % 2 else 'white')
            cell.set_edgecolor('#d6e0ea')
            cell.set_linewidth(0.5)
            cell.get_text().set_color('#20384c')

    def update(self, frame, status):
        if frame is None:
            self.header.set_text(self.profile_label)
            self.detail.set_text(status)
            self.empty.set_text('Waiting for measurements')
            return
        points = frame['detected_points']
        if self.focus is None:
            ordered = sorted(points.values(), key=lambda p: hypot(p['x'], p['y'], p['z']))
            selection = 'Nearest to sensor'
        else:
            x, y = self.focus
            ordered = sorted(points.values(), key=lambda p: hypot(p['x'] - x, p['y'] - y))
            selection = f'Near ({x:+.1f}, {y:.1f}) m'
        uart = frame['uart']
        major, minor = frame['point_counts']
        self.header.set_text(f"{self.profile_label}  ·  Frame {frame['frame']}  ·  {status}")
        types = ', '.join(map(str, uart['tlvs'])) or '—'
        shown = min(self.rows, len(ordered))
        self.detail.set_text(f"UART {uart['version']}  |  {uart['bytes']} B  |  TLVs {types}  |  "
                             f"Points {len(points)}/{uart['header_points']}  "
                             f"(major {major}, minor {minor})  |  {selection} · {shown} shown")
        count_matches = len(points) == uart['header_points']
        self.detail.set_color('#385268' if count_matches else '#a13030')
        self.empty.set_text('' if ordered else 'No detections in this frame' if count_matches
                            else 'Packet and decoded point counts differ')
        values = [self._format_point(point) for point in ordered[:self.rows]]
        values += [[''] * len(COLUMNS)] * (self.rows - len(values))
        for row, point in enumerate(values, start=1):
            for column, value in enumerate(point):
                self.table[row, column].get_text().set_text(value)

    @staticmethod
    def _format_point(point):
        x, y, z = (point[key] for key in ('x', 'y', 'z'))
        return (f'{x:+.2f}', f'{y:.2f}', f'{z:+.2f}', f'{hypot(x, y, z):.2f}',
                f'{degrees(atan2(x, y)):+.1f}', f"{point['v']:+.2f}",
                f"{point['snr_db']:.1f}", f"{point['noise_db']:.1f}")
