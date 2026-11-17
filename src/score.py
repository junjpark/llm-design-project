"""Layout diversity (Vendi score) of page sets, with paired comparisons against the human set.

Usage:
	python -m src.score --set human=data/renders/human --set gemma_it=data/renders/gemma_it_batch1 \
		[--ids 341,1800] [--exclude broken.json] [--boot 2000]

Each --set names a render folder that has embeddings.npz (src/embed.py). All sets are scored on the same page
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
bootstrap 95% interval (briefs resampled with replacement, the same draw for both sets, so pairs stay
together) and a permutation p-value (each brief's two pages swapped between the sets at random)."""
import argparse, json, pathlib
import numpy as np


def vendi(x):
	"""Vendi score of the rows of x, which are unit vectors."""
	k = x @ x.T
	ev = np.clip(np.linalg.eigvalsh(k), 0, None)
	ev = ev[ev > 1e-12] / ev.sum()
	return float(np.exp(-(ev * np.log(ev)).sum()))


def pair_distance(x):
	"""Mean of 1 - cosine similarity over every pair of different pages (the rows of x, unit vectors).
	A brief drawn twice by the bootstrap pairs with itself at distance 0, as in the Vendi score."""
	n = len(x)
	return float(1 - (x @ x.T)[~np.eye(n, dtype=bool)].mean())


def load(folder, ids):
	z = np.load(pathlib.Path(folder) / "embeddings.npz")
	row = {i: n for n, i in enumerate(z["ids"].tolist())}
	return z["vecs"][[row[i] for i in ids]]


def compare(ref, other, boot, rng, score=vendi):
	"""Difference score(other) - score(ref), with a paired bootstrap interval and a paired permutation p-value."""
	diff = score(other) - score(ref)
	n = len(ref)
	draws = [score(other[s]) - score(ref[s]) for s in (rng.integers(0, n, n) for _ in range(boot))]
	swaps = []
	for _ in range(boot):
		flip = rng.random(n) < 0.5
		a, b = np.where(flip[:, None], other, ref), np.where(flip[:, None], ref, other)
		swaps.append(score(b) - score(a))
	p = (1 + sum(abs(s) >= abs(diff) for s in swaps)) / (1 + boot)
	return diff, np.percentile(draws, [2.5, 97.5]), p


def main():
	ap = argparse.ArgumentParser()
	ap.add_argument("--set", action="append", required=True, help="name=render folder; the first is the reference")
	ap.add_argument("--ids")
	ap.add_argument("--exclude")
	ap.add_argument("--boot", type=int, default=2000)
	ap.add_argument("--seed", type=int, default=0)
	a = ap.parse_args()
	sets = dict(s.split("=", 1) for s in a.set)
	have = [set(np.load(pathlib.Path(f) / "embeddings.npz")["ids"].tolist()) for f in sets.values()]
	ids = sorted(set.intersection(*have) & (set(a.ids.split(",")) if a.ids else set.union(*have)), key=lambda s: (len(s), s))
	if a.exclude:
		bad = {i for _, i in json.load(open(a.exclude))["broken"]}
		ids = [i for i in ids if i not in bad]
	x = {name: load(f, ids) for name, f in sets.items()}
	names = list(sets)
	rng = np.random.default_rng(a.seed)
	print(f"{len(ids)} briefs in every set{' (broken briefs excluded on all sides)' if a.exclude else ''}; Vendi runs from 1 to {len(ids)}")
	for label, score in (("Vendi (main)", vendi), ("Mean pair distance (check)", pair_distance)):
		print(f"\n{label}\n{'set':<14}{'score':>8}   difference from {names[0]} [95% interval], permutation p")
		print(f"{names[0]:<14}{score(x[names[0]]):>8.3f}")
		for name in names[1:]:
			diff, (lo, hi), p = compare(x[names[0]], x[name], a.boot, rng, score)
			print(f"{name:<14}{score(x[name]):>8.3f}   {diff:+.3f} [{lo:+.3f}, {hi:+.3f}], p = {p:.3f}")


if __name__ == "__main__":
	main()
