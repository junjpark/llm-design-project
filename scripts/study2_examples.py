"""Study 2 qualitative figure: for a few briefs, the human page and the first samples of each model, side by side.
The briefs are drawn at random (--seed) from the Study 2 briefs where every page shown is ok: the human page is not
rated broken, and each model's samples 1..--samples are originals (no retry, no rules flag), not rated broken, and
rendered ok. So the draw is not picked by eye. Renders only the pages shown (src.render) into --render-dir, then
draws a grid: one row per source, one column block per brief.
Usage: .venv/bin/python scripts/study2_examples.py OUT.pdf [--briefs 2] [--samples 3] [--seed 0] [--ids 341,1800]
Needs playwright with chromium (python -m playwright install chromium) and matplotlib. Run from the repo root."""
import argparse, json, pathlib, random, subprocess, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

R, OUTPUTS = pathlib.Path("data/renders"), pathlib.Path("data/outputs")
MODELS = [("sonnet", "sonnet_v5", "Sonnet 5.5"), ("gemma", "gemma_it_v5", "Gemma 3 4B"), ("qwen", "qwen_inst_v5", "Qwen2.5-Coder-3B")]
CROP = 1280   # top 1280 x 1280 px of the 1280 x 2048 screenshot: the first screen and a little more

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--briefs", type=int, default=2)
ap.add_argument("--samples", type=int, default=3)
ap.add_argument("--seed", type=int, default=0)
ap.add_argument("--ids", help="comma-separated brief ids to show instead of a random draw")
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
	im = Image.open(png).convert("RGB").crop((0, 0, 1280, CROP))
	return im.resize((400, 400 * CROP // 1280), Image.LANCZOS)


plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"], "font.size": 8,
	"pdf.fonttype": 42})
n = a.samples
fig, axes = plt.subplots(1 + len(MODELS), len(pick) * n, figsize=(6.3, 6.3 * (1 + len(MODELS)) / (len(pick) * n) + 0.35),
	gridspec_kw={"wspace": 0.06, "hspace": 0.08})
for c, i in enumerate(pick):
	for k in range(n):
		ax = axes[0][c * n + k]
		ax.set_axis_off()
		if k == (n - 1) // 2:   # the human set has one page per brief: show it once, in the middle of the block
			ax.imshow(thumb(out / "human" / f"{i}.png"))
		if k == 0:
			ax.set_title(f"brief {i}", loc="left", fontsize=8)
	for r, (_, stem, label) in enumerate(MODELS, start=1):
		for k in range(n):
			ax = axes[r][c * n + k]
			ax.imshow(thumb(out / f"{stem}_batch{k + 1}" / f"{i}.png"))
			ax.set_xticks([]); ax.set_yticks([])
			for s in ax.spines.values():
				s.set_edgecolor("#999999"); s.set_linewidth(0.5)
for r, label in enumerate(["Human"] + [m[2] for m in MODELS]):
	axes[r][0].text(-0.08, 0.5, label, transform=axes[r][0].transAxes, rotation=90, ha="right", va="center", fontsize=8)
fig.savefig(a.out, bbox_inches="tight", dpi=300)
print(f"wrote {a.out} for briefs {pick}", file=sys.stderr)
