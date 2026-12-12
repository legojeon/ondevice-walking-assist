"""person_distance results.csv -> detection_rate.png, distance_error.png"""
import csv
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

session = Path(sys.argv[1])
out = session / "plots"
out.mkdir(exist_ok=True)

rows = list(csv.DictReader(open(session / "results.csv")))
S = {"ToF": {"color": "#257de0", "marker": "o"}, "mmWave": {"color": "#f47230", "marker": "s"}}
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"
data = {k: [r for r in rows if r["sensor"] == k] for k in S}
truths = sorted({float(r["truth_m"]) for r in rows})

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": TEXT,
                     "axes.labelcolor": TEXT2, "xtick.color": TEXT2, "ytick.color": TEXT2,
                     "axes.edgecolor": GRID, "axes.spines.top": False, "axes.spines.right": False})


def style(ax):
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)


BOX = dict(fc="white", ec="none", pad=1.2, alpha=0.9)  # 라벨이 선 위에 와도 읽히게


def num(v):
    return float(v) if v not in ("", None) else float("nan")


# ---- 1) detection rate: 센서별 꺾은선
fig, ax = plt.subplots(figsize=(7.5, 4.2), dpi=160)
for k, s in S.items():
    xs = [float(r["truth_m"]) for r in data[k]]
    vals = [100 * float(r["detection_rate"]) for r in data[k]]
    ax.plot(xs, vals, marker=s["marker"], color=s["color"], linewidth=2.2, markersize=7, label=k, zorder=3)
    for x, v in zip(xs, vals):
        # 같은 거리에서 값이 더 높은 센서는 위, 낮은 센서는 아래에 라벨 (같으면 mmWave 위)
        other = [100 * float(r["detection_rate"]) for o in S if o != k for r in data[o] if float(r["truth_m"]) == x]
        above = v > other[0] if other and other[0] != v else k == "mmWave"
        ax.annotate(f"{v:.0f}%" if v >= 1 or v == 0 else f"{v:.1f}%", (x, v), xytext=(0, 13 if above else -13),
                    textcoords="offset points", ha="center", va="center", fontsize=8.5, color=s["color"],
                    fontweight="bold", bbox=BOX)
ax.set_xticks(truths, [f"{t:.1f} m" for t in truths])
ax.set_xlim(truths[0] - 0.3, truths[-1] + 0.3)
ax.set_ylim(-10, 112)
ax.set_yticks(range(0, 101, 25), [f"{v}%" for v in range(0, 101, 25)])
ax.set_xlabel("Ground-truth distance (sensor face to body front)")
ax.set_ylabel("Detection rate (frames with person)")
ax.set_title("Person detection rate by distance", loc="left", fontsize=12, fontweight="bold", pad=22)
ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2, frameon=False, fontsize=9, handlelength=2, borderaxespad=0.1)
style(ax)
fig.tight_layout()
fig.savefig(out / "detection_rate.png")

# ---- 2) distance error: 평균 오차 꺾은선 + ±1 SD 막대 (검출 없는 거리는 선을 끊음)
fig, ax = plt.subplots(figsize=(7.5, 4.4), dpi=160)
ax.axhline(0, color="#999999", linewidth=1, zorder=1)
for i, (k, s) in enumerate(S.items()):
    off = (i - 0.5) * 0.08  # 같은 거리에서 SD 막대가 겹치지 않게 살짝 옮김
    xs = [float(r["truth_m"]) + off for r in data[k]]
    bias = [num(r["bias_mm"]) for r in data[k]]
    n_det = [round(int(r["frames"]) * float(r["detection_rate"])) for r in data[k]]
    # 검출 5프레임 미만은 SD가 의미 없어 막대를 그리지 않음
    std = [num(r["std_mm"]) if n >= 5 else 0 for r, n in zip(data[k], n_det)]
    ax.errorbar(xs, bias, yerr=std, fmt="-" + s["marker"], markersize=7, mew=2, color=s["color"], linewidth=2.2,
                elinewidth=1.4, capsize=4, zorder=2, label=k)
    side = -1 if k == "ToF" else 1
    for x, b, r in zip(xs, bias, data[k]):
        if b != b:  # 검출 없음
            continue
        n = round(int(r["frames"]) * float(r["detection_rate"]))
        weak = n < 5  # 검출 프레임이 너무 적어 믿기 어려움
        if weak:
            ax.plot(x, b, s["marker"], color=s["color"], mfc="white", mew=2, markersize=7, zorder=3)
        ax.annotate(f"{b:+.0f}" + (f"\n(n={n})" if weak else ""), (x, b), xytext=(12 * side, 0), textcoords="offset points",
                    ha="right" if side < 0 else "left", va="center", fontsize=8, color=s["color"], fontweight="bold",
                    bbox=BOX, zorder=4)
ax.plot([], [], "o", color="#999999", mfc="white", mew=2, markersize=7, label="< 5 detected frames (no SD bar)")
ax.set_xticks(truths, [f"{t:.1f} m" for t in truths])
ax.set_xlim(truths[0] - 0.35, truths[-1] + 0.35)
ax.set_xlabel("Ground-truth distance (sensor face to body front)")
ax.set_ylabel("Error, measured - truth (mm)")
ax.set_title("Distance error by distance (mean ± 1 SD over frames)", loc="left", fontsize=12, fontweight="bold", pad=22)
ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=3, frameon=False, fontsize=9, handlelength=2, borderaxespad=0.1)
style(ax)
fig.tight_layout()
fig.savefig(out / "distance_error.png")
print(out / "detection_rate.png")
print(out / "distance_error.png")
