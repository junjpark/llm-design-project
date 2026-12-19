"""Study 3 figure panel for content sensitivity: one model's samples 1..--samples for a few briefs, under each design
instruction (none, nudge, brainstorm). Rows are instructions, column blocks are briefs, one column per sample, so a
reader can see whether a brief's samples look alike (high content sensitivity) or differ (low). The human page for
each brief sits on top, centered over its block.
The briefs are drawn at random (--seed) from the Study 2-3 briefs where every page shown is ok: the human page is not
rated broken, and each model page is an original (no retry, no rules flag), not rated broken, and rendered ok. So the draw is not picked by eye. Renders only the pages shown
(src.render) into --render-dir.
Usage: .venv/bin/python scripts/study3_samples.py OUT.pdf [--model sonnet] [--briefs 2] [--samples 2] [--seed 0]
       [--crop 960] [--width 2.0] [--ids 341,1800]
Needs playwright with chromium and matplotlib. Run from the repo root."""
import argparse, json, pathlib, random, subprocess, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from PIL import Image

R, OUTPUTS = pathlib.Path("data/renders"), pathlib.Path("data/outputs")
BASE = {"sonnet": ("sonnet_v5", "sonnet"), "gemma": ("gemma_it_v5", "gemma"), "qwen": ("qwen_inst_v5", "qwen")}
LEVELS = [("none", "no instr."), ("nudge", "nudge"), ("brainstorm", "brainstorm")]
RATINGS = ["study2_default_broken.json", "study3_design_sonnet_blind/broken.json", "study3_design_qwen_blind/broken.json",
	"study3_design_gemma_blind/broken.json"]

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--model", choices=BASE, default="sonnet")
ap.add_argument("--briefs", type=int, default=2)
ap.add_argument("--samples", type=int, default=2)
ap.add_argument("--seed", type=int, default=0)
ap.add_argument("--crop", type=int, default=960, help="height in px of the top of each 1280 px wide page shown")
ap.add_argument("--width", type=float, default=2.0, help="figure width in inches, so text prints at its set size")
ap.add_argument("--ids", help="comma-separated brief ids to show instead of a random draw")
ap.add_argument("--render-dir", default="data/renders/study3_samples")
a = ap.parse_args()


def stem_rating(lv):
	stem, rating = BASE[a.model]
	return (stem, rating) if lv == "none" else (f"{stem}_{lv}", f"{rating}_{lv}")


def rows(path):
	return list(map(json.loads, open(path))) if path.exists() else []


ids = [l.strip() for l in open("briefs/study23_ids.txt") if l.strip()]
broken = {tuple(p) for f in RATINGS for p in json.load(open(R / f))["broken"]}
human_bad = {i for s, i in json.load(open(R / "v4_blind_rest/broken_449_human_qwen.json"))["broken"] if s == "human"}


def ok(lv, b, i):
	"""Sample b of brief i at level lv is the original, not flagged by the rules check or the raters, and rendered ok."""
	stem, rating = stem_rating(lv)
	src = {r["id"]: r["source"] for r in rows(OUTPUTS / stem / f"batch{b}" / "final.jsonl")}.get(i, "original")
	rend = {r["id"]: r for r in rows(R / f"{stem}_batch{b}" / "render.jsonl")}.get(i)
	return src == "original" and (f"{rating}_b{b}", i) not in broken and rend is not None and rend["ok"] and not rend.get("blank")


if a.ids:
	pick = a.ids.split(",")
else:
	good = [i for i in ids if i not in human_bad and all(ok(lv, b, i) for lv, _ in LEVELS for b in range(1, a.samples + 1))]
	pick = sorted(random.Random(a.seed).sample(good, a.briefs), key=ids.index)
	print(f"{len(good)} of {len(ids)} briefs have every shown page ok; drew {pick} with seed {a.seed}", file=sys.stderr)

out = pathlib.Path(a.render_dir)
if not all((out / "human" / f"{i}.png").exists() for i in pick):
	subprocess.run([sys.executable, "-m", "src.render", "--pages", "data/design2code", "--out", str(out / "human"), "--ids", ",".join(pick)],
		check=True)
for lv, _ in LEVELS:
	for b in range(1, a.samples + 1):
		stem = stem_rating(lv)[0]
		dest = out / f"{stem}_batch{b}"
		if not all((dest / f"{i}.png").exists() for i in pick):
			subprocess.run([sys.executable, "-m", "src.render", "--pages", str(OUTPUTS / stem / f"batch{b}"), "--out", str(dest),
				"--ids", ",".join(pick)], check=True)


def thumb(png):
	im = Image.open(png).convert("RGB").crop((0, 0, 1280, a.crop))
	return im.resize((400, 400 * a.crop // 1280), Image.LANCZOS)


plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"], "font.size": 8,
	"pdf.fonttype": 42})
n, cols, nrows = a.samples, len(pick) * a.samples, 1 + len(LEVELS)
fig = plt.figure(figsize=(a.width, a.width * nrows * a.crop / 1280 / cols + 0.35))
gs = GridSpec(nrows, cols, figure=fig, wspace=0.06, hspace=0.08)


def frame(ax):
	ax.set_xticks([]); ax.set_yticks([])
	for s in ax.spines.values():
		s.set_edgecolor("#999999"); s.set_linewidth(0.5)


for c, i in enumerate(pick):
	ax = fig.add_subplot(gs[0, c * n:(c + 1) * n])   # the one human page, centered over the brief's samples
	ax.imshow(thumb(out / "human" / f"{i}.png"))
	frame(ax)
	ax.set_title(f"brief {i}", loc="left", fontsize=8)
	for k in range(n):
		for r, (lv, _) in enumerate(LEVELS, start=1):
			ax = fig.add_subplot(gs[r, c * n + k])
			ax.imshow(thumb(out / f"{stem_rating(lv)[0]}_batch{k + 1}" / f"{i}.png"))
			frame(ax)
			if r == len(LEVELS):
				ax.set_xlabel(f"sample {k + 1}", fontsize=7)
			if c == 0 and k == 0:
				ax.text(-0.08, 0.5, LEVELS[r - 1][1], transform=ax.transAxes, rotation=90, ha="right", va="center", fontsize=7)
# the human row's label, level with the sample rows' labels
ref = fig.add_subplot(gs[0, 0]); ref.set_axis_off()
ref.text(-0.08, 0.5, "Human", transform=ref.transAxes, rotation=90, ha="right", va="center", fontsize=7)
fig.savefig(a.out, bbox_inches="tight", dpi=300)
print(f"wrote {a.out} for briefs {pick}", file=sys.stderr)
