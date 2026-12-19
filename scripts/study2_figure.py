"""Study 2 figure from the src.score23 outputs in DIR (scripts/score_study2.sh writes them), broken-free numbers.
Left panel: content sensitivity per track and model with its 95% bootstrap interval. Right panel: Vendi as % of
human with its 95% half-sample interval and a line at 100%. Two panels, not two axes, since the scales differ.
Usage: .venv/bin/python scripts/study2_figure.py DIR OUT.pdf [OUT.png]
Sized for an ACL full-width figure* (6.0 in), above the example pages, Times text, fonts embedded as TrueType (no Type 3)."""
import re, sys, pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

D, outs = pathlib.Path(sys.argv[1]), sys.argv[2:]
tracks = ["embeddings", "color", "color_roles", "typography", "interaction", "decoration"]
label = {"embeddings": "Layout", "color": "Color", "color_roles": "Color roles", "typography": "Typography",
	"interaction": "Interaction", "decoration": "Decoration"}
models = ["sonnet", "gemma", "qwen"]
name = {"sonnet": "Sonnet 5.5", "gemma": "Gemma 3 4B", "qwen": "Qwen2.5-Coder-3B"}
short = {"sonnet": "Sonnet", "gemma": "Gemma", "qwen": "Qwen"}   # legend labels; Table 1 gives the full names
# categorical slots 1-3 of the dataviz reference palette (validated all-pairs), plus a marker shape per model
# so the models stay apart in grayscale print
color = {"sonnet": "#257de0", "gemma": "#f47230", "qwen": "#00b894"}
marker = {"sonnet": "o", "gemma": "o", "qwen": "o"}   # color alone tells the models apart; in Figure 2b the fill shows the setting
TICK = {"marker": "|", "ms": 8, "mew": 1.8}   # the default-settings point, drawn the same in Figure 2a and 2b
num = r"([+-]?[\d.]+)"
row_re = re.compile(rf"(\w+)\s+{num}\s+{num}\s+{num} \[{num}, {num}\]\s+{num} \[{num}, {num}\]")

rows, counts = {}, None
for t in tracks:
	block = (D / f"study2_{t}.txt").read_text().split("\n## ")[2]   # sections: header, All pages, Broken-free
	assert block.startswith("Broken-free"), t
	rows[t] = {r[0]: tuple(map(float, r[1:])) for r in row_re.findall(block)}
	counts = counts or re.search(r"W, A on (\d+) briefs; Vendi on (\d+) briefs", block).groups()

plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
	"font.size": 8, "axes.titlesize": 8, "pdf.fonttype": 42, "ps.fonttype": 42,
	"axes.edgecolor": "#666666", "axes.labelcolor": "#191919", "xtick.color": "#666666", "ytick.color": "#191919"})
# Shared with scripts/study3_figure.py so Figure 2a and 2b line up: same width, same axes box, same x ranges.
CS_LIM, RD_LIM = (-0.1, 1.0), (20, 150)
W, TOP, AX_H, LEFT, RIGHT = 6.0, 0.36, 1.15, 0.55, 0.1   # inches
def frame(bottom):
	h = TOP + AX_H + bottom
	fig, axes = plt.subplots(1, 2, figsize=(W, h), sharey=True, gridspec_kw={"wspace": 0.08})
	fig.subplots_adjust(left=LEFT / W, right=1 - RIGHT / W, top=1 - TOP / h, bottom=bottom / h)
	return fig, axes
fig, axes = frame(0.4)
ys = {t: len(tracks) - 1 - i for i, t in enumerate(tracks)}            # first track at the top
off = {"sonnet": 0.22, "gemma": 0.0, "qwen": -0.22}
panels = [(axes[0], 2, f"Content sensitivity CS ({counts[0]} briefs)", CS_LIM),
	(axes[1], 5, f"Relative diversity RD, % ({counts[1]} briefs)", RD_LIM)]
for ax, k, title, lim in panels:
	for i in range(len(tracks)):
		if i % 2 == 0:
			ax.axhspan(i - 0.5, i + 0.5, color="#f2f2f2", zorder=0, lw=0)
	ref = 0 if k == 2 else 100
	ax.axvline(ref, color="#666666", lw=0.8, ls=(0, (3, 2)), zorder=1)
	for m in models:
		for t in tracks:
			v, lo, hi = rows[t][m][k:k + 3]
			y = ys[t] + off[m]
			ax.plot([lo, hi], [y, y], color=color[m], lw=1.6, solid_capstyle="round", zorder=2)
			ax.plot(v, y, **TICK, color=color[m], ls="none", zorder=3,
				label=name[m] if t == tracks[0] else None)
	ax.set_title(title, loc="left", pad=13)
	ax.set_xlim(*lim)
	ax.set_xticks([0, 0.25, 0.5, 0.75, 1.0] if lim == CS_LIM else [50, 75, 100, 125, 150])
	ax.set_ylim(-0.5, len(tracks) - 0.5)
	ax.tick_params(axis="y", length=0)
	ax.tick_params(axis="x", length=2)
	for s in ("top", "right", "left"):
		ax.spines[s].set_visible(False)
axes[0].set_yticks([ys[t] for t in tracks], [label[t] for t in tracks])
axes[0].tick_params(axis="y", labelsize=7, pad=2)   # small track labels leave the panels more width
axes[1].text(100, len(tracks) - 0.45, " human", color="#666666", fontsize=7, va="bottom", ha="left")
axes[0].text(0, len(tracks) - 0.45, " insensitive to brief", color="#666666", fontsize=7, va="bottom", ha="left")
from matplotlib.lines import Line2D
handles = [Line2D([], [], color=color[m], lw=1.6, label=short[m]) for m in models] + [
	Line2D([], [], **TICK, color="#191919", ls="none", label="default settings")]
axes[0].legend(handles=handles, loc="upper center", bbox_to_anchor=(1.03, -0.13), ncol=4, frameon=False,
	handletextpad=0.3, columnspacing=1.0, handlelength=1.4)
for o in outs:
	fig.savefig(o, dpi=300)   # no tight crop: the fixed frame keeps 2a and 2b aligned
