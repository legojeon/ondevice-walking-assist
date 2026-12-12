#!/usr/bin/env python3
"""MOT17 장치 배치 비교 → 발표용 지연 막대 그래프 (Only CPU, Only GPU, 기존 순).

    python3 scripts/plot_latency.py [출력 폴더]   (기본 제출본 pipeline/presentation/assets)

입력 fps 별로 한 장씩: 30 fps = MOT17-02, 04, 09 (회차 9번), 14 fps = MOT17-05 (회차 3번).
발표용 간단판 latency_device.png = 30 fps 결과에서 제목·x축의 fps 표시와 상세 설명을 뺀 것.
막대 값 = 회차별 p50 의 중앙값. 왼쪽: 카메라 → 정렬 결과(검출 + 깊이), 오른쪽: 카메라 → SLM 안내 문장 끝.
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
RES = Path(os.environ.get('RUN_DIR', ROOT / 'results' / 'mot17'))
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[3] / 'pipeline' / 'presentation' / 'assets'
CONFIGS = [('cpu_cpu', 'Only CPU'), ('gpu_gpu', 'Only GPU'), ('npu_gpu', 'Ours (NPU + GPU)')]
SETS = {30: ['02', '04', '09'], 14: ['05']}
# 발표 자료(build_deck.js) 색: 강조 = accent1 파랑, 나머지 회색, 글자 = text / muted
OURS, OTHER, TEXT, MUTED, RULE = '#2E75B6', '#8C95A0', '#222222', '#6B7280', '#E3E7EC'


def collect(seqs, cfg):
    trials = [json.loads(p.read_text()) for s in seqs for p in sorted((RES / f'MOT17-{s}' / cfg).glob('trial*/summary.json'))]
    med = lambda k: statistics.median(t['metrics'][k]['p50'] for t in trials)
    return {'n': len(trials), 'vision_ms': med('frame.camera_to_alignment_ms'), 'slm_s': med('slm.camera_to_end_ms') / 1000,
            'fps': statistics.median(t['aligned_fps'] for t in trials)}


def panel(ax, labels, vals, colors, fmt, title, unit, ref=None):
    """ref: 기준 막대(Ours) 번호. 주면 나머지 막대 안에 기준 대비 몇 배 느린지 적는다"""
    xs = range(len(vals))
    ax.bar(xs, vals, width=0.56, color=colors, zorder=2)
    top = max(vals)
    for x, v in zip(xs, vals):
        ax.annotate(fmt(v), (x, v), xytext=(0, 4), textcoords='offset points', ha='center', va='bottom',
                    fontsize=12, fontweight='bold', color=TEXT)
        if ref is not None and x != ref:  # 막대 안쪽 위에 흰 글자로 (막대 폭 안에 들어가게 두 줄)
            ax.annotate(f'{v / vals[ref]:.1f}×\nslower', (x, v), xytext=(0, -8), textcoords='offset points',
                        ha='center', va='top', fontsize=12, fontweight='bold', color='white', linespacing=1.2)
    ax.set_xticks(list(xs), labels, fontsize=10.5, color=TEXT)
    ax.set_ylim(0, top * 1.18)
    ax.set_ylabel(unit, color=MUTED, fontsize=10)
    ax.set_title(title, loc='left', fontsize=12.5, fontweight='bold', color=TEXT, pad=10)
    ax.grid(axis='y', color=RULE, linewidth=0.8, zorder=0)
    for side in ('top', 'right', 'left'):
        ax.spines[side].set_visible(False)
    ax.spines['bottom'].set_color('#B8C0CA')
    ax.tick_params(axis='y', length=0, labelcolor=MUTED, labelsize=9.5)
    ax.tick_params(axis='x', length=0)


def draw(fps, seqs, path, slide=False):
    """slide=True: 발표용 간단판 (제목에 fps 없음, x축에 처리 fps 없음, 설명 2줄만, SLM 패널에 Ours 대비 배수)"""
    rows = [(name, collect(seqs, cfg)) for cfg, name in CONFIGS]
    labels = [name if slide else f"{name}\n{r['fps']:.1f} fps processed" for name, r in rows]
    colors = [OURS if cfg == 'npu_gpu' else OTHER for cfg, _ in CONFIGS]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.8), dpi=200)
    panel(axes[0], labels, [r['vision_ms'] for _, r in rows], colors, lambda v: f'{v:,.0f} ms',
          'Vision: camera → detections + depth', 'Latency, p50 (ms)')
    ours_idx = [cfg for cfg, _ in CONFIGS].index('npu_gpu')
    panel(axes[1], labels, [r['slm_s'] for _, r in rows], colors, lambda v: f'{v:.1f} s',
          'Guidance: camera → SLM sentence', 'Latency, p50 (s)', ref=ours_idx if slide else None)
    n = rows[0][1]['n']
    title = 'End-to-end latency by device placement'
    ours = 'Ours = vision (YOLOX-S + MiDaS) on NPU, SLM (Qwen3-0.6B Q8_0, llama.cpp) on GPU.'
    if slide:
        note = f'{ours}\nMOT17 at native {fps} FPS, 1280 × 720'
    else:
        title += f' — {fps} fps video input'
        src = ', '.join(f'MOT17-{s}' for s in seqs)
        note = (f'{ours}  fps processed = frames finished per second out of {fps} input.\n'
                f'{src} at native {fps} fps, 1280×720, Rubik Pi 3 (QCS6490). '
                f'Value = median of per-run p50 over {n} runs (60 s each, first 10 s excluded).')
    fig.suptitle(title, x=0.012, ha='left', fontsize=15, fontweight='bold', color=TEXT)
    fig.text(0.012, 0.02, note, fontsize=8.5, color=MUTED, linespacing=1.5)
    fig.tight_layout(rect=(0, 0.09, 1, 0.95), w_pad=3)
    fig.savefig(path, facecolor='white')
    plt.close(fig)
    print(path, {name: {k: round(v, 2) for k, v in r.items()} for name, r in rows})


def main():
    plt.rcParams.update({'font.family': 'DejaVu Sans'})
    OUT.mkdir(parents=True, exist_ok=True)
    for fps, seqs in SETS.items():
        draw(fps, seqs, OUT / f'latency_device_{fps}fps.png')
    draw(30, SETS[30], OUT / 'latency_device.png', slide=True)  # 발표용: 30 fps 결과 간단판

if __name__ == '__main__':
    main()
