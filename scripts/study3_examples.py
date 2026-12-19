"""Study 3 qualitative figures: for one lever (design instruction, temperature or top_p), the human page and each
model's batch 1 page at every level of that lever, for a few briefs side by side.
The briefs are drawn at random (--seed) from the Study 2-3 briefs where every page shown is ok: the human page is not
rated broken, and each model's page at each level is an original (no retry, no rules flag), not rated broken, and
rendered ok. So the draw is not picked by eye. Renders only the pages shown (src.render) into --render-dir, then draws
a grid: one row per source, one column block per brief, one column per level.
Usage: .venv/bin/python scripts/study3_examples.py {design,temp,topp} OUT.pdf [--briefs 2] [--seed 0] [--crop 960] [--ids 341,1800] [--width 6.3]
Needs playwright with chromium and matplotlib. Run from the repo root."""
import argparse, json, pathlib, random, subprocess, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

R, OUTPUTS = pathlib.Path("data/renders"), pathlib.Path("data/outputs")
BASE = {"sonnet": ("sonnet_v5", "sonnet", "Sonnet"), "gemma": ("gemma_it_v5", "gemma", "Gemma"),
	"qwen": ("qwen_inst_v5", "qwen", "Qwen")}
# lever -> (models shown, levels as (level, column title)); "none" is the Study 2 default pages
LEVERS = {
	"design": (["sonnet", "gemma", "qwen"], [("none", "no instruction"), ("nudge", "nudge"), ("brainstorm", "brainstorm")]),
	"temp": (["gemma", "qwen"], [("temp07", "T 0.7"), ("none", "T 1.0 (default)"), ("temp13", "T 1.3")]),
	"topp": (["gemma", "qwen"], [("topp080", "top-p 0.80"), ("topp095", "top-p 0.95"), ("none", "top-p 1.0 (default)")]),
}
RATINGS = ["study2_default_broken.json", "study3_design_sonnet_blind/broken.json", "study3_design_qwen_blind/broken.json",
	"study3_design_gemma_blind/broken.json", "study3_sampling_final_broken.json"]

ap = argparse.ArgumentParser()
ap.add_argument("lever", choices=LEVERS)
ap.add_argument("out")
ap.add_argument("--briefs", type=int, default=2)
ap.add_argument("--seed", type=int, default=0)
ap.add_argument("--crop", type=int, default=960, help="height in px of the top of each page shown")
ap.add_argument("--ids", help="comma-separated brief ids to show instead of a random draw")
ap.add_argument("--width", type=float, default=6.3, help="figure width in inches, so text prints at its set size")
ap.add_argument("--render-dir", default="data/renders/study3_examples")
a = ap.parse_args()
models, levels = LEVERS[a.lever]


def stem_rating(m, lv):
	"""The output folder stem and the rating-set name of model m at level lv (as in scripts/score_study3.sh)."""
	stem, rating, _ = BASE[m]
	if lv == "none":
		return stem, rating
	if lv in ("nudge", "brainstorm"):
		return f"{stem}_{lv}", f"{rating}_{lv}"
	return f"{stem}_{lv}", f"{stem}_{lv}"


ids = [l.strip() for l in open("briefs/study23_ids.txt") if l.strip()]
broken = {tuple(p) for f in RATINGS for p in json.load(open(R / f))["broken"]}
human_bad = {i for s, i in json.load(open(R / "v4_blind_rest/broken_449_human_qwen.json"))["broken"] if s == "human"}


def rows(path):
	return list(map(json.loads, open(path))) if path.exists() else []


def ok(stem, rating, i):
	"""The batch 1 page is the original, not flagged by the rules check or the raters, and rendered ok."""
	src = {r["id"]: r["source"] for r in rows(OUTPUTS / stem / "batch1" / "final.jsonl")}.get(i, "original")
	rend = {r["id"]: r for r in rows(R / f"{stem}_batch1" / "render.jsonl")}.get(i)
	return src == "original" and (f"{rating}_b1", i) not in broken and rend is not None and rend["ok"] and not rend.get("blank")


if a.ids:
	pick = a.ids.split(",")
else:
	good = [i for i in ids if i not in human_bad and all(ok(*stem_rating(m, lv), i) for m in models for lv, _ in levels)]
	pick = sorted(random.Random(a.seed).sample(good, a.briefs), key=ids.index)
	print(f"{len(good)} of {len(ids)} briefs have every shown page ok; drew {pick} with seed {a.seed}", file=sys.stderr)

out = pathlib.Path(a.render_dir)
jobs = [("data/design2code", "human")] + [(OUTPUTS / stem_rating(m, lv)[0] / "batch1", stem_rating(m, lv)[0])
	for m in models for lv, _ in levels]
for pages, name in dict.fromkeys(jobs):
	if not all((out / name / f"{i}.png").exists() for i in pick):
		subprocess.run([sys.executable, "-m", "src.render", "--pages", str(pages), "--out", str(out / name), "--ids", ",".join(pick)],
			check=True)


def thumb(png):
	im = Image.open(png).convert("RGB").crop((0, 0, 1280, a.crop))
	return im.resize((480, 480 * a.crop // 1280), Image.LANCZOS)


plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"], "font.size": 8,
	"pdf.fonttype": 42})
n, nrows = len(levels), 1 + len(models)
cols = len(pick) * n
fig, axes = plt.subplots(nrows, cols, figsize=(a.width, a.width * nrows * a.crop / 1280 / cols + 0.45),
	gridspec_kw={"wspace": 0.05, "hspace": 0.06})
for c, i in enumerate(pick):
	for k, (lv, title) in enumerate(levels):
		col = c * n + k
		ax = axes[0][col]
		ax.set_axis_off()
		if k == (n - 1) // 2:   # the human set has one page per brief: show it once, in the middle of the block
			ax.imshow(thumb(out / "human" / f"{i}.png"))
		if k == 0:
			ax.set_title(f"brief {i}", loc="left", fontsize=8)
		for r, m in enumerate(models, start=1):
			ax = axes[r][col]
			ax.imshow(thumb(out / stem_rating(m, lv)[0] / f"{i}.png"))
			ax.set_xticks([]); ax.set_yticks([])
			for s in ax.spines.values():
				s.set_edgecolor("#999999"); s.set_linewidth(0.5)
		axes[-1][col].set_xlabel(title, fontsize=7)
for r, label in enumerate(["Human"] + [BASE[m][2] for m in models]):
	axes[r][0].text(-0.06, 0.5, label, transform=axes[r][0].transAxes, rotation=90, ha="right", va="center", fontsize=8)
fig.savefig(a.out, bbox_inches="tight", dpi=300)
print(f"wrote {a.out} for briefs {pick}", file=sys.stderr)
