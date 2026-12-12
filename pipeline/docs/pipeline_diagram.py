"""docs/pipeline.svg 생성: 파이프라인 흐름과 공유 버퍼 위치 (간단 버전).  python3 docs/pipeline_diagram.py [--preview out.png]"""
import sys
from pathlib import Path
from xml.sax.saxutils import escape

W, H = 1580, 500
INK, MUTED, LINE = '#1f2328', '#5f6670', '#8a9099'
BLUE, BLUE_BG = '#257de0', '#e3effc'      # rpcmem (CPU↔HTP 공유)
ORANGE, ORANGE_BG = '#f47230', '#fdeee6'  # 카메라 dma-buf
GRAY_BG, PANEL = '#eef0f3', '#f7f8fa'
FONT = "'Noto Sans KR','Malgun Gothic','Apple SD Gothic Neo',system-ui,sans-serif"
P, OVER = [], []  # primitives, 넘친 글자


def tw(s, size):  # 대략적인 글자 폭 (한글 1em, 그 외 0.58em)
    return sum(size if ord(c) > 0x1100 else 0.58 * size for c in s)


def text(x, y, s, size=12, weight=400, color=INK, anchor='start', box=None):
    if box is not None:
        if tw(s, size) > box:
            OVER.append(f'{tw(s, size):.0f} > {box}: {s}')
    P.append(('text', x, y, s, size, weight, color, anchor))


def rect(x, y, w, h, fill='#fff', stroke=LINE, dash=False, rx=6, sw=1.2):
    P.append(('rect', x, y, w, h, fill, stroke, dash, rx, sw))


def arrow(pts, color=INK, dash=False, sw=1.6, head=True, both=False):
    P.append(('line', pts, color, dash, sw, head, both))


def box(x, y, w, h, title, lines=(), stroke=LINE, fill='#fff', dash=False, size=12, tcolor=INK):
    rect(x, y, w, h, fill, stroke, dash)
    text(x + 10, y + 20, title, 13, 700, tcolor, box=w - 16)
    for i, s in enumerate(lines):
        text(x + 10, y + 40 + i * 18, s, size, 400, MUTED if dash else INK, box=w - 16)


def chip(x, y, w, s, kind):
    stroke, fill = {'rpc': (BLUE, BLUE_BG), 'dma': (ORANGE, ORANGE_BG), 'heap': (LINE, GRAY_BG)}[kind]
    rect(x, y, w, 26, fill, stroke, rx=4)
    text(x + w / 2, y + 17, s, 11, 600, INK, 'middle', box=w - 8)


def panel(x, y, w, h, title):
    rect(x, y, w, h, PANEL, '#d9dde3', rx=10)
    text(x + 14, y + 24, title, 15, 700, INK)


# ---------------------------------------------------------------- 제목
text(24, 38, 'rubikpi-multimodel-v2 파이프라인과 공유 버퍼', 22, 700)
text(24, 62, '1280×720 14 fps · 슬롯 2개 · FFNet 꺼짐 · ①–⑥ = 버퍼를 건네는 지점', 13, 400, MUTED)

Y, BH = 100, 70   # 윗줄 상자
MID = Y + BH / 2


def node(x, w, title, sub, y=Y, h=BH, stroke=LINE, dash=False):
    rect(x, y, w, h, '#fff', stroke, dash)
    text(x + w / 2, y + (28 if sub else h / 2 + 5), title, 14, 700, INK, 'middle', box=w - 12)
    if sub:
        text(x + w / 2, y + 50, sub, 11.5, 400, MUTED, 'middle', box=w - 12)


def on_line(cx, cy, w, s, kind):
    chip(cx - w / 2, cy - 13, w, s, kind)


node(30, 160, '카메라', 'qtiqmmfsrc', stroke=ORANGE)
node(340, 180, '슬롯 풀 · dispatcher', '슬롯 2개, 최신 프레임 우선')
node(670, 200, '모델 워커', 'YOLOX · MiDaS')
node(1020, 200, '정렬 스레드', '거리 · 추적 · 움직임')
arrow([(190, MID), (340, MID)], ORANGE)
on_line(265, MID, 136, '① dma-buf 매핑만', 'dma')
arrow([(520, MID), (670, MID)])
on_line(595, MID, 136, '② 1회 복사 1.38 MB', 'heap')
arrow([(870, MID), (1020, MID)])
text(945, MID - 8, '검출 · 깊이', 11.5, 600, MUTED, 'middle')

# 출력 3개
outs = [(56, 'CPU 긴급 → [CPU]', ORANGE, False), (113, 'SLM (GPU) → [SLM]', BLUE, False), (170, '미리보기 (--demo)', LINE, True)]
for y, title, stroke, dash in outs:
    node(1380, 180, title, None, y=y, h=44, stroke=stroke, dash=dash)
    arrow([(1300, MID), (1300, y + 22), (1380, y + 22)], dash=True)
