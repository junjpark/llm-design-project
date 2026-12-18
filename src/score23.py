"""Studies 2 and 3: content sensitivity and Vendi as a percentage of human, for sets of 5 pages per brief.

Usage:
	python -m src.score23 --ids briefs/study23_ids.txt \
		--human data/renders/human --human-broken data/renders/v4_blind_rest/broken_449_human_qwen.json \
		--set qwen_none=qwen_inst_v5:qwen --set qwen_nudge=qwen_inst_v5_nudge:qwen_nudge \
		--broken data/renders/v5_blind/broken.json --broken data/renders/study3_design_qwen_blind/broken.json \
		[--compare qwen_none,qwen_nudge] [--vectors color.npz] [--sigma S] [--draws 200] [--boot 2000] [--seed 0]

--set NAME=STEM:RATING. The set's pages are data/renders/STEM_batch1 .. STEM_batch5 (the --vectors file in each,
embeddings.npz by default). The rules check, data/outputs/STEM/batchB/final.jsonl, is read when it exists: a
"retry" page is read from data/renders/STEM_retry_batch{10+B}, a "broken" page counts as broken. The rated
broken pages are the --broken entries named RATING_bB. --human-broken reads only the "human" entries, since the
v4 rating files reuse names like qwen_b1 for older pages.

The rule is quality/study23_broken_rule.md. A page is ok when no rating marks it broken, the rules check does not,
and its vectors exist (a retry page that was never rendered is not ok). A page whose render.jsonl row is not ok or
is blank (a blank or failed render) is dropped from both counts, so every track scores the same pages. Every number
is printed twice: with all pages (the retry page where one was rendered, else the original), and broken-free (ok
pages only).

W, A, content sensitivity (README, Study 2). The similarity of two pages is the Vendi kernel: cosine for unit rows,
exp(-d^2 / (2 sigma^2)) for Euclidean tracks, with sigma fixed once from the human pages (as in src.score). The
briefs are those with at least 2 pages in every set. W is the mean similarity of a brief's same-brief pairs, then
the mean over briefs; A is the mean similarity between two briefs' pages, then the mean over every pair of briefs.
Content sensitivity = (W - A) / (1 - A).

Vendi as a percentage of human. The briefs are those whose human page is ok and where every set has a page. Each
draw takes one random page per brief from each set, like the human set's one page per brief; the score is the mean
Vendi over --draws draws, divided by the human Vendi on the same briefs.

95% intervals resample briefs (all pages of a brief stay together); --compare A,B prints B - A with the same
resampled briefs for both sets. Content sensitivity uses the bootstrap (briefs drawn with replacement; a brief
drawn twice never pairs with its own copy). Vendi uses half-samples, half the briefs without repeats
(src.score.half_interval: a copied page lowers Vendi, and the bootstrap's intervals sat off the estimate). Inside
one replicate Vendi uses a single random draw, so its interval also carries the draw-to-draw spread and is a
little wide. A result whose brief set has fewer than 50 briefs is
marked too few briefs (rule 4)."""
import argparse, json, pathlib
import numpy as np
from src.score import distances, half_interval, load, vendi

RENDERS, OUTPUTS, BATCHES, MIN_BRIEFS = pathlib.Path("data/renders"), pathlib.Path("data/outputs"), range(1, 6), 50


def kernel(x, sigma):
	return x @ x.T if sigma is None else np.exp(-distances(x, True) ** 2 / (2 * sigma ** 2))


def brief_blocks(groups, sigma):
	"""groups: one array of page rows per brief. Returns W_i per brief and B, the mean similarity between the pages
	of briefs i and j (zero diagonal)."""
	x = np.vstack(groups)
	m = np.zeros((len(x), len(groups)))
	m[np.arange(len(x)), np.repeat(np.arange(len(groups)), [len(g) for g in groups])] = 1
	c = m.sum(0)
	s = m.T @ kernel(x, sigma) @ m
	w = (np.diag(s) - c) / (c * (c - 1))  # the kernel is 1 on the diagonal: drop each page's pair with itself
	b = s / np.outer(c, c)
	np.fill_diagonal(b, 0)
	return w, b


