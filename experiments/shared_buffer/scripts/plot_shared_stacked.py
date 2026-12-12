#!/usr/bin/env python3
"""공유 버퍼 사용/미사용 카메라 → 정렬 지연을 단계별로 쌓은 가로 막대 (발표용, 평균 기준).

    python3 scripts/plot_shared_stacked.py [출력 파일]   (기본 제출본 pipeline/presentation/assets/latency_shared_buffer.png)

평균은 같은 프레임들에 대해 더하면 전체와 정확히 맞으므로 (p50 은 안 맞음) 평균을 쓴다.
값 = MOT17-02, 04, 05, 09 회차 12번의 전체 프레임 평균 (회차별 평균을 프레임 수로 가중).
  버퍼 준비  = frame.staging_ms (카메라 버퍼 복사, 미사용 시 + 프레임 전체 NV12→RGB)
  전처리     = frame.wait_and_preprocess_ms (YOLOX·MiDaS 전처리 병렬, 둘 다 끝날 때까지)
  NPU 실행   = 카메라→모델 끝 − 버퍼 준비 − 전처리 (YOLOX·MiDaS 실행·후처리, 프레임 전달 포함)
  정렬       = 카메라→정렬 − 카메라→모델 끝
"""
import json
import os
import sys
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
RES = Path(os.environ.get('RUN_DIR', ROOT / 'results' / 'shared'))
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else \
    Path(__file__).resolve().parents[3] / 'pipeline' / 'presentation' / 'assets' / 'latency_shared_buffer.png'
SEQS = ['02', '04', '05', '09']
BARS = [('shared', 'Ours\n(shared buffers)'), ('noshared', 'No shared\nbuffers')]  # 위 → 아래
# (이름, 색) — 복사 단계만 강조색, 나머지는 회색 단계
SEGS = [('Align', '#8C95A0'), ('NPU execute', '#C9CED5'), ('Preprocess', '#A9B1BB'), ('Buffer copy', '#2E75B6')]  # 왼쪽 → 오른쪽
TEXT, MUTED, RULE = '#222222', '#6B7280', '#E3E7EC'
KEYS = ['frame.staging_ms', 'frame.wait_and_preprocess_ms', 'frame.camera_to_models_done_ms', 'frame.camera_to_alignment_ms']


def collect(cfg):
    ts = [json.loads(p.read_text())['metrics'] for s in SEQS for p in sorted((RES / f'MOT17-{s}' / cfg).glob('trial*/summary.json'))]
    m = {k: sum(t[k]['mean'] * t[k]['n'] for t in ts) / sum(t[k]['n'] for t in ts) for k in KEYS}
    st, pre, done, c2a = (m[k] for k in KEYS)
    return len(ts), [c2a - done, done - st - pre, pre, st]  # SEGS 순서


def main():
    plt.rcParams.update({'font.family': 'DejaVu Sans'})
    data = {cfg: collect(cfg) for cfg, _ in BARS}
    fig, ax = plt.subplots(figsize=(11, 4.6), dpi=200)
    ys = [1, 0]
    h = 0.42
    edges = {}
    for (cfg, _), y in zip(BARS, ys):
        left = 0.0
        edges[cfg] = []
        for (name, color), v in zip(SEGS, data[cfg][1]):
            ax.barh(y, v, left=left, height=h, color=color, edgecolor='white', linewidth=2, zorder=2)
            dark = color == '#2E75B6'
            ax.text(left + v / 2, y, f'{v:.1f}', ha='center', va='center', fontsize=11,
                    fontweight='bold' if color == '#2E75B6' else 'normal', color='white' if dark else TEXT, zorder=3)
            left += v
            edges[cfg].append(left)
        ax.annotate(f'{left:.1f} ms', (left, y), xytext=(8, 0), textcoords='offset points', va='center',
                    fontsize=12.5, fontweight='bold', color=TEXT)
    # 두 막대의 같은 단계 경계를 점선으로 이음: 복사 뒤 단계들은 폭이 같고 통째로 밀리기만 함
    top_cfg, bot_cfg = BARS[0][0], BARS[1][0]
    for a, b in zip(edges[top_cfg], edges[bot_cfg]):
        ax.plot([a, b], [ys[0] - h / 2, ys[1] + h / 2], color='#B8C0CA', linewidth=1, linestyle=(0, (3, 3)), zorder=1)
    # 복사 단계(맨 오른쪽) 차이: 앞 단계들은 경계가 거의 같아서 끝점 차이 = 복사 차이
    s0, s1 = sum(data['shared'][1]), sum(data['noshared'][1])
    ya = ys[1] - h / 2 - 0.12
    ax.annotate('', (s0, ya), (s1, ya), arrowprops=dict(arrowstyle='<->', color=TEXT, linewidth=1.2, shrinkA=0, shrinkB=0))
    ax.text((s0 + s1) / 2, ya - 0.05, f'+{s1 - s0:.1f} ms', ha='center', va='top', fontsize=12, fontweight='bold', color=TEXT)
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for _, c in SEGS]
    fig.legend(handles, [nm for nm, _ in SEGS], loc='upper left', bbox_to_anchor=(0.012, 0.9),
               ncol=4, frameon=False, fontsize=10.5, labelcolor=TEXT, handlelength=1.2, columnspacing=1.8)
    ax.set_yticks(ys, [l for _, l in BARS], fontsize=10.5, color=TEXT)
    ax.get_yticklabels()[0].set_fontweight('bold')
    tot = [sum(data[c][1]) for c, _ in BARS]
    ax.set_ylim(-0.75, 1.45)
    ax.set_xlim(0, max(tot) * 1.12)
    ax.set_xlabel('Camera → alignment latency, mean (ms)', color=MUTED, fontsize=10)
    ax.grid(axis='x', color=RULE, linewidth=0.8, zorder=0)
    for side in ('top', 'right', 'left'):
        ax.spines[side].set_visible(False)
    ax.spines['bottom'].set_color('#B8C0CA')
    ax.tick_params(axis='y', length=0)
    ax.tick_params(axis='x', length=0, labelcolor=MUTED, labelsize=9.5)
    fig.suptitle('Latency with and without shared buffers', x=0.012, ha='left', fontsize=15,
                 fontweight='bold', color=TEXT)
    fig.text(0.012, 0.02, 'Ours = camera frame and NPU tensors in shared memory (rpcmem + QNN memhandle).\n'
             'MOT17 at native FPS, 1280 × 720', fontsize=8.5, color=MUTED, linespacing=1.5)
    fig.subplots_adjust(left=0.13, right=0.97, top=0.8, bottom=0.21)
    fig.savefig(OUT, facecolor='white')
    plt.close(fig)
    print(OUT, {c: [round(v, 2) for v in d[1]] for c, d in data.items()})


if __name__ == '__main__':
    main()