arrow([(1220, MID), (1300, MID)], head=False, dash=True)
on_line(1302, 236, 150, '⑥ Snapshot 포인터 공유', 'heap')

# NPU 와 rpcmem
node(670, 200, 'NPU (HTP)', 'QNN execute', y=300)
arrow([(770, Y + BH), (770, 300)], BLUE, both=True)
on_line(770, 235, 170, 'rpcmem 입력 · 출력', 'rpc')
text(660, 214, '③ 전처리가 입력에 바로 씀', 12, 400, INK, 'end')
text(660, 240, '④ HTP가 직접 읽고 씀 (복사 없음)', 12, 400, INK, 'end')
text(660, 266, '⑤ 후처리가 출력에서 바로 읽음', 12, 400, INK, 'end')

# 센서
node(1020, 92, 'ToF', '10 Hz', y=300)
node(1128, 92, '레이더', 'pipe', y=300)
arrow([(1066, 300), (1066, Y + BH)])
arrow([(1174, 300), (1174, Y + BH)])

# 범례
rect(16, 400, 1548, 84, PANEL, '#d9dde3', rx=10)
chip(32, 416, 120, '카메라 dma-buf', 'dma')
text(162, 434, 'cam-server 소유, CPU는 매핑만', 12)
chip(420, 416, 90, 'rpcmem', 'rpc')
text(520, 434, 'CPU↔NPU 공유. 슬롯마다 시작 때 QNN에 1회 등록 후 재사용', 12)
chip(1000, 416, 90, 'CPU 힙', 'heap')
text(1100, 434, '일반 캐시 메모리', 12)
text(32, 468, 'rpcmem 합계: 슬롯 2개 × (YOLOX 1.28 MB + MiDaS 262 KB) = 3.08 MB  ·  '
     'SceneSnapshot은 긴급·SLM·미리보기가 복사 없이 같이 읽음', 12.5, 600)


# ---------------------------------------------------------------- 출력
def svg():
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{FONT}">',
           '<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
           '<path d="M0,0 L10,5 L0,10 z" fill="context-stroke"/></marker></defs>', f'<rect width="{W}" height="{H}" fill="#fff"/>']
    for p in P:
        if p[0] == 'rect':
            _, x, y, w, h, fill, stroke, dash, rx, sw = p
            out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" '
                       f'stroke-width="{sw}"{" stroke-dasharray=\"5 4\"" if dash else ""}/>')
        elif p[0] == 'text':
            _, x, y, s, size, weight, color, anchor = p
            out.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}" '
                       f'text-anchor="{anchor}" xml:space="preserve">{escape(s)}</text>')
        else:
            _, pts, color, dash, sw, head, both = p
            d = ' '.join(f'{x},{y}' for x, y in pts)
            out.append(f'<polyline points="{d}" fill="none" stroke="{color}" stroke-width="{sw}"'
                       f'{" stroke-dasharray=\"6 4\"" if dash else ""}{" marker-end=\"url(#a)\"" if head else ""}'
                       f'{" marker-start=\"url(#a)\"" if both else ""}/>')
    out.append('</svg>')
    return '\n'.join(out)


def preview(path):  # 레이아웃 확인용 (보드에 한글 폰트가 없어 글자는 네모로 보임)
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W), ax.set_ylim(H, 0), ax.axis('off')
    for p in P:
        if p[0] == 'rect':
            _, x, y, w, h, fill, stroke, dash, rx, sw = p
            ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f'round,pad=0,rounding_size={rx}', fc=fill, ec=stroke,
                                        lw=sw, ls='--' if dash else '-'))
        elif p[0] == 'text':
            _, x, y, s, size, weight, color, anchor = p
            ax.text(x, y, s, fontsize=size * 0.72, color=color, ha={'start': 'left', 'middle': 'center', 'end': 'right'}[anchor],
                    va='baseline', fontweight='bold' if weight >= 600 else 'normal')
        else:
            _, pts, color, dash, sw, head, both = p
            xs, ys = zip(*pts)
            ax.plot(xs, ys, color=color, lw=sw, ls='--' if dash else '-')
            if head:
                ax.annotate('', xy=pts[-1], xytext=pts[-2], arrowprops=dict(arrowstyle='-|>', color=color, lw=sw))
    fig.savefig(path)


if __name__ == '__main__':
    if OVER:
        sys.exit('글자가 상자를 넘침:\n' + '\n'.join(OVER))
    out = Path(__file__).with_name('pipeline.svg')
    out.write_text(svg(), encoding='utf-8')
    print(out)
    if len(sys.argv) > 2 and sys.argv[1] == '--preview':
        preview(sys.argv[2])
