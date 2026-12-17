"""Layout diversity (Vendi score) of page sets, with paired comparisons against the human set.

Usage:
	python -m src.score --set human=data/renders/human --set gemma_it=data/renders/gemma_it_batch1 \
		[--ids 341,1800] [--exclude broken.json] [--boot 2000] [--vectors color.npz] [--sigma 11.8]

Each --set names a render folder that has embeddings.npz (src/embed.py), or the file given by --vectors (a
style track from src/style.py). All sets are scored on the same page
ids, the ids every set has (or --ids), so every score covers the same briefs and the same number of pages.
--exclude drops briefs listed as broken in a JSON file ({"broken": [[set, id], ...]}) from every set at once,
which keeps the sets paired.

Vendi score: K is the cosine similarity of every pair of pages; the score is exp(entropy of the eigenvalues
of K / n). It reads as an effective number of distinct layouts, from 1 (all the same) to n (all different).
This plain score is the main measure (decided 2026-11-17, before the full run). Wireframes all look alike to
DINOv2 (pairwise cosine 0.75 to 0.98), so plain scores sit near 1 and only differences are read.

Check: mean pair distance, the average of 1 - cosine similarity over every pair of pages in a set: how
different two pages from the set are, on average. Unlike Vendi it ignores whether pages form separate groups,
so agreement between the two means something. A finding counts as robust when both measures agree on it.
(Centering each set on its own mean was tried first and dropped: rescaling the centered vectors throws away
how far apart pages are, so a tight cluster of near-identical pages scored almost like a spread-out set.)
The first set is the reference. For every other set the script reports the difference from it, with a
half-sample 95% interval (see half_interval; the same half of the briefs for both sets, so pairs stay
together) and a permutation p-value (each brief's two pages swapped between the sets at random).

Style tracks: each file says in its "metric" key whether its rows are unit vectors compared by cosine (no key
means cosine, so embeddings.npz is scored exactly as before) or points compared by Euclidean distance. All sets
must use the same metric. For Euclidean files the kernel is RBF, k = exp(-d^2 / (2 sigma^2)), because cosine
would throw away how far apart the points are. sigma is the median pair distance of the reference set on the scored
ids (printed), or --sigma. It is fixed before the half-sample and permutation draws, never re-estimated inside one,
so every draw and every set is scored on the same scale. Vendi is also shown at 0.5 and 2 sigma to see whether
the finding depends on sigma. The mean pair distance does not use sigma. For a track other than layout, the
Spearman correlation of each set's pair distances with layout's shows how much the track repeats layout."""
import argparse, functools, json, pathlib
import numpy as np


def distances(x, euclidean=False):
	"""Pair distance matrix: 1 - cosine for unit rows, else Euclidean."""
	if not euclidean:
		return 1 - x @ x.T
	sq = (x * x).sum(1)
	d = np.sqrt(np.clip(sq[:, None] + sq[None] - 2 * x @ x.T, 0, None))
	np.fill_diagonal(d, 0)
	return d


def vendi(x, sigma=None):
	"""Vendi score of the rows of x. sigma None: unit rows, cosine kernel. Else x are points and the kernel is
	RBF, exp(-d^2 / (2 sigma^2)); the caller fixes sigma, it is never estimated inside a resampling draw."""
	k = x @ x.T if sigma is None else np.exp(-distances(x, True) ** 2 / (2 * sigma ** 2))
	ev = np.clip(np.linalg.eigvalsh(k), 0, None)
	ev = ev[ev > 1e-12] / ev.sum()
	return float(np.exp(-(ev * np.log(ev)).sum()))


def pair_distance(x, euclidean=False):
	"""Mean distance over every pair of different pages (the rows of x): 1 - cosine for unit rows, else Euclidean."""
	return float(distances(x, euclidean)[~np.eye(len(x), dtype=bool)].mean())


def layout_correlation(x, layout, euclidean):
	"""Spearman correlation of the pair distances of x with those of layout (unit rows), same pages."""
	def ranks(v):  # tied values share their average rank
		u, inv, c = np.unique(v, return_inverse=True, return_counts=True)
		return (np.cumsum(c) - (c - 1) / 2)[inv]
	i = np.triu_indices(len(x), 1)
	return float(np.corrcoef(ranks(distances(x, euclidean)[i]), ranks(distances(layout)[i]))[0, 1])


def load(folder, ids, vectors="embeddings.npz"):
	z = np.load(pathlib.Path(folder) / vectors)
	row = {i: n for n, i in enumerate(z["ids"].tolist())}
	return z["vecs"][[row[i] for i in ids]]


