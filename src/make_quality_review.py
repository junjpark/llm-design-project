"""Set up the quality rating of the 484 human pages. See quality/README.md.

Usage:
	python -m src.make_quality_review

Writes data/review/<order>_<id>/ with the page's .html, .png, and the placeholder rick.jpg the HTML needs,
and the rating sheets quality/rater_A.csv and quality/rater_B.csv. Folders are numbered in the same random
order as the sheets, so a rater can go down the sheet and open the folders in order.
"""
import csv
import pathlib
import random
import shutil

SRC = pathlib.Path("data/design2code")
REVIEW = pathlib.Path("data/review")
SHEETS = pathlib.Path("quality")
SEED = 4902
SHARED = 30  # pages both raters label, to measure agreement


def assign(ids):
	"""Random order; the first SHARED pages go to both raters, the rest alternate A, B."""
	order = random.Random(SEED).sample(sorted(ids, key=int), len(ids))
	return [(n, pid, "both" if n <= SHARED else "AB"[n % 2]) for n, pid in enumerate(order, 1)]


def main():
	ids = [p.stem for p in SRC.glob("*.html")]
	assert len(ids) == 484, f"expected 484 pages, found {len(ids)}"
	rows = assign(ids)

	for n, pid, _ in rows:
		folder = REVIEW / f"{n:03d}_{pid}"
		folder.mkdir(parents=True, exist_ok=True)
		for name in (f"{pid}.html", f"{pid}.png", "rick.jpg"):
			shutil.copy2(SRC / name, folder / name)

	SHEETS.mkdir(exist_ok=True)
	for rater in "AB":
		path = SHEETS / f"rater_{rater}.csv"
		if path.exists():
			print(f"{path} exists, not overwriting ratings")
			continue
		with path.open("w", newline="") as f:
			w = csv.writer(f)
			w.writerow(["order", "id", "folder", "shared", "label", "notes"])
			for n, pid, who in rows:
				if who in (rater, "both"):
					w.writerow([n, pid, f"{n:03d}_{pid}", "yes" if who == "both" else "", "", ""])
		print(f"wrote {path}")
	print(f"wrote {len(rows)} folders to {REVIEW}")


if __name__ == "__main__":
	main()
