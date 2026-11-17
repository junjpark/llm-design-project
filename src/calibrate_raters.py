"""Calibration before the v4 rating: do Sonnet raters go easy on Sonnet pages?

Sonnet raters re-rate 150 of the 750 v3 blind pages that the Opus raters judged, 30 per set, and we compare.

	python -m src.calibrate_raters build      sample the pages, copy the exact screenshots Opus saw, new shuffle
	python -m src.calibrate_raters compare    after rater1.jsonl and rater2.jsonl exist: Sonnet vs Opus flags per set,
	                                          and a 20-page hand-check pack of Sonnet pages (fills handcheck/sheet.csv)

Sample per set, fixed seed: up to 10 pages that either Opus rater flagged, then pages neither flagged up to 30. The
Sonnet sets have only 5 flagged pages each, so a plain random 30 would hold almost no broken Sonnet page and could not
show a Sonnet rater missing one."""
import collections, csv, json, pathlib, random, shutil, sys
from src.blind_rating import RUBRIC, read

OLD = pathlib.Path("data/renders/v3briefs/blind")
NEW = pathlib.Path("data/renders/v3briefs/calib_sonnet")
PER_SET, FLAGGED, SEED, HAND = 30, 10, 4904, 20
SONNET = {"sonnet_b1", "sonnet_b2"}


def load(d):
	key = {int(n): tuple(v) for n, v in json.load(open(d / "key.json")).items()}
	(r1, e1), (r2, e2) = read(d / "rater1.jsonl"), read(d / "rater2.jsonl")
	if e1 or e2 or any(n not in r1 or n not in r2 for n in key):
		sys.exit(f"{d}: rater files have format errors or missing pages; run src.blind_rating check")
	return {key[n]: ((r1[n]["broken"] == "y") + (r2[n]["broken"] == "y")) for n in key}  # flags 0, 1 or 2


def build():
	opus, rng = load(OLD), random.Random(SEED)
	old_n = {tuple(v): n for n, v in json.load(open(OLD / "key.json")).items()}
	items = []
	for s in sorted({s for s, _ in opus}):
		pages = sorted(p for p in opus if p[0] == s)
		flagged = [p for p in pages if opus[p]]
		pick = rng.sample(flagged, min(FLAGGED, len(flagged)))
		pick += rng.sample([p for p in pages if not opus[p]], PER_SET - len(pick))
		assert len(set(pick)) == PER_SET and (s not in SONNET or set(flagged) <= set(pick))
		items += pick
	rng.shuffle(items)
	(NEW / "pages").mkdir(parents=True, exist_ok=False)  # never overwrite a started rating
	key = {}
	for n, p in enumerate(items, 1):
		shutil.copy(OLD / "pages" / f"{int(old_n[p]):03d}.png", NEW / "pages" / f"{n:03d}.png")
		key[n] = list(p)
	(NEW / "key.json").write_text(json.dumps(key, indent=1))
	(NEW / "RUBRIC.md").write_text(RUBRIC)
	(NEW / "chunks.json").write_text(json.dumps([[1, 75], [76, 150]]))
	print(f"{len(items)} pages -> {NEW}; Opus-flagged per set: " + ", ".join(
		f"{s} {sum(opus[p] > 0 for p in items if p[0] == s)}" for s in sorted({s for s, _ in items})))


def row(name, ps, opus, son):
	ob = [p for p in ps if opus[p] == 2]
	clean = [p for p in ps if opus[p] == 0]
	return (f"| {name} | {len(ps)} | {len(ob)} | {sum(opus[p] > 0 for p in ps)} | {sum(son[p] == 2 for p in ps)} | "
		f"{sum(son[p] > 0 for p in ps)} | {sum(son[p] == 2 for p in ob)} of {len(ob)} | {sum(son[p] > 0 for p in ob)} of {len(ob)} | "
		f"{sum(son[p] == 2 for p in clean)} of {len(clean)} |")


def compare():
	son = load(NEW)
	opus = {p: f for p, f in load(OLD).items() if p in son}
	sets = sorted({s for s, _ in son})
	print("Both = both raters flagged. Any = at least one did. Caught = Sonnet flags on pages both Opus raters flagged.\n")
	print("| Set | Pages | Opus both | Opus any | Sonnet both | Sonnet any | Caught (both) | Caught (any) | Sonnet both on Opus-clean |")
	print("| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
	for s in sets:
		print(row(s, [p for p in son if p[0] == s], opus, son))
	print(row("Sonnet pages", [p for p in son if p[0] in SONNET], opus, son))
	print(row("Other pages", [p for p in son if p[0] not in SONNET], opus, son))
	agree = sum((opus[p] == 2) == (son[p] == 2) for p in son)
	print(f"\nBoth-rater labels agree on {agree} of {len(son)} pages.")
	dis = sorted(p for p in son if p[0] in SONNET and (opus[p] == 2) != (son[p] == 2))
	print("Sonnet pages where Opus and Sonnet both-rater labels differ:", dis or "none")
	handcheck(son, opus)


def handcheck(son, opus):
	d = NEW / "handcheck"
	if not d.exists():  # build the pack once: every Sonnet page any rater flagged first, then random Sonnet pages
		rng = random.Random(SEED)
		sp = sorted(p for p in son if p[0] in SONNET)
		hot = [p for p in sp if opus[p] or son[p]]
		pick = rng.sample(hot, min(HAND, len(hot)))
		pick += rng.sample([p for p in sp if p not in pick], HAND - len(pick))
		rng.shuffle(pick)
		new_n = {tuple(v): n for n, v in json.load(open(NEW / "key.json")).items()}
		(d / "pages").mkdir(parents=True)
		for n, p in enumerate(pick, 1):
			shutil.copy(NEW / "pages" / f"{int(new_n[p]):03d}.png", d / "pages" / f"{n:02d}.png")
		(d / "key.json").write_text(json.dumps({n: list(p) for n, p in enumerate(pick, 1)}, indent=1))
		with open(d / "sheet.csv", "w", newline="") as f:
			csv.writer(f).writerows([["n", "broken", "criteria", "note"]] + [[n, "", "", ""] for n in range(1, HAND + 1)])
		(d / "README.md").write_text(f"# Hand check\n\nOpen each `pages/NN.png` and judge it by `../RUBRIC.md`. Fill `broken` (y or n) in "
			"`sheet.csv`, and `criteria` and `note` for y. Do not open `key.json` or any rater file first.\n")
		print(f"\nwrote the hand-check pack: {d} ({len(hot)} Sonnet pages flagged by some rater, {HAND} pages)")
		return
	key = {int(n): tuple(v) for n, v in json.load(open(d / "key.json")).items()}
	hand = {key[int(r["n"])]: r["broken"].strip().lower() for r in csv.DictReader(open(d / "sheet.csv")) if r["broken"].strip()}
	if len(hand) < len(key):
		print(f"\nhand check: {len(hand)} of {len(key)} filled")
		return
	print(f"\nHand check, {len(hand)} Sonnet pages, hand-broken {sum(v == 'y' for v in hand.values())}:")
	for name, lab in (("Opus", opus), ("Sonnet", son)):
		print(f"- {name} both-rater label matches the hand label on {sum((lab[p] == 2) == (v == 'y') for p, v in hand.items())} of {len(hand)}; "
			f"hand-broken pages {name} missed: {sorted(p for p, v in hand.items() if v == 'y' and lab[p] < 2) or 'none'}")


if __name__ == "__main__":
	{"build": build, "compare": compare}[sys.argv[1]]()
