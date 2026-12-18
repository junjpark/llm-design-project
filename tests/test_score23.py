"""Self-check for src/score23.py. Run from the repo root: python -m tests.test_score23"""
import itertools, json, pathlib, tempfile
import numpy as np
from src import score23
from src.score23 import brief_blocks, kernel, wa

rng = np.random.default_rng(0)
unit = lambda v: v / np.linalg.norm(v, axis=1, keepdims=True)


def brute(groups, sigma):
	"""W and A by looping over every pair, the definition in the module docstring."""
	k = lambda p, q: float(kernel(np.stack([p, q]), sigma)[0, 1])
	w = np.mean([np.mean([k(p, q) for p, q in itertools.combinations(g, 2)]) for g in groups])
	a = np.mean([np.mean([k(p, q) for p in g for q in h]) for g, h in itertools.combinations(groups, 2)]) if len(groups) > 1 else None
	return w, a


for sigma in (None, 1.5):  # cosine and RBF kernels
	groups = [unit(rng.normal(size=(n, 6))) if sigma is None else rng.normal(size=(n, 6)) for n in (2, 5, 3, 4)]
	w, a, cs = wa(*brief_blocks(groups, sigma))
	bw, ba = brute(groups, sigma)
	assert abs(w - bw) < 1e-9 and abs(a - ba) < 1e-9, (w, bw, a, ba)
	assert abs(cs - (bw - ba) / (1 - ba)) < 1e-9
	# A bootstrap draw with brief 1 twice and brief 3 left out equals brute force on that list, with no pair of a
	# brief's two copies counted as a different-brief pair.
	q = np.array([1, 2, 1, 0])
	w, a, _ = wa(*brief_blocks(groups, sigma), q)
	drawn = [groups[0], groups[1], groups[1], groups[2]]
	bw = np.mean([brute([g], sigma)[0] if len(g) > 1 else 0 for g in drawn])
	ba = np.mean([np.mean([float(kernel(np.stack([p, r]), sigma)[0, 1]) for p in drawn[i] for r in drawn[j]])
		for i, j in itertools.combinations(range(4), 2) if (i, j) != (1, 2)])
	assert abs(w - bw) < 1e-9 and abs(a - ba) < 1e-9, (w, bw, a, ba)

# Content sensitivity at its two ends: a brief's pages identical and briefs orthogonal -> 1; pages that ignore the
# brief (drawn from one distribution) -> about 0.
eye = np.eye(8)
assert abs(wa(*brief_blocks([np.tile(eye[i], (5, 1)) for i in range(8)], None))[2] - 1) < 1e-9
noise = [unit(rng.normal(size=(5, 50)) + 3) for _ in range(40)]
assert abs(wa(*brief_blocks(noise, None))[2]) < 0.05

# pages(): a set of 5 batches, with a retry, an unrendered retry, a rules-broken page, a rated broken page, a blank
# render and a failed render (both keep their vectors and drop out of all pages and broken-free).
with tempfile.TemporaryDirectory() as t:
	t = pathlib.Path(t)
	score23.RENDERS, score23.OUTPUTS = t / "r", t / "o"
	vec = lambda i, b: unit(np.array([[float(i), b, 1.0]]))[0]
	for b in score23.BATCHES:
		(t / "r" / f"s_batch{b}").mkdir(parents=True)
		np.savez(t / "r" / f"s_batch{b}" / "embeddings.npz", ids=np.array(["1", "2"]), vecs=np.stack([vec(1, b), vec(2, b)]))
	(t / "o" / "s" / "batch1").mkdir(parents=True)
	(t / "o" / "s" / "batch1" / "final.jsonl").write_text('{"id": "1", "source": "retry"}\n{"id": "2", "source": "broken"}\n')
	(t / "o" / "s" / "batch2").mkdir(parents=True)
	(t / "o" / "s" / "batch2" / "final.jsonl").write_text('{"id": "1", "source": "retry"}\n{"id": "2", "source": "original"}\n')
	(t / "r" / "s_retry_batch11").mkdir(parents=True)
	np.savez(t / "r" / "s_retry_batch11" / "embeddings.npz", ids=np.array(["1"]), vecs=vec(9, 9)[None])
	(t / "r" / "s_batch4" / "render.jsonl").write_text('{"id": "1", "ok": true, "blank": false}\n{"id": "2", "ok": false, "blank": true}\n')
	(t / "r" / "s_batch5" / "render.jsonl").write_text('{"id": "1", "ok": false, "error": "timeout"}\n{"id": "2", "ok": true, "blank": false}\n')
	out, why = score23.pages("s", "rs", ["1", "2"], {("rs_b3", "2")}, "embeddings.npz")
	assert why == {"rated broken": 1, "rules broken": 1, "retry not rendered": 1, "render failed": 2, "no vectors": 0}, why
	assert np.allclose(out["1"][0][0], vec(9, 9)) and np.allclose(out["1"][1][0], vec(9, 9))  # the retry page is used
	assert len(out["1"][0]) == 4 and len(out["1"][1]) == 3  # batch 5 failed to render; batch 2's retry was never rendered: all pages only
	assert len(out["2"][0]) == 4 and len(out["2"][1]) == 2  # batch 4 blank; batch 1 rules broken, batch 3 rated broken
print("all checks passed")
