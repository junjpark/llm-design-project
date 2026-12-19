"""Study 2 qualitative figure: for a few briefs, the human page and the first samples of each model, side by side.
The briefs are drawn at random (--seed) from the Study 2 briefs where every page shown is ok: the human page is not
rated broken, and each model's samples 1..--samples are originals (no retry, no rules flag), not rated broken, and
rendered ok. So the draw is not picked by eye. Renders only the pages shown (src.render) into --render-dir, then
draws a grid: one row per source, one column block per brief, with the human page centered over its block.
Usage: .venv/bin/python scripts/study2_examples.py OUT.pdf [--briefs 2] [--samples 3] [--seed 0] [--ids 341,1800] [--crop 1280] [--width 6.3]
Needs playwright with chromium (python -m playwright install chromium) and matplotlib. Run from the repo root."""
import argparse, json, pathlib, random, subprocess, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from PIL import Image

R, OUTPUTS = pathlib.Path("data/renders"), pathlib.Path("data/outputs")
MODELS = [("sonnet", "sonnet_v5", "Sonnet"), ("gemma", "gemma_it_v5", "Gemma"), ("qwen", "qwen_inst_v5", "Qwen")]

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--briefs", type=int, default=2)
ap.add_argument("--samples", type=int, default=3)
ap.add_argument("--seed", type=int, default=0)
ap.add_argument("--ids", help="comma-separated brief ids to show instead of a random draw")
ap.add_argument("--crop", type=int, default=1280, help="height in px of the top of each 1280 px wide page shown")
ap.add_argument("--width", type=float, default=6.3, help="figure width in inches, so text prints at its set size")
ap.add_argument("--render-dir", default="data/renders/study2_examples")
a = ap.parse_args()

ids = [l.strip() for l in open("briefs/study23_ids.txt") if l.strip()]
broken = {tuple(p) for p in json.load(open(R / "study2_default_broken.json"))["broken"]}
human_bad = {i for s, i in json.load(open(R / "v4_blind_rest/broken_449_human_qwen.json"))["broken"] if s == "human"}


def rows(path):
	return list(map(json.loads, open(path))) if path.exists() else []


def ok(rating, stem, b, i):
	"""The page is the original, not flagged by the rules check or the raters, and rendered ok."""
	src = {r["id"]: r["source"] for r in rows(OUTPUTS / stem / f"batch{b}" / "final.jsonl")}.get(i, "original")
	rend = {r["id"]: r for r in rows(R / f"{stem}_batch{b}" / "render.jsonl")}.get(i)
	return src == "original" and (f"{rating}_b{b}", i) not in broken and rend is not None and rend["ok"] and not rend.get("blank")


if a.ids:
	pick = a.ids.split(",")
else:
	good = [i for i in ids if i not in human_bad and all(ok(r, s, b, i) for r, s, _ in MODELS for b in range(1, a.samples + 1))]
	pick = sorted(random.Random(a.seed).sample(good, a.briefs), key=ids.index)
	print(f"{len(good)} of {len(ids)} briefs have every shown page ok; drew {pick} with seed {a.seed}", file=sys.stderr)

out = pathlib.Path(a.render_dir)
jobs = [("data/design2code", out / "human")] + [(OUTPUTS / s / f"batch{b}", out / f"{s}_batch{b}") for _, s, _ in MODELS for b in range(1, a.samples + 1)]
for pages, dest in jobs:
	if not all((dest / f"{i}.png").exists() for i in pick):
		subprocess.run([sys.executable, "-m", "src.render", "--pages", str(pages), "--out", str(dest), "--ids", ",".join(pick)], check=True)


def thumb(png):
	im = Image.open(png).convert("RGB").crop((0, 0, 1280, a.crop))
	return im.resize((400, 400 * a.crop // 1280), Image.LANCZOS)


plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"], "font.size": 8,
	"pdf.fonttype": 42})
n, cols, nrows = a.samples, len(pick) * a.samples, 1 + len(MODELS)
fig = plt.figure(figsize=(a.width, a.width * nrows * a.crop / 1280 / cols + 0.35))
gs = GridSpec(nrows, cols, figure=fig, wspace=0.06, hspace=0.08)


def frame(ax):
	ax.set_xticks([]); ax.set_yticks([])
	for s in ax.spines.values():
		s.set_edgecolor("#999999"); s.set_linewidth(0.5)


for c, i in enumerate(pick):
	ax = fig.add_subplot(gs[0, c * n:(c + 1) * n])   # the human set has one page per brief: centered over its samples
	ax.imshow(thumb(out / "human" / f"{i}.png"))
	frame(ax)
	ax.set_title(f"brief {i}", loc="left", fontsize=8)
	for r, (_, stem, label) in enumerate(MODELS, start=1):
		for k in range(n):
			ax = fig.add_subplot(gs[r, c * n + k])
			ax.imshow(thumb(out / f"{stem}_batch{k + 1}" / f"{i}.png"))
			frame(ax)
			if c == 0 and k == 0:
				ax.text(-0.08, 0.5, label, transform=ax.transAxes, rotation=90, ha="right", va="center", fontsize=8)
ref = fig.add_subplot(gs[0, 0]); ref.set_axis_off()   # the human row's label, level with the model rows' labels
ref.text(-0.08, 0.5, "Human", transform=ref.transAxes, rotation=90, ha="right", va="center", fontsize=8)
fig.savefig(a.out, bbox_inches="tight", dpi=300)
print(f"wrote {a.out} for briefs {pick}", file=sys.stderr)
