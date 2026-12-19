"""Study 2 failure examples: a random draw (--seed) of pages one model made for the 100 Study 2 briefs that were rated
broken, rendered (src.render into --render-dir) and shown side by side, each labelled with its brief, sample and the
raters' criteria. Also prints, per model, how many of its 500 pages were rated broken and the criteria behind them.
Usage: .venv/bin/python scripts/study2_failures.py OUT.pdf [--model qwen] [--n 3] [--seed 0]
Needs playwright with chromium and matplotlib. Run from the repo root."""
import argparse, collections, json, pathlib, random, subprocess, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

R, OUTPUTS = pathlib.Path("data/renders"), pathlib.Path("data/outputs")
STEM = {"sonnet": "sonnet_v5", "gemma": "gemma_it_v5", "qwen": "qwen_inst_v5"}
BLIND = ["v5_blind", "study2_b345_blind", "study2_retry_blind"]   # every rating round behind study2_default_broken.json

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--model", default="qwen", choices=list(STEM))
ap.add_argument("--n", type=int, default=3)
ap.add_argument("--seed", type=int, default=0)
ap.add_argument("--render-dir", default="data/renders/study2_failures")
a = ap.parse_args()

ids = [l.strip() for l in open("briefs/study23_ids.txt") if l.strip()]
broken = sorted({tuple(p) for p in json.load(open(R / "study2_default_broken.json"))["broken"] if p[1] in set(ids)})
crit = collections.defaultdict(set)   # (rating set, id) -> criteria named by any rater who called it broken
for f in BLIND:
	key = json.load(open(R / f / "key.json")) if (R / f / "key.json").exists() else {}
	for rater in ("rater1.jsonl", "rater2.jsonl"):
		for r in map(json.loads, open(R / f / rater)) if (R / f / rater).exists() else []:
			k = key.get(str(r["n"]))
			if k and r["broken"] == "y":
				k = tuple(k[1].split("~")) if "~" in str(k[1]) else tuple(k)
				crit[k] |= set(r["criteria"])
for m in STEM:
	pages = [p for p in broken if p[0].startswith(m + "_b")]
	c = collections.Counter(x for p in pages for x in crit.get(p, {"no criteria recorded"}))
	print(f"{m}: {len(pages)} of 500 rated broken; " + ", ".join(f"{k} {v}" for k, v in c.most_common()), file=sys.stderr)


def original(stem, b, i):
	f = OUTPUTS / stem / f"batch{b}" / "final.jsonl"
	src = {r["id"]: r["source"] for r in map(json.loads, open(f))} if f.exists() else {}
	return src.get(i, "original") == "original"


stem = STEM[a.model]
pool = [(int(s.rsplit("_b", 1)[1]), i) for s, i in broken if s.startswith(a.model + "_b")]
pool = [(b, i) for b, i in pool if original(stem, b, i) and (a.model + f"_b{b}", i) in crit]
pick = random.Random(a.seed).sample(sorted(pool), a.n)
print(f"drew {pick} (batch, id) from {len(pool)} broken {a.model} pages with seed {a.seed}", file=sys.stderr)
out = pathlib.Path(a.render_dir)
for b, i in pick:
	dest = out / f"{stem}_batch{b}"
	if not (dest / f"{i}.png").exists():
		subprocess.run([sys.executable, "-m", "src.render", "--pages", str(OUTPUTS / stem / f"batch{b}"), "--out", str(dest), "--ids", i], check=True)

plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"], "font.size": 8,
	"pdf.fonttype": 42})
fig, axes = plt.subplots(1, a.n, figsize=(6.3, 6.3 / a.n * 1.6 + 0.5), gridspec_kw={"wspace": 0.08})
for ax, (b, i) in zip(axes, pick):
	im = Image.open(out / f"{stem}_batch{b}" / f"{i}.png").convert("RGB")
	ax.imshow(im.resize((500, 800), Image.LANCZOS))
	ax.set_xticks([]); ax.set_yticks([])
	for s in ax.spines.values():
		s.set_edgecolor("#999999"); s.set_linewidth(0.5)
	ax.set_title(f"brief {i}, sample {b}", loc="left", fontsize=8)
	ax.set_xlabel(", ".join(sorted(crit[(a.model + f"_b{b}", i)])).replace("_", " "), fontsize=7, loc="left")
fig.savefig(a.out, bbox_inches="tight", dpi=300)
print(f"wrote {a.out}", file=sys.stderr)
