"""Self-check for the Vendi score in src/score.py. Run from the repo root: python -m tests.test_score"""
import contextlib, io, pathlib, sys, tempfile
import numpy as np
from src import score
from src.score import compare, half_interval, layout_correlation, pair_distance, vendi

rng = np.random.default_rng(0)
same = np.tile([[1.0, 0, 0]], (10, 1))
assert abs(vendi(same) - 1) < 1e-6  # ten identical layouts count as one
assert abs(vendi(np.eye(10)) - 10) < 1e-6  # ten unrelated layouts count as ten
two = np.array([[1.0, 0]] * 5 + [[0, 1.0]] * 5)
assert abs(vendi(two) - 2) < 1e-6  # two equal groups count as two
spread = rng.normal(size=(30, 8)); spread /= np.linalg.norm(spread, axis=1, keepdims=True)
tight = spread * 0.2 + np.array([1.0] + [0] * 7); tight /= np.linalg.norm(tight, axis=1, keepdims=True)
diff, (lo, hi), p = compare(spread, tight, 500, rng)
assert diff < 0 and hi < 0 and p < 0.05, (diff, lo, hi, p)  # a tight cluster is clearly less diverse
diff, (lo, hi), p = compare(spread, spread, 200, rng)
assert diff == 0 and p > 0.5  # a set against itself shows no difference
# half_interval centres on the estimate, not on the draws: draws 0..100 (mean 50) around an estimate of 7.
lo, hi = half_interval(7.0, np.arange(101.0))
assert abs(lo - (7 - 47.5)) < 1e-9 and abs(hi - (7 + 47.5)) < 1e-9, (lo, hi)
# The check keeps how far apart pages are: a tight copy of a spread-out set scores far lower on both measures.
assert pair_distance(tight) < 0.1 * pair_distance(spread)
assert abs(pair_distance(same)) < 1e-9 and abs(pair_distance(np.eye(10)) - 1) < 1e-9
diff, (lo, hi), p = compare(spread, tight, 300, rng, pair_distance)
assert diff < 0 and hi < 0 and p < 0.05

# RBF Vendi for Euclidean tracks.
pts = np.tile([[3.0, 4.0]], (10, 1))
assert abs(vendi(pts, sigma=2.0) - 1) < 1e-6  # identical points count as one
far = np.arange(10)[:, None] * np.array([[100.0, 0]])
assert abs(vendi(far, sigma=1.0) - 10) < 1e-6  # far-apart points with a small sigma count as ten
# Euclidean pair distance on a hand-computed example: pairs 3, 4, 5 -> mean 4.
tri = np.array([[0.0, 0], [3, 0], [0, 4]])
assert abs(pair_distance(tri, euclidean=True) - 4) < 1e-9
assert np.all(np.diag(score.distances(tri, True)) == 0)
# layout_correlation on a known answer. Layout: unit rows on an arc at angles 0, .1, .4, .9, so its pair distances
# (cosine) rank like the angle gaps .1, .4, .9, .3, .8, .5 -> ranks 1, 3, 6, 2, 5, 4 for pairs 01 02 03 12 13 23.
unit = lambda v: v / np.linalg.norm(v, axis=1, keepdims=True)
ang = np.array([0, 0.1, 0.4, 0.9])
lay = np.stack([np.cos(ang), np.sin(ang)], 1)
assert abs(layout_correlation(ang[:, None], lay, True) - 1) < 1e-9  # same order -> 1
assert abs(layout_correlation(lay, lay, False) - 1) < 1e-9
grid = np.array([[0.0], [1], [2], [3]])  # Euclidean distances 1, 2, 3, 1, 2, 1: ties share ranks 2, 4.5, 6, 2, 4.5, 2
assert abs(layout_correlation(grid, lay, True) - np.corrcoef([2, 4.5, 6, 2, 4.5, 2], [1, 3, 6, 2, 5, 4])[0, 1]) < 1e-9

# CLI: sigma fixed across draws, and the two argument errors.
def save(folder, vecs, **extra):
	folder.mkdir()
	np.savez(folder / "color.npz", ids=np.array([str(n) for n in range(len(vecs))]), vecs=vecs, **extra)
def run(*args):
	out, err = io.StringIO(), io.StringIO()
	old = sys.argv
	sys.argv = ["score", *args]
	try:
		with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
			score.main()
	except SystemExit as e:
		return e.code, err.getvalue()
	finally:
		sys.argv = old
	return out.getvalue(), err.getvalue()
with tempfile.TemporaryDirectory() as t:
	t = pathlib.Path(t)
	save(t / "r", rng.normal(size=(12, 4)), metric=np.array("euclidean"))
	save(t / "o", rng.normal(size=(12, 4)) * 2, metric=np.array("euclidean"))
	save(t / "c", unit(rng.normal(size=(12, 4))))  # no metric key: cosine
	save(t / "u", unit(rng.normal(size=(12, 4))), metric=np.array("cosine"))
	sets = ["--set", f"r={t / 'r'}", "--set", f"o={t / 'o'}", "--vectors", "color.npz", "--boot", "20"]
	seen = set()
	real = score.vendi
	score.vendi = lambda x, sigma=None: (seen.add(sigma), real(x, sigma))[1]
	try:
		out, _ = run(*sets, "--sigma", "2.5")
		assert seen == {2.5, 1.25, 5.0}, seen  # one sigma for every draw, in all three rows
		seen.clear()
		out, _ = run(*sets)
	finally:
		score.vendi = real
	assert len(seen) == 3, seen  # the median is also computed once, not per draw
	assert "median pair distance of r" in out and "Vendi at sigma" in out and "Layout correlation skipped" in out
	code, err = run("--set", f"c={t / 'c'}", "--set", f"u={t / 'u'}", "--vectors", "color.npz", "--sigma", "1")
	assert code == 2 and "--sigma needs a Euclidean" in err, (code, err)
	code, err = run("--set", f"r={t / 'r'}", "--set", f"c={t / 'c'}", "--vectors", "color.npz")
	assert code == 2 and "different metrics" in err, (code, err)
	out, _ = run("--set", f"c={t / 'c'}", "--set", f"u={t / 'u'}", "--vectors", "color.npz", "--boot", "20")
	assert "Vendi (main)" in out  # cosine files, with or without a metric key, keep the plain output
	for n in "rou":  # layout correlation prints when every folder also has an embeddings.npz
		np.savez(t / n / "embeddings.npz", ids=np.array([str(k) for k in range(12)]), vecs=unit(rng.normal(size=(12, 4))))
	out, _ = run(*sets)
	assert "Spearman correlation of pair distances with layout" in out and "Layout correlation skipped" not in out
print("all checks passed")
