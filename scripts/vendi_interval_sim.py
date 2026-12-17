"""Coverage simulation that picked the half-sample interval for Vendi (src.score.half_interval, 2026-12-18).

Population: the 448 briefs with a human page and a Sonnet, Qwen and Gemma v5 batch-1 page (Study 1 pages,
used only as a population with a known answer). A "study" draws N briefs without replacement; truth is the mean
of the statistic over T such draws. Each method builds a 95% interval from one study; coverage counts how often
it holds the truth, and misses are split into low (interval below truth) and high.
Run from the repo root: .venv/bin/python scripts/vendi_interval_sim.py TRACK [S studies] [B replicates]
(the results in quality/vendi_interval_sim.md used S=500, B=1000 on embeddings, color, color_roles)
"""
import sys, numpy as np
sys.path.insert(0, ".")
from src.score import vendi, distances

R = "data/renders/"
SETS = {"human": "human", "sonnet": "sonnet_v5_batch1", "qwen": "qwen_inst_v5_batch1", "gemma": "gemma_it_v5_batch1"}
N, T = 76, 4000
track = sys.argv[1]
S = int(sys.argv[2]) if len(sys.argv) > 2 else 400
B = int(sys.argv[3]) if len(sys.argv) > 3 else 1000
rng = np.random.default_rng(0)

z = {k: np.load(R + f + f"/{track}.npz") for k, f in SETS.items()}
ids = sorted(set.intersection(*(set(v["ids"].tolist()) for v in z.values())))
X = {k: dict(zip(v["ids"].tolist(), v["vecs"]))  for k, v in z.items()}
X = {k: np.array([X[k][i] for i in ids]) for k in X}
euclid = "metric" in z["human"].files and str(z["human"]["metric"]) == "euclidean"
sigma = None
if euclid:
	d = distances(X["human"], True)
	sigma = float(np.median(d[~np.eye(len(d), dtype=bool)]))
K = {k: (x @ x.T if sigma is None else np.exp(-distances(x, True) ** 2 / (2 * sigma ** 2))) for k, x in X.items()}


def bvendi(k, idx):
	"""Vendi for each row of idx (shape r x n), from the population kernel k."""
	sub = k[idx[:, :, None], idx[:, None, :]]
	ev = np.clip(np.linalg.eigvalsh(sub), 0, None)
	ev = ev / ev.sum(1, keepdims=True)
	with np.errstate(divide="ignore", invalid="ignore"):
		h = -np.where(ev > 1e-12, ev * np.log(ev), 0).sum(1)
	return np.exp(h)


# self-check against src.score.vendi
_i = rng.choice(len(ids), N, replace=False)
assert abs(bvendi(K["qwen"], _i[None])[0] - vendi(X["qwen"][_i], sigma)) < 1e-6

STATS = {"qwen%": lambda v: 100 * v["qwen"] / v["human"], "gemma%": lambda v: 100 * v["gemma"] / v["human"],
	"sonnet%": lambda v: 100 * v["sonnet"] / v["human"],
	"sonnet-qwen": lambda v: 100 * (v["sonnet"] - v["qwen"]) / v["human"],
	"gemma-qwen": lambda v: 100 * (v["gemma"] - v["qwen"]) / v["human"]}


def stats(idx):
	v = {k: bvendi(K[k], idx) for k in K}
	return {s: f(v) for s, f in STATS.items()}


truth_draws = stats(np.array([rng.choice(len(ids), N, replace=False) for _ in range(T)]))
truth = {s: x.mean() for s, x in truth_draws.items()}
true_sd = {s: x.std() for s, x in truth_draws.items()}

METHODS = ["percentile", "basic", "basic-log", "half-sample", "oracle"]
hits = {s: {m: [0, 0, 0] for m in METHODS} for s in STATS}  # covered, missed low, missed high
shift = {s: [] for s in STATS}
for _ in range(S):
	study = rng.choice(len(ids), N, replace=False)
	est = stats(study[None])
	boot = stats(study[rng.integers(0, N, (B, N))])
	half = stats(np.array([rng.choice(study, N // 2, replace=False) for _ in range(B)]))
	for s in STATS:
		e = est[s][0]
		lo, hi = np.percentile(boot[s], [2.5, 97.5])
		shift[s].append(np.median(boot[s]) - e)
		iv = {"percentile": (lo, hi), "basic": (2 * e - hi, 2 * e - lo), "oracle": (e - 1.96 * true_sd[s], e + 1.96 * true_sd[s])}
		if s.endswith("%"):
			llo, lhi = np.percentile(np.log(boot[s]), [2.5, 97.5])
			iv["basic-log"] = (np.exp(2 * np.log(e) - lhi), np.exp(2 * np.log(e) - llo))
		else:
			iv["basic-log"] = iv["basic"]
		dev = half[s] - half[s].mean()  # a half-sample without replacement has about the variance of the full sample
		iv["half-sample"] = (e - np.percentile(dev, 97.5), e - np.percentile(dev, 2.5))
		for m, (a, b) in iv.items():
			hits[s][m][0 if a <= truth[s] <= b else 1 if b < truth[s] else 2] += 1

print(f"track {track}: {len(ids)} population briefs, N={N}, {S} studies x {B} replicates, truth from {T} draws"
	+ (f", sigma {sigma:.4g}" if sigma else ""))
print(f"{'stat':12} {'truth':>7} {'true sd':>8} {'boot shift':>10}   " + "  ".join(f"{m:>18}" for m in METHODS))
for s in STATS:
	cells = "  ".join(f"{100 * h[0] / S:5.1f} ({100 * h[1] / S:4.1f}/{100 * h[2] / S:4.1f})" for h in hits[s].values())
	print(f"{s:12} {truth[s]:7.2f} {true_sd[s]:8.2f} {np.mean(shift[s]):10.2f}   {cells}")
print("cells: coverage % (missed low / missed high); boot shift = median of bootstrap stats minus the estimate")
print(f"finite population: N/{len(ids)} sampled without replacement, so a right-width interval covers ~"
	f"{100 * __import__('math').erf(1.96 / np.sqrt(1 - N / len(ids)) / np.sqrt(2)):.1f}% here (oracle uses the true sd, so it shows 95)")
