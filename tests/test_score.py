"""Self-check for the Vendi score in src/score.py. Run from the repo root: python -m tests.test_score"""
import numpy as np
from src.score import compare, pair_distance, vendi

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
# The check keeps how far apart pages are: a tight copy of a spread-out set scores far lower on both measures.
assert pair_distance(tight) < 0.1 * pair_distance(spread)
assert abs(pair_distance(same)) < 1e-9 and abs(pair_distance(np.eye(10)) - 1) < 1e-9
diff, (lo, hi), p = compare(spread, tight, 300, rng, pair_distance)
assert diff < 0 and hi < 0 and p < 0.05
print("all checks passed")
