"""docs/images/final26.png from results/final/final26.json and results/RESULTS_pillar1_run1.txt. No number typed by hand.

    python docs/make_final26_fig.py
"""
import json, re
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
R = json.loads((ROOT / "results/final/final26.json").read_text())["mlb"]
T = (ROOT / "results/RESULTS_pillar1_run1.txt").read_text()
plt.rcParams["font.family"], plt.rcParams["axes.unicode_minus"] = "WenQuanYi Zen Hei", False
GREY, BLUE, ORANGE, INK = "#a8a8a8", "#257de0", "#f47230", "#191919"


def old(code):
    m = re.search(rf"^{code} .*?n=(\d+) C=([\d.]+) A=([\d.]+) B=([\d.]+)", T, re.M)
    return dict(n=int(m[1]), C=float(m[2]), A=float(m[3]), B=float(m[4]))


fig, axes = plt.subplots(2, 2, figsize=(10, 6.2), dpi=110)
for row, (role, code, lab, names) in enumerate((("bat", "H1", "打者の打撃（OPS、リーグ平均＝1）", ("結果：wOBA", "中身：打球の質（xwOBA）")),
                                              ("pit", "H2", "投手の三振率－四球率", ("結果：三振率－四球率", "中身：空振り・見逃し（CSW%）")))):
    now, was = R[role]["primary"], old(code)
    top = max(max(d[k] for k in "CAB") for d in (now, was))
    for ax, d, when in ((axes[row][0], was, "2016〜2025 年に来た選手"), (axes[row][1], now, "2026 年に来た選手（先に予測を固定）")):
        for i, (k, name, col) in enumerate((("C", "全員を平均と予想", GREY), ("A", names[0], BLUE), ("B", names[1], ORANGE))):
            ax.barh(2 - i, d[k], color=col, height=0.62)
            ax.text(d[k] + top * 0.02, 2 - i, f"{d[k]:.3f}", va="center", fontsize=11, color=INK)
        ax.set_yticks([2, 1, 0], ["全員を平均と予想", *names] if ax is axes[row][0] else ["", "", ""], fontsize=10.5)
        ax.set_xlim(0, top * 1.2)
        ax.set_xticks([])
        ax.tick_params(length=0)
        ax.set_title(f"{when}　{d['n']} 人", fontsize=11, loc="left", color=INK)
        for s in ("top", "right", "bottom"):
            ax.spines[s].set_visible(False)
    axes[row][0].text(0, 3.02, lab, fontsize=13, color=INK, fontweight="bold")
fig.suptitle("来日 1 年目をどれだけ外したか（棒が短いほど当たっている）", fontsize=15, x=0.01, ha="left")
fig.text(0.01, 0.012, "平均の外れ方。右の列は 6 人と 9 人だけなので、「たまたま」と区別しにくい。\n"
         "results/final/final26.json、results/RESULTS_pillar1_run1.txt から描画。出典：Baseball Savant（MLBAM）、npb.jp、baseball-data.com", fontsize=8.5, color="#555555")
fig.tight_layout(rect=(0, 0.06, 1, 0.96), h_pad=2.4)
fig.savefig(ROOT / "docs/images/final26.png")