def half_interval(est, draws):
	"""95% interval from half-sample draws (each draw scores half the briefs, picked without repeats): est minus the
	97.5th and 2.5th percentiles of the draws' deviations from their mean. Replaces the bootstrap (2026-12-18): a
	brief drawn twice adds a copy of a page, which lowers Vendi more the more diverse the set, so bootstrap intervals
	sat off the estimate (82% coverage for Vendi % of human on color roles). A half-sample has about the full
	sample's variance and no copies. Simulation and coverage: quality/vendi_interval_sim.md."""
	dev = np.asarray(draws) - np.mean(draws)
	return est - np.percentile(dev, 97.5), est - np.percentile(dev, 2.5)


def compare(ref, other, boot, rng, score=vendi):
	"""Difference score(other) - score(ref), with a paired half-sample interval and a paired permutation p-value."""
	diff = score(other) - score(ref)
	n = len(ref)
	draws = [score(other[s]) - score(ref[s]) for s in (rng.choice(n, n // 2, replace=False) for _ in range(boot))]
	swaps = []
	for _ in range(boot):
		flip = rng.random(n) < 0.5
		a, b = np.where(flip[:, None], other, ref), np.where(flip[:, None], ref, other)
		swaps.append(score(b) - score(a))
	p = (1 + sum(abs(s) >= abs(diff) for s in swaps)) / (1 + boot)
	return diff, half_interval(diff, draws), p


def main():
	ap = argparse.ArgumentParser()
	ap.add_argument("--set", action="append", required=True, help="name=render folder; the first is the reference")
	ap.add_argument("--ids")
	ap.add_argument("--exclude")
	ap.add_argument("--boot", type=int, default=2000)
	ap.add_argument("--seed", type=int, default=0)
	ap.add_argument("--vectors", default="embeddings.npz", help="vector file in each folder")
	ap.add_argument("--sigma", type=float, help="RBF width for Euclidean files; default the reference set's median pair distance")
	a = ap.parse_args()
	sets = dict(s.split("=", 1) for s in a.set)
	files = [np.load(pathlib.Path(f) / a.vectors) for f in sets.values()]
	metrics = {str(z["metric"]) if "metric" in z.files else "cosine" for z in files}
	if len(metrics) > 1:
		ap.error(f"the sets use different metrics: {sorted(metrics)}")
	euclidean = metrics == {"euclidean"}
	if a.sigma is not None and not euclidean:
		ap.error("--sigma needs a Euclidean vector file; this one is cosine")
	have = [set(z["ids"].tolist()) for z in files]
	ids = sorted(set.intersection(*have) & (set(a.ids.split(",")) if a.ids else set.union(*have)), key=lambda s: (len(s), s))
	if a.exclude:
		bad = {i for _, i in json.load(open(a.exclude))["broken"]}
		ids = [i for i in ids if i not in bad]
	x = {name: load(f, ids, a.vectors) for name, f in sets.items()}
	names = list(sets)
	rng = np.random.default_rng(a.seed)
	print(f"{len(ids)} briefs in every set{' (broken briefs excluded on all sides)' if a.exclude else ''}; Vendi runs from 1 to {len(ids)}")
	if not euclidean:
		rows = (("Vendi (main)", vendi), ("Mean pair distance (check)", pair_distance))
	else:
		d = distances(x[names[0]], True)
		sigma = a.sigma if a.sigma is not None else float(np.median(d[~np.eye(len(d), dtype=bool)]))
		print(f"sigma = {sigma:.6g} ({'from --sigma' if a.sigma is not None else f'median pair distance of {names[0]}'})")
		rows = [(f"Vendi at sigma = {sigma * m:.4g}" + (" (main)" if m == 1 else ""), functools.partial(vendi, sigma=sigma * m)) for m in (1, 0.5, 2)]
		rows.append(("Mean pair distance (check)", functools.partial(pair_distance, euclidean=True)))
	for label, score in rows:
		print(f"\n{label}\n{'set':<14}{'score':>8}   difference from {names[0]} [95% interval], permutation p")
		print(f"{names[0]:<14}{score(x[names[0]]):>8.3f}")
		for name in names[1:]:
			diff, (lo, hi), p = compare(x[names[0]], x[name], a.boot, rng, score)
			print(f"{name:<14}{score(x[name]):>8.3f}   {diff:+.3f} [{lo:+.3f}, {hi:+.3f}], p = {p:.3f}")
	if a.vectors != "embeddings.npz":
		lay = [pathlib.Path(f) / "embeddings.npz" for f in sets.values()]
		if not all(f.exists() and set(ids) <= set(np.load(f)["ids"].tolist()) for f in lay):
			print("\nLayout correlation skipped: not every folder has an embeddings.npz covering these briefs")
		else:
			print("\nSpearman correlation of pair distances with layout\n" + "\n".join(
				f"{n:<14}{layout_correlation(x[n], load(f, ids), euclidean):>8.3f}" for n, f in zip(names, sets.values())))


if __name__ == "__main__":
	main()
