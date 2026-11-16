"""Draw the random 50 briefs for the hand check and write the rating sheets. See handcheck/README.md.

Usage:
	python -m src.sample_handcheck [--briefs briefs/design2code.jsonl] [--out handcheck]
"""
import argparse
import csv
import json
import pathlib
import random

SEED = 4901
N = 50
SHEETS = {"rater_A.csv": range(1, 31), "rater_B.csv": range(21, 51), "claude.csv": range(1, 51)}
RATING_COLUMNS = ["made_up", "missing", "leak", "wrong_purpose", "notes"]


def draw(ids):
	return random.Random(SEED).sample(sorted(ids), N)


def main():
	ap = argparse.ArgumentParser()
	ap.add_argument("--briefs", default="briefs/design2code.jsonl")
	ap.add_argument("--out", default="handcheck")
	a = ap.parse_args()

	briefs = {r["id"]: r for r in map(json.loads, open(a.briefs))}
	sample = draw(briefs)
	out = pathlib.Path(a.out)
	out.mkdir(exist_ok=True)
	(out / "sample.json").write_text(json.dumps({"seed": SEED, "briefs": a.briefs, "ids": sample}, indent=1))

	for name, items in SHEETS.items():
		path = out / name
		if path.exists():
			print(f"{path} exists, not overwriting ratings")
			continue
		with path.open("w", newline="") as f:
			w = csv.writer(f)
			w.writerow(["n", "id", "status", "source", "purpose", "content", "brief"] + RATING_COLUMNS)
			for n in items:
				b = briefs[sample[n - 1]]
				w.writerow([n, b["id"], b["status"], b["source"], b["purpose"], "; ".join(b["content"]), b["brief"]] + [""] * len(RATING_COLUMNS))
		print(f"wrote {path} (items {items.start} to {items.stop - 1})")


if __name__ == "__main__":
	main()
