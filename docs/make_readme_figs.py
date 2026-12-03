"""README figures, drawn only from committed result files (no raw data).

    python docs/make_readme_figs.py      # run from the repo root

Reads results/RESULTS_pillar1_run1.txt (the one registered run of pillar 1) and
writes docs/images/pillar1_error.png: for each NPB first-season outcome, how much
smaller the cross-validated mean absolute error is than predicting the average
(constant), for the MLB result measure and the MLB process measure.
"""
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "results" / "RESULTS_pillar1_run1.txt"
OUT = ROOT / "docs" / "images" / "pillar1_error.png"

for f in font_manager.findSystemFonts():
    if "wqy-zenhei" in f.lower():
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
        break
plt.rcParams["axes.unicode_minus"] = False

# outcome code in the results file -> (label, result measure, process measure)
ROWS = [
    ("H1", "打者  OPS（リーグ比）", "wOBA", "xwOBA"),
    ("Y2", "打者  三振率", "MLB 三振率", "空振り率"),
    ("Y3", "打者  四球率", "MLB 四球率", "ボール球スイング率"),
    ("Y4", "打者  本塁打率", "MLB 本塁打率", "バレル率"),
    ("H2", "投手  K-BB%", "MLB K-BB%", "CSW%"),
    ("P2", "投手  防御率（リーグ比）", "FIP の分子", "被 xwOBA"),
    ("P3", "投手  被本塁打率", "MLB 被本塁打率", "被バレル率"),
]

text = SRC.read_text(encoding="utf-8")
vals = {}
for code, *_ in ROWS:
    m = re.search(rf"^{code}(?: Y1 OPS_rel| P1 K-BB%)?\s+n=(\d+) C=([\d.]+) A=([\d.]+) B=([\d.]+)",
                  text, re.M)
    assert m, code
    n, c, a, b = int(m[1]), float(m[2]), float(m[3]), float(m[4])
    vals[code] = (n, c, a, b)

BLUE, ORANGE, INK, MUTED = "#257de0", "#f47230", "#191919", "#666666"
fig, ax = plt.subplots(figsize=(8, 7.2), dpi=150)
h = 0.36
ylabels = []
for i, (code, label, a_name, b_name) in enumerate(ROWS):
    n, c, a, b = vals[code]
    ra, rb = 100 * (c - a) / c, 100 * (c - b) / c   # % smaller error than the constant
    y = len(ROWS) - 1 - i
    for dy, r, col, name in ((h / 2 + 0.02, ra, BLUE, a_name), (-h / 2 - 0.02, rb, ORANGE, b_name)):
        ax.barh(y + dy, r, height=h, color=col)
        # labels of negative bars go right of zero so they never hit the row names
        ax.text(max(r, 0) + 0.4, y + dy, f"{r:+.1f}%  {name}",
                va="center", ha="left", fontsize=8.5, color=INK)
    ylabels.append(f"{label}\n(n={n})")
ax.set_yticks(range(len(ROWS)))
ax.set_yticklabels(ylabels[::-1], fontsize=9.5)
ax.axvline(0, color=MUTED, lw=1)
ax.set_xlim(-7, 32)
ax.set_xlabel("「平均値で予想」より誤差が何 % 小さいか（右ほど良い）", fontsize=9.5)
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
ax.tick_params(axis="y", length=0)
ax.grid(axis="x", color="#e5e5e5", lw=0.6)
ax.set_axisbelow(True)
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=BLUE, label="MLB の結果指標"), Patch(color=ORANGE, label="MLB の過程指標（Statcast）")],
          loc="upper right", fontsize=9, frameon=False)
fig.suptitle("MLB 時代の数字で来日 1 年目はどこまで当たる？\n三振・四球は持ち越されるが、OPS や投手の総合成績はほぼ当たらない",
             fontsize=12, x=0.02, ha="left", y=0.985)
fig.text(0.02, 0.01, "2016〜2025 年来日・来日年を 1 年ずつ抜いた交差検証の平均絶対誤差から計算（results/RESULTS_pillar1_run1.txt）。"
         "\n出典：Baseball Savant（MLBAM）、npb.jp、baseball-data.com", fontsize=7.5, color=MUTED)
fig.subplots_adjust(left=0.22, right=0.98, top=0.88, bottom=0.14)
OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT)
print("wrote", OUT, {k: v for k, v in vals.items()})
