"""Sensor-centered top view of the same points shown in the 3D plot."""
import math

import numpy as np
from matplotlib.patches import Arc, Wedge
from matplotlib.ticker import MaxNLocator


class TopDownPlot:
    def __init__(self, axis, azimuth, max_range):
        self.axis = axis
        left, right = azimuth
        self.lateral_limits = (max_range * math.sin(math.radians(min(left, 0))),
                               max_range * math.sin(math.radians(max(right, 0))))
        theta1, theta2 = 90 - right, 90 - left
        axis.set(title='Top view · detected points', xlabel='Lateral x (m)',
                 ylabel='Forward y (m)', xlim=self.lateral_limits, ylim=(0, max_range))
        axis.set_aspect('equal')
        axis.add_patch(Wedge((0, 0), max_range, theta1, theta2,
                             facecolor='#f2f6fb', edgecolor='#7894a9', linewidth=1))
        for distance in MaxNLocator(nbins=4).tick_values(0, max_range):
            if 0 < distance < max_range:
                axis.add_patch(Arc((0, 0), 2 * distance, 2 * distance, theta1=theta1, theta2=theta2,
                                   color='#b2c4d2', linewidth=0.8))
        axis.plot([0, 0], [0, max_range], linestyle='--', linewidth=0.8, color='#9aafbe')
        axis.plot(0, 0, '^', color='#203449', markersize=7, zorder=5, clip_on=False)
        self.points = axis.scatter([], [], s=24, edgecolors='white', linewidths=0.5, zorder=3)
        self.tracks = axis.scatter([], [], s=32, color='#18803d', edgecolors='white',
                                   linewidths=0.65, zorder=4)
        self.track_annotations = []

    def update(self, points, tracks):
        points = list(points.values())
        self.points.set_offsets(np.asarray([(p['x'], p['y']) for p in points]).reshape(-1, 2))
        self.points.set_facecolors([p['color'] for p in points])
        self.tracks.set_offsets(np.asarray([(t[1], t[2]) for t in tracks]).reshape(-1, 2))

        for artist in self.track_annotations:
            artist.remove()
        self.track_annotations.clear()
        for tid, x, y, _, vx, vy, _ in tracks:
            label = self.axis.annotate(f'#{tid}', (x, y), xytext=(5, 4), textcoords='offset points',
                                       color='#18803d', fontsize=8, annotation_clip=True)
            self.track_annotations.append(label)
            if vx or vy:
                arrow = self.axis.quiver(x, y, vx, vy, angles='xy', scale_units='xy', scale=2,
                                         color='#18803d', width=0.005, zorder=4)
                self.track_annotations.append(arrow)
