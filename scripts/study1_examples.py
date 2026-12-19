"""Study 1 qualitative figure: for a few briefs, the human page and each model's batch 1 page, side by side.
The briefs are drawn at random (--seed) from the Study 1 batch 1 broken-free briefs (no page of the brief is rated
broken in any set, the rule of scripts/study1_exclude.py), so the draw is not picked by eye. Renders only the pages
shown (src.render) into --render-dir. Draws a grid: one row per source, one column per brief, each the top 1280 x --crop px of the page.
Usage: .venv/bin/python scripts/study1_examples.py OUT.pdf [--briefs 6] [--seed 0] [--crop 960] [--ids 341,1800]
Needs playwright with chromium and matplotlib. Run from the repo root."""
import argparse, json, pathlib, random, subprocess, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

R, OUTPUTS = pathlib.Path("data/renders"), pathlib.Path("data/outputs")
# (render folder name, HTML source folder, label). Study 1 retry pages replaced their originals in the batch folders.
SETS = [("human", "data/design2code", "Human"), ("sonnet_v5_batch1", OUTPUTS / "sonnet_v5/batch1", "Sonnet"),
	("gemma_it_v5_batch1", OUTPUTS / "gemma_it_v5/batch1", "Gemma"),
	("qwen_inst_v5_batch1", OUTPUTS / "qwen_inst_v5/batch1", "Qwen")]

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--briefs", type=int, default=6)
ap.add_argument("--seed", type=int, default=0)
ap.add_argument("--crop", type=int, default=960, help="height in px of the top of each page shown")
ap.add_argument("--ids", help="comma-separated brief ids to show instead of a random draw")
ap.add_argument("--render-dir", default="data/renders/study1_examples")
a = ap.parse_args()

ids = [l.strip() for l in open("briefs/study1_ids.txt") if l.strip()]
human = {i for s, i in json.load(open(R / "v4_blind_rest/broken_449_human_qwen.json"))["broken"] if s == "human"}
model = {i for s, i in json.load(open(R / "v5_blind/broken.json"))["broken"] if s in {"sonnet_b1", "qwen_b1", "gemma_b1"}}
good = [i for i in ids if i not in human | model]
if a.ids:
	pick = a.ids.split(",")
else:
	pick = sorted(random.Random(a.seed).sample(good, a.briefs), key=ids.index)
	print(f"{len(good)} of {len(ids)} briefs are broken-free in batch 1; drew {pick} with seed {a.seed}", file=sys.stderr)

out = pathlib.Path(a.render_dir)
for stem, pages, _ in SETS:
	if not all((out / stem / f"{i}.png").exists() for i in pick):
		subprocess.run([sys.executable, "-m", "src.render", "--pages", str(pages), "--out", str(out / stem), "--ids", ",".join(pick)],
			check=True)


def thumb(png):
	im = Image.open(png).convert("RGB").crop((0, 0, 1280, a.crop))
	return im.resize((480, 480 * a.crop // 1280), Image.LANCZOS)


plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"], "font.size": 8,
	"pdf.fonttype": 42})
cols = len(pick)
fig, axes = plt.subplots(len(SETS), cols, figsize=(6.3, 6.3 * len(SETS) * a.crop / 1280 / cols + 0.25),
	gridspec_kw={"wspace": 0.05, "hspace": 0.06})
for c, i in enumerate(pick):
	for r, (stem, _, _) in enumerate(SETS):
		ax = axes[r][c]
		ax.imshow(thumb(out / stem / f"{i}.png"))
		ax.set_xticks([]); ax.set_yticks([])
		for s in ax.spines.values():
			s.set_edgecolor("#999999"); s.set_linewidth(0.5)
	axes[0][c].set_title(f"brief {i}", loc="left", fontsize=8)
for r, (_, _, label) in enumerate(SETS):
	axes[r][0].text(-0.06, 0.5, label, transform=axes[r][0].transAxes, rotation=90, ha="right", va="center", fontsize=8)
fig.savefig(a.out, bbox_inches="tight", dpi=300)
print(f"wrote {a.out} for briefs {pick}", file=sys.stderr)