def wa(w, b, weight=None):
	"""W, A and content sensitivity; weight counts how often each brief was drawn (a bootstrap replicate). A pair of
	copies of one brief is not a different-brief pair."""
	q = np.ones(len(w)) if weight is None else weight
	big_w = float(q @ w / q.sum())
	big_a = float(q @ b @ q / (q.sum() ** 2 - (q * q).sum()))
	return big_w, big_a, (big_w - big_a) / (1 - big_a)


def pages(stem, rating, ids, broken, vectors):
	"""{id: (all-pages rows, ok rows)} for one set, plus counts of why pages left the broken-free set."""
	out, why = {i: ([], []) for i in ids}, {"rated broken": 0, "rules broken": 0, "retry not rendered": 0, "render failed": 0, "no vectors": 0}
	for b in BATCHES:
		final = OUTPUTS / stem / f"batch{b}" / "final.jsonl"
		source = {r["id"]: r["source"] for r in map(json.loads, open(final))} if final.exists() else {}
		have, failed = {}, {}
		for f in (f"{stem}_batch{b}", f"{stem}_retry_batch{10 + b}"):
			z = np.load(RENDERS / f / vectors) if (RENDERS / f / vectors).exists() else None
			have[f] = dict(zip(z["ids"].tolist(), z["vecs"])) if z is not None else {}
			r = RENDERS / f / "render.jsonl"  # a blank or failed render may still have layout vectors but no style vectors
			failed[f] = {x["id"] for x in map(json.loads, open(r)) if not x["ok"] or x.get("blank")} if r.exists() else set()
		for i in ids:
			src = source.get(i, "original")
			folder = f"{stem}_retry_batch{10 + b}" if src == "retry" and i in have[f"{stem}_retry_batch{10 + b}"] else f"{stem}_batch{b}"
			if i in failed[folder]:
				why["render failed"] += 1
				continue
			if i not in have[folder]:
				why["no vectors"] += 1
				continue
			row = have[folder][i]
			out[i][0].append(row)
			reason = ("rated broken" if (f"{rating}_b{b}", i) in broken else "rules broken" if src == "broken"
				else "retry not rendered" if src == "retry" and folder == f"{stem}_batch{b}" else None)
			if reason:
				why[reason] += 1
			else:
				out[i][1].append(row)
	return out, why


