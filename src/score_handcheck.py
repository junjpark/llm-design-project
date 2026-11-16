"""Score the hand check and apply the decision rule in handcheck/README.md.

Usage:
	python -m src.score_handcheck [--dir handcheck]
"""
import argparse
import csv
import pathlib

QUESTIONS = ["made_up", "missing", "leak", "wrong_purpose"]
FAIL_LIMIT = 5


def load(path):
	rows = {}
	for r in csv.DictReader(open(path, newline="")):
		marks = {q: r[q].strip().lower() for q in QUESTIONS}
		bad = [q for q, v in marks.items() if v not in ("y", "n")]
		assert not bad, f"{path} item {r['n']}: {bad} must be y or n"
		rows[int(r["n"])] = {q: v == "y" for q, v in marks.items()}
	return rows


def agreement(a, b):
	shared = sorted(set(a) & set(b))
	return {q: sum(a[n][q] == b[n][q] for n in shared) for q in QUESTIONS}, len(shared)


def main():
	ap = argparse.ArgumentParser()
	ap.add_argument("--dir", default="handcheck")
	d = pathlib.Path(ap.parse_args().dir)

	a, b = load(d / "rater_A.csv"), load(d / "rater_B.csv")
	combined = {n: {q: a.get(n, {}).get(q, False) or b.get(n, {}).get(q, False) for q in QUESTIONS} for n in set(a) | set(b)}
	assert len(combined) == 50, f"expected 50 rated items, found {len(combined)}"

	counts = {q: sum(r[q] for r in combined.values()) for q in QUESTIONS}
	failures = sum(r["made_up"] or r["missing"] for r in combined.values())
	print("partner ratings, 50 briefs:", counts)
	print(f"failures (made_up or missing): {failures} of 50, limit {FAIL_LIMIT}")
	print("decision:", "Llama passes" if failures <= FAIL_LIMIT else "compare Mistral Small on the same 50")

	agree, n = agreement(a, b)
	print(f"partner agreement on {n} shared items:", {q: f"{k}/{n}" for q, k in agree.items()})

	claude_path = d / "claude.csv"
	if claude_path.exists():
		c = load(claude_path)
		print("claude ratings, 50 briefs:", {q: sum(r[q] for r in c.values()) for q in QUESTIONS})
		agree, n = agreement(combined, c)
		print(f"claude vs combined partners on {n} items:", {q: f"{k}/{n}" for q, k in agree.items()})


if __name__ == "__main__":
	main()
