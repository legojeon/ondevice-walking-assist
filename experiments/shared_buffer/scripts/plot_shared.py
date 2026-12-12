#!/usr/bin/env python3
"""공유 버퍼 사용/미사용 단계별 지연 → 가로 막대 그래프 (발표용).

    python3 scripts/plot_shared.py [출력 파일]   (기본 제출본 pipeline/presentation/assets/latency_shared_buffer_grouped.png)

값 = MOT17-02, 04, 05, 09 의 회차 12번 각각의 p50 을 모아 중앙값. 단계별 값은 서로 겹치는 구간이 있어 (YOLOX·MiDaS 가
동시에 돌아감) 더해도 전체와 같지 않으므로 누적 막대가 아니라 단계마다 따로 놓는다. 맨 아래는 카메라 → 정렬 전체.
"""
import json
import os
import statistics
import sys
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
RES = Path(os.environ.get('RUN_DIR', ROOT / 'results' / 'shared'))
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else \
    Path(__file__).resolve().parents[3] / 'pipeline' / 'presentation' / 'assets' / 'latency_shared_buffer_grouped.png'
SEQS = ['02', '04', '05', '09']
STAGES = [  # (이름, 지표 키) — 파이프라인 순서
    ('Buffer staging\n(copy, + NV12→RGB when off)', 'frame.staging_ms'),
    ('Preprocess: YOLOX-S', 'model.yolox.preprocess_ms'),
    ('Preprocess: MiDaS', 'model.midas.preprocess_ms'),
    ('NPU execute: YOLOX-S', 'model.yolox.exec_ms'),
    ('NPU execute: MiDaS', 'model.midas.exec_ms'),
    ('Total: camera → alignment', 'frame.camera_to_alignment_ms'),
]
SERIES = [('shared', 'Shared buffers (Ours: rpcmem + QNN memhandle)', '#2E75B6'),
          ('noshared', 'No shared buffers (heap + QNN copy per run)', '#8C95A0')]
TEXT, MUTED, RULE = '#222222', '#6B7280', '#E3E7EC'
HIGHLIGHT = 'frame.staging_ms'


def collect(cfg):
    sums = [json.loads(p.read_text()) for s in SEQS for p in sorted((RES / f'MOT17-{s}' / cfg).glob('trial*/summary.json'))]
    return len(sums), {k: statistics.median(t['metrics'][k]['p50'] for t in sums) for _, k in STAGES}


def main():
    plt.rcParams.update({'font.family': 'DejaVu Sans'})
    data = {cfg: collect(cfg) for cfg, _, _ in SERIES}
    n = data['shared'][0]
    fig, ax = plt.subplots(figsize=(11, 5.6), dpi=200)
    h, gap = 0.36, 0.04
    ys = []
    for i, (label, key) in enumerate(STAGES):
        y = -(i + (0.6 if i == len(STAGES) - 1 else 0))  # 전체 행은 조금 띄움
        ys.append(y)
        for j, (cfg, _, color) in enumerate(SERIES):
            v = data[cfg][1][key]
            yy = y + (h + gap) / 2 * (-1 if j == 0 else 1) * -1
            ax.barh(yy, v, height=h, color=color, zorder=2)
            ax.annotate(f'{v:.1f}', (v, yy), xytext=(4, 0), textcoords='offset points', va='center',
                        fontsize=9.5, color=TEXT)
        d = data['noshared'][1][key] - data['shared'][1][key]
        hl = key in (HIGHLIGHT, 'frame.camera_to_alignment_ms')
        ax.annotate(f'{d:+.1f} ms'.replace('+0.0', '0.0').replace('-0.0', '0.0').replace('-', '−'), (1.0, y), xycoords=('axes fraction', 'data'), xytext=(8, 0),
                    textcoords='offset points', va='center', ha='left', fontsize=11.5 if hl else 10,
                    fontweight='bold' if hl else 'normal', color=TEXT if hl else MUTED)
    ax.axhline((ys[-2] + ys[-1]) / 2, color='#B8C0CA', linewidth=0.8, xmin=-0.3, clip_on=False)
    ax.set_yticks(ys, [l for l, _ in STAGES], fontsize=10.5, color=TEXT)
    for t, (_, key) in zip(ax.get_yticklabels(), STAGES):
        if key in (HIGHLIGHT, 'frame.camera_to_alignment_ms'):
            t.set_fontweight('bold')
    ax.set_ylim(ys[-1] - 0.6, 0.6)
    top = max(max(d[1].values()) for d in data.values())
    ax.set_xlim(0, top * 1.1)
    ax.set_xlabel('Latency, p50 (ms)', color=MUTED, fontsize=10)
    ax.annotate('Off − On', (1.0, 0.6), xycoords=('axes fraction', 'data'), xytext=(8, 0), textcoords='offset points',
                va='center', ha='left', fontsize=9.5, color=MUTED)
    ax.grid(axis='x', color=RULE, linewidth=0.8, zorder=0)
    for side in ('top', 'right', 'left'):
        ax.spines[side].set_visible(False)
    ax.spines['bottom'].set_color('#B8C0CA')
    ax.tick_params(axis='y', length=0)
    ax.tick_params(axis='x', length=0, labelcolor=MUTED, labelsize=9.5)
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for _, _, c in SERIES]
    fig.legend(handles, [l for _, l, _ in SERIES], loc='upper left', bbox_to_anchor=(0.012, 0.925), ncol=2,
               frameon=False, fontsize=10, labelcolor=TEXT, handlelength=1.2)
    fig.suptitle('Where shared buffers save time: per-stage latency', x=0.012, ha='left', fontsize=15,
                 fontweight='bold', color=TEXT)
    fig.text(0.012, 0.02,
             'Without shared buffers the full frame is converted NV12→RGB on the CPU and QNN copies inputs/outputs on every execute.\n'
             f'MOT17-02, 04, 05, 09 at native FPS, 1280 × 720, Rubik Pi 3 (QCS6490). '
             f'Value = median of per-run p50 over {n} runs per setting.\n'
             'Stages overlap (YOLOX and MiDaS run concurrently), so they do not sum to the total.',
             fontsize=8, color=MUTED, linespacing=1.5)
    fig.subplots_adjust(left=0.245, right=0.84, top=0.8, bottom=0.2)
    fig.savefig(OUT, facecolor='white')
    plt.close(fig)
    print(OUT, {cfg: (d[0], {k: round(v, 2) for k, v in d[1].items()}) for cfg, d in data.items()})


if __name__ == '__main__':
    main()
