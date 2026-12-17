"""Merge two raters' font mood and shape scores into the files src/style.py reads.

Usage:
	python -m src.font_moods merge --r1 DIR --r2 DIR --meta FILE [--out-moods configs/font_moods.csv --out-shape configs/font_shape_extra.csv]

Each rater DIR has moods.csv (family, confidence, <the 20 moods>, integers 0-100, one row per family) and shape.csv
(family, tag, score). FILE is JSON: "moods" (tag paths such as /Expressive/Calm), "anchors" (calibration families, left out
of the check against Google), "shape_tags". Rule fixed in STYLE_METHODS.md: a mood whose two raters correlate below 0.5
(Spearman, across all families) is dropped; a kept mood's score is the mean of the two raters, to 1 decimal. The check
against Google's own scores (configs/font_tags.csv) is reported only. Shape scores are averaged over the raters (a tag only
one gave counts 0 for the other) into the 4-column font_tags format. Method: STYLE_METHODS.md."""
import argparse, csv, json, pathlib
import numpy as np
from src.style import norm_family

GOOGLE_FILE = pathlib.Path("configs/font_tags.csv")
MIN_RHO = 0.5


def ranks(v):  # tied values share their average rank (same helper as inside src.score.layout_correlation)
	u, inv, c = np.unique(v, return_inverse=True, return_counts=True)
	return (np.cumsum(c) - (c - 1) / 2)[inv]


def spearman(x, y):
	"""Spearman rho; nan if fewer than 3 values or one side is constant."""
	if len(x) < 3:
		return float("nan")
	with np.errstate(invalid="ignore"):
		return float(np.corrcoef(ranks(np.asarray(x)), ranks(np.asarray(y)))[0, 1])


def read_rater(d, moods):
	"""-> ({family: [score per mood, in `moods` order]}, {family: {tag: score}}); SystemExit on any bad input."""
	names = [m.rsplit("/", 1)[-1] for m in moods]
	path = pathlib.Path(d) / "moods.csv"
	rows = list(csv.reader(path.open(newline="")))
	head = rows[0] if rows else []
	if head[:1] != ["family"] or [m for m in names if m not in head]:
		raise SystemExit(f"{path}:1: want header family,...,<all 20 moods>; missing {[m for m in names if m not in head]}")
	idx = [head.index(m) for m in names]
	scores = {}
	for n, r in enumerate(rows[1:], 2):
		try:
			if len(r) != len(head):
				raise ValueError
			v = [int(r[i]) for i in idx]
			if not all(0 <= x <= 100 for x in v):
				raise ValueError
		except ValueError:
			raise SystemExit(f"{path}:{n}: want {len(head)} columns and integer moods 0-100; got {r}") from None
		if norm_family(r[0]) in scores:
			raise SystemExit(f"{path}:{n}: family {r[0]!r} appears twice")
		scores[norm_family(r[0])] = v
	path = pathlib.Path(d) / "shape.csv"
	shape = {}
	for n, r in enumerate(csv.reader(path.open(newline="")), 1):
		if n == 1 and r[:2] == ["family", "tag"]:
			continue
		try:
			if len(r) != 3:
				raise ValueError
			shape.setdefault(norm_family(r[0]), {})[r[1]] = float(r[2])
		except ValueError:
			raise SystemExit(f"{path}:{n}: want family, tag, score; got {r}") from None
	return scores, shape


def read_google(path, moods):
	"""{family: {mood tag path: score}} from the plain (empty axis) rows of the font_tags file that are mood tags."""
	out = {}
	for r in csv.reader(path.open(newline="")):
		if len(r) == 4 and not r[1] and r[2] in moods:
			out.setdefault(norm_family(r[0]), {})[r[2]] = float(r[3])
	return out


def merge(r1, r2, meta, out_moods, out_shape):
	meta = json.load(open(meta))
	moods = meta["moods"]
	names = [m.rsplit("/", 1)[-1] for m in moods]
	anchors = {norm_family(a) for a in meta["anchors"]}
	(m1, s1), (m2, s2) = read_rater(r1, moods), read_rater(r2, moods)
	if set(m1) != set(m2):
		raise SystemExit(f"the raters' family sets differ: only rater 1 {sorted(set(m1) - set(m2))}, only rater 2 {sorted(set(m2) - set(m1))}")
	fams = sorted(m1)
	a1, a2 = np.array([m1[f] for f in fams], dtype=float), np.array([m2[f] for f in fams], dtype=float)
	google = read_google(GOOGLE_FILE, set(moods))
	print(f"{'mood':<14}{'rho r1-r2':>10}  {'':<8}{'n1':>5}{'rho1':>7}{'n2':>5}{'rho2':>7}   (n, rho vs Google, anchors left out)")
	rho, valid, kept = [], [[], []], []
	for j, (tag, name) in enumerate(zip(moods, names)):
		rho.append(spearman(a1[:, j], a2[:, j]))
		kept.append(rho[j] >= MIN_RHO)  # nan (a constant rater) is dropped too
		pick = [i for i, f in enumerate(fams) if f not in anchors and tag in google.get(f, {})]
		g = [google[fams[i]][tag] for i in pick]
		for k, a in enumerate((a1, a2)):
			valid[k].append((len(pick), spearman(a[pick, j], g)))
		print(f"{name:<14}{rho[j]:>10.3f}  {'kept' if kept[j] else 'dropped':<8}{valid[0][j][0]:>5}{valid[0][j][1]:>7.3f}{valid[1][j][0]:>5}{valid[1][j][1]:>7.3f}")
	med = lambda v: float(np.nanmedian(v)) if not np.isnan(v).all() else float("nan")
	print(f"median over moods: rho r1-r2 {med(rho):.3f}, vs Google r1 {med([v[1] for v in valid[0]]):.3f}, r2 {med([v[1] for v in valid[1]]):.3f}")
	print(f"{sum(kept)} of {len(moods)} moods kept, {len(fams)} families")
	mean = np.round((a1 + a2) / 2, 1)
	with open(out_moods, "w", newline="") as f:
		w = csv.writer(f)
		w.writerow(["family"] + [n for n, k in zip(names, kept) if k])
		for fam, row in zip(fams, mean):
			w.writerow([fam] + [f"{x:g}" for x, k in zip(row, kept) if k])
	both = sorted(set(s1) & set(s2))
	with open(out_shape, "w", newline="") as f:
		w = csv.writer(f)
		for fam in both:
			for tag in sorted(set(s1[fam]) | set(s2[fam])):
				w.writerow([fam, "", tag, f"{(s1[fam].get(tag, 0) + s2[fam].get(tag, 0)) / 2:g}"])
	print(f"shape: {len(both)} families in both raters' shape.csv (rater 1 has {len(s1)}, rater 2 has {len(s2)})")


def main():
	ap = argparse.ArgumentParser()
	sub = ap.add_subparsers(dest="cmd", required=True)
	m = sub.add_parser("merge")
	m.add_argument("--r1", required=True)
	m.add_argument("--r2", required=True)
	m.add_argument("--meta", required=True)
	m.add_argument("--out-moods", default="configs/font_moods.csv")
	m.add_argument("--out-shape", default="configs/font_shape_extra.csv")
	a = ap.parse_args()
	merge(a.r1, a.r2, a.meta, a.out_moods, a.out_shape)


if __name__ == "__main__":
	main()
