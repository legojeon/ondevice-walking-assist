"""Render a TI range-azimuth detection matrix in sensor coordinates."""

from base64 import b64decode
from math import hypot

from matplotlib import patheffects

import numpy as np


class RangeAzimuthPlot:
    def __init__(self, axis, profile, max_range):
        self.axis = axis
        self.max_range = max_range
        self.azimuth_bins = int(profile['sigProcChainCfg'][0])
        self.fov = np.deg2rad(np.asarray(profile['aoaFovCfg'][:2], dtype=float))
        sample_rate = 100e6 / float(profile['chirpComnCfg'][0])
        range_fft = int(profile['chirpComnCfg'][3])
        slope = abs(float(profile['chirpTimingCfg'][3])) * 1e12
        self.range_step = 299792458 * sample_rate / (2 * slope * range_fft)
        self.range_bias = float(profile['compRangeBiasAndRxChanPhase'][0])
        lateral = max_range * np.sin(self.fov)
        axis.set(xlabel='Lateral x (m)', ylabel='Forward y (m)', xlim=lateral,
                 ylim=(0, max_range), title='Range–azimuth heatmap')
        axis.set_aspect('equal')
        axis.set_facecolor('#f1f5f9')
        axis.plot(0, 0, '^', color='#0f172a', markersize=6, zorder=3, clip_on=False)
        self.message = axis.text(0.5, 0.5, 'Waiting for radar frames', ha='center', va='center',
                                 transform=axis.transAxes)
        self.detections = axis.scatter([], [], s=32, facecolors='none', edgecolors='white',
                                       linewidths=1.25, zorder=4, label='CFAR detections')
        self.detections.set_path_effects([patheffects.withStroke(linewidth=2.8, foreground='#17212b')])
        axis.legend(loc='upper right', fontsize=8)
        self.mesh = None
        self.shape = None
        self.colorbar = None

    def update(self, frame):
        positions = [(point['x'], hypot(point['y'], point['z']))
                     for point in frame['detected_points'].values()
                     if point['y'] >= 0 and hypot(point['x'], point['y'], point['z']) <= self.max_range]
        self.detections.set_offsets(np.asarray(positions).reshape(-1, 2))
        heatmaps = frame.get('range_azimuth', {})
        mode = 'major' if 'major' in heatmaps else 'minor'
        payload = b64decode(heatmaps.get(mode, ''))
        if not payload or len(payload) % (4 * self.azimuth_bins):
            if self.mesh is not None:
                self.mesh.set_visible(False)
            self.axis.set_title('Range–azimuth heatmap')
            self.message.set_text('No heatmap in this frame')
            self.message.set_visible(True)
            return

        matrix = np.frombuffer(payload, dtype='<u4').reshape(-1, self.azimuth_bins)
        if self.shape != matrix.shape:
            self._set_grid(matrix.shape)
        # TI's DOA matrix is already in increasing signed azimuth-bin order.
        view = matrix[:self.visible_ranges, self.visible_azimuth]
        levels = 20 * np.log10(np.maximum(view, 1))
        # Subtract the angular median at each range to suppress full-width range bands.
        levels -= np.median(levels, axis=1, keepdims=True)
        self.mesh.set_array(np.pad(levels, 1, mode='edge'))
        self.mesh.set_visible(True)
        self.message.set_visible(False)
        self.axis.set_title(f'Range–azimuth heatmap · {mode} motion')

    def _set_grid(self, shape):
        if self.mesh is not None:
            self.mesh.remove()
        self.shape = shape
        range_bins, azimuth_bins = shape
        range_edges = (np.arange(range_bins + 1) - 0.5) * self.range_step - self.range_bias
        range_edges = np.maximum(range_edges, 0)
        self.visible_ranges = min(range_bins, np.searchsorted(range_edges[1:], self.max_range) + 1)
        max_range = min(range_edges[self.visible_ranges], self.max_range)
        range_centers = np.arange(self.visible_ranges) * self.range_step - self.range_bias
        radii = np.r_[0, np.clip(range_centers, 0, max_range), max_range]

        # A half-wavelength array maps the signed index k to sin(azimuth) = 2k/N.
        sin_centers = 2 * np.arange(-azimuth_bins // 2, azimuth_bins // 2) / azimuth_bins
        sin_edges = np.r_[sin_centers, 1.0] - 1 / azimuth_bins
        left, right = np.sin(self.fov)
        start = np.searchsorted(sin_edges[1:], left, side='right')
        end = np.searchsorted(sin_edges[:-1], right, side='left')
        self.visible_azimuth = slice(start, end)
        sines = np.r_[left, np.clip(sin_centers[start:end], left, right), right]
        x = radii[:, None] * sines
        y = radii[:, None] * np.sqrt(1 - sines ** 2)
        self.mesh = self.axis.pcolormesh(x, y, np.zeros_like(x), cmap='jet', vmin=0, vmax=8,
                                        shading='gouraud')
        if self.colorbar is None:
            self.colorbar = self.axis.figure.colorbar(self.mesh, ax=self.axis, shrink=0.75,
                                                       pad=0.03, label='Above range-bin background (dB)')
        else:
            self.colorbar.update_normal(self.mesh)
