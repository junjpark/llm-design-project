"""Study 3 figure from the src.score23 outputs in DIR (scripts/score_study3.sh writes them), broken-free numbers,
design-instruction run only. Same layout as scripts/study2_figure.py: left panel content sensitivity, right panel
relative diversity RD (Vendi as % of human), one row per track. Each model is an arrow from no instruction (open
marker) to brainstorm (filled marker), with the nudge level as a half-filled marker on the same row. The arrow is
faded when the 95% interval of the brainstorm change includes 0, and the nudge marker when that of the nudge change
does. The sampling levers are left out: the paper gives them in a table.
Usage: .venv/bin/python scripts/study3_figure.py DIR OUT.pdf [OUT.png]
Sized for an ACL full-width figure* (6.0 in), above the example pages, Times text, fonts embedded as TrueType (no Type 3)."""
import re, sys, pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

D, outs = pathlib.Path(sys.argv[1]), sys.argv[2:]
tracks = ["embeddings", "color", "color_roles", "typography", "interaction", "decoration"]
label = {"embeddings": "Layout", "color": "Color", "color_roles": "Color roles", "typography": "Typography",
	"interaction": "Interaction", "decoration": "Decoration"}
models = ["sonnet", "gemma", "qwen"]
name = {"sonnet": "Sonnet 5.5", "gemma": "Gemma 3 4B", "qwen": "Qwen2.5-Coder-3B"}
short = {"sonnet": "Sonnet", "gemma": "Gemma", "qwen": "Qwen"}   # legend labels; Table 1 gives the full names
color = {"sonnet": "#257de0", "gemma": "#f47230", "qwen": "#00b894"}   # as in scripts/study2_figure.py
marker = {"sonnet": "o", "gemma": "o", "qwen": "o"}   # color alone tells the models apart; in Figure 2b the fill shows the setting
TICK = {"marker": "|", "ms": 8, "mew": 1.8}   # the default-settings point, drawn the same in Figure 2a and 2b
num = r"([+-]?[\d.]+)"
row_re = re.compile(rf"(\w+)\s+{num}\s+{num}\s+{num} \[{num}, {num}\]\s+{num} \[{num}, {num}\]")
diff_re = re.compile(rf"(\w+)_(nudge|brainstorm) - \w+_none: content sensitivity {num} \[{num}, {num}\], Vendi % of human {num} \[{num}, {num}\]")

val, sig, counts = {}, {}, None
for t in tracks:
	block = (D / f"design_{t}.txt").read_text().split("\n## ")[2]   # sections: header, All pages, Broken-free
	assert block.startswith("Broken-free"), t
	rows = {r[0]: (float(r[3]), float(r[6])) for r in row_re.findall(block)}   # (content sensitivity, Vendi %)
	for m in models:
		val[t, m] = (rows[f"{m}_none"], rows[f"{m}_brainstorm"], rows[f"{m}_nudge"])
	for d in diff_re.findall(block):
		lo_c, hi_c, lo_v, hi_v = map(float, (d[3], d[4], d[6], d[7]))
		sig[t, d[0], d[1]] = (lo_c * hi_c > 0, lo_v * hi_v > 0)
	counts = counts or re.search(r"W, A on (\d+) briefs; Vendi on (\d+) briefs", block).groups()
assert len(sig) == len(tracks) * len(models) * 2

plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
	"font.size": 8, "axes.titlesize": 8, "pdf.fonttype": 42, "ps.fonttype": 42,
	"axes.edgecolor": "#666666", "axes.labelcolor": "#191919", "xtick.color": "#666666", "ytick.color": "#191919"})
# Shared with scripts/study2_figure.py so Figure 2a and 2b line up: same width, same axes box, same x ranges.
CS_LIM, RD_LIM = (-0.1, 1.0), (20, 150)
W, TOP, AX_H, LEFT, RIGHT = 6.0, 0.36, 1.15, 0.55, 0.1   # inches
def frame(bottom):
	h = TOP + AX_H + bottom
	fig, axes = plt.subplots(1, 2, figsize=(W, h), sharey=True, gridspec_kw={"wspace": 0.08})
	fig.subplots_adjust(left=LEFT / W, right=1 - RIGHT / W, top=1 - TOP / h, bottom=bottom / h)
	return fig, axes
fig, axes = frame(0.4)
ys = {t: len(tracks) - 1 - i for i, t in enumerate(tracks)}            # first track at the top
off = {"sonnet": 0.24, "gemma": 0.0, "qwen": -0.24}
panels = [(axes[0], 0, f"Content sensitivity CS ({counts[0]} briefs)", CS_LIM, 0),
	(axes[1], 1, f"Relative diversity RD, % ({counts[1]} briefs)", RD_LIM, 100)]
for ax, k, title, lim, ref in panels:
	for i in range(len(tracks)):
		if i % 2 == 0:
			ax.axhspan(i - 0.5, i + 0.5, color="#f2f2f2", zorder=0, lw=0)
	ax.axvline(ref, color="#666666", lw=0.8, ls=(0, (3, 2)), zorder=1)
	for m in models:
		for t in tracks:
			a, b = val[t, m][0][k], val[t, m][1][k]
			y = ys[t] + off[m]
			alpha = 1.0 if sig[t, m, "brainstorm"][k] else 0.3
			ax.annotate("", xy=(b, y), xytext=(a, y), zorder=2,
				arrowprops={"arrowstyle": "-|>", "color": color[m], "alpha": alpha, "lw": 1.3, "mutation_scale": 7,
					"shrinkA": 3, "shrinkB": 3.5})
			ax.plot(a, y, **TICK, color=color[m], alpha=alpha, ls="none", zorder=3)
			ax.plot(b, y, marker=marker[m], ms=4.5, color=color[m], mec=color[m], mew=1.1, alpha=alpha, ls="none", zorder=3)
			u = val[t, m][2][k]
			ax.plot(u, y, marker=marker[m], ms=4.5, mfc=color[m], mfcalt="white", fillstyle="left", mec=color[m], mew=1.1,
				alpha=1.0 if sig[t, m, "nudge"][k] else 0.3, ls="none", zorder=4)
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
handles = [Line2D([], [], color=color[m], lw=1.6, label=short[m]) for m in models] + [
	Line2D([], [], **TICK, color="#191919", ls="none", label="no instruction"),
	Line2D([], [], marker="o", ms=4.5, mfc="#191919", mfcalt="white", fillstyle="left", mec="#191919", ls="none",
		label="nudge"),
	Line2D([], [], marker="o", ms=4.5, color="#191919", mec="#191919", mew=1.1, ls="none", label="brainstorm"),
	Line2D([], [], color="#191919", alpha=0.3, lw=1.3, label="not significant")]
# one legend row: models, then instructions, then "not significant"
axes[0].legend(handles=handles, loc="upper center", bbox_to_anchor=(1.03, -0.13), ncol=7, frameon=False,
	handletextpad=0.3, columnspacing=0.8, handlelength=1.4)
for o in outs:
	fig.savefig(o, dpi=300)   # no tight crop: the fixed frame keeps 2a and 2b aligned