def main():
	ap = argparse.ArgumentParser()
	ap.add_argument("--ids", required=True, help="file with one brief id per line")
	ap.add_argument("--human", required=True, help="human render folder")
	ap.add_argument("--human-broken", action="append", default=[], help="rating file; only its 'human' entries are read")
	ap.add_argument("--set", action="append", required=True, help="NAME=STEM:RATING")
	ap.add_argument("--broken", action="append", default=[], help="rating file with {'broken': [[name, id], ...]}")
	ap.add_argument("--compare", action="append", default=[], help="A,B: print B - A")
	ap.add_argument("--vectors", default="embeddings.npz")
	ap.add_argument("--sigma", type=float)
	ap.add_argument("--draws", type=int, default=200)
	ap.add_argument("--boot", type=int, default=2000)
	ap.add_argument("--seed", type=int, default=0)
	a = ap.parse_args()
	ids = [l.strip() for l in open(a.ids) if l.strip()]
	broken = {tuple(p) for f in a.broken for p in json.load(open(f))["broken"]}
	human_bad = {i for f in a.human_broken for s, i in json.load(open(f))["broken"] if s == "human"}
	sets = {n: v.split(":") for n, v in (s.split("=", 1) for s in a.set)}
	for pair in a.compare:
		assert set(pair.split(",")) <= set(sets), f"--compare {pair}: unknown set"
	z = np.load(pathlib.Path(a.human) / a.vectors)
	euclidean = "metric" in z.files and str(z["metric"]) == "euclidean"
	human_have = [i for i in ids if i in set(z["ids"].tolist())]
	human = dict(zip(human_have, load(a.human, human_have, a.vectors)))
	sigma = None
	if euclidean:
		d = distances(np.array(list(human.values())), True)
		sigma = a.sigma or float(np.median(d[~np.eye(len(d), dtype=bool)]))
		print(f"sigma = {sigma:.6g} ({'from --sigma' if a.sigma else 'median pair distance of the human pages'})")
	data = {}
	for name, (stem, rating) in sets.items():
		data[name], why = pages(stem, rating, ids, broken, a.vectors)
		print(f"{name}: {sum(len(v[0]) for v in data[name].values())} pages, {sum(len(v[1]) for v in data[name].values())} ok; "
			+ ", ".join(f"{k} {v}" for k, v in why.items() if v))
	print(f"human: {len(human)} pages, {len([i for i in human if i not in human_bad])} ok")
	rng = np.random.default_rng(a.seed)
	for mode, k in (("All pages", 0), ("Broken-free", 1)):
		page = {n: {i: np.array(v[k]) for i, v in d.items()} for n, d in data.items()}
		h_ok = [i for i in ids if i in human and (k == 0 or i not in human_bad)]
		wa_ids = [i for i in ids if all(len(p[i]) >= 2 for p in page.values())]
		v_ids = [i for i in h_ok if all(len(p[i]) >= 1 for p in page.values())]
		few = lambda n: " (too few briefs: reported, not interpreted)" if n < MIN_BRIEFS else ""
		print(f"\n## {mode}\nW, A on {len(wa_ids)} briefs{few(len(wa_ids))}; Vendi on {len(v_ids)} briefs{few(len(v_ids))}")
		if not wa_ids or not v_ids:
			print("nothing to score: some set has no brief with enough pages")
			continue
		blocks = {n: brief_blocks([p[i] for i in wa_ids], sigma) for n, p in page.items()}
		hx = np.array([human[i] for i in v_ids])
		h_vendi = vendi(hx, sigma)
		pick = lambda n, rows: np.array([page[n][i][rng.integers(len(page[n][i]))] for i in rows])
		pct = {n: 100 * np.mean([vendi(pick(n, v_ids), sigma) for _ in range(a.draws)]) / h_vendi for n in page}
		wn, vn = len(wa_ids), len(v_ids)
		boot = [(np.bincount(rng.integers(0, wn, wn), minlength=wn), rng.choice(vn, vn // 2, replace=False)) for _ in range(a.boot)]
		rep = {n: [] for n in page}
		for q, s in boot:
			hv = vendi(hx[s], sigma)
			for n in page:
				rows = [v_ids[j] for j in s]
				rep[n].append((wa(*blocks[n], q)[2], 100 * vendi(pick(n, rows), sigma) / hv))
		rep = {n: np.array(r) for n, r in rep.items()}
		ci = lambda v: "[{:.3f}, {:.3f}]".format(*np.percentile(v, [2.5, 97.5]))
		cip = lambda est, v: "[{:.1f}, {:.1f}]".format(*half_interval(est, v))
		print(f"human Vendi {h_vendi:.3f} of {vn}")
		print(f"{'set':<20}{'W':>7}{'A':>7}   {'content sensitivity [95%]':<30}{'Vendi % of human [95%]'}")
		for n in page:
			w_, a_, cs = wa(*blocks[n])
			print(f"{n:<20}{w_:>7.3f}{a_:>7.3f}   {cs:>6.3f} {ci(rep[n][:, 0]):<22}{pct[n]:>6.1f} {cip(pct[n], rep[n][:, 1])}")
		for pair in a.compare:
			x, y = pair.split(",")
			dcs, dp = wa(*blocks[y])[2] - wa(*blocks[x])[2], pct[y] - pct[x]
			diff = rep[y] - rep[x]
			print(f"{y} - {x}: content sensitivity {dcs:+.3f} {ci(diff[:, 0])}, Vendi % of human {dp:+.1f} {cip(dp, diff[:, 1])}")


if __name__ == "__main__":
	main()
