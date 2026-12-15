"""Blind broken rating: two raters label shuffled screenshots from several render sets, without knowing the set.

Usage, from the repo root:
	python -m src.blind_rating build --out DIR --ids 341,1800,... --set human=data/renders/human --set sonnet_b1=... [--chunk 75]
	python -m src.blind_rating check DIR/rater1.jsonl          format check, and which pages are still unrated
	python -m src.blind_rating merge DIR                       agreed flags, and one-rater flags that need a verdict

build pools every (set, id) pair, shuffles it with a fixed seed, and writes DIR/pages/NNN.png: the same top 1280 x 2048
screenshot the score uses, halved to 640 x 1024. DIR/key.json maps each number to its set and id (raters never open
it), DIR/RUBRIC.md is the broken rule, and DIR/chunks.json splits the numbers into chunks of --chunk for rater agents.

Raters write DIR/rater1.jsonl and DIR/rater2.jsonl, one line per page:
	{"n": 12, "broken": "y"|"n", "criteria": [...], "where": "...", "note": "..."}
merge keeps a page as broken when both raters say so. A page only one rater flags needs a line in DIR/verdicts.txt,
"n keep|drop reason", after someone checks it against the screenshot. A "drop" line for a page both raters flagged
removes it too (for a flag someone reviewed, such as a screenshot artifact). When every flag is settled, merge writes
DIR/broken.json ({"broken": [[set, id], ...]}), which src.score --exclude reads."""
import argparse, collections, json, pathlib, random, sys
from PIL import Image

CRITERIA = {"section_missing_or_collapsed", "empty_area", "overlap_or_cut_off", "styles_missing", "image_blown_past_slot",
	"promises_missing_content"}
SEED = 4903

RUBRIC = """# Broken rating

Each `pages/NNN.png` is the top 1280 x 2048 px of one web page, shown at half size. Pages come from several sources in
random order. Judge each page on its own.

A page is `broken` when the screenshot does not show a deliberate layout. Use one or more of these criteria:

| Criterion | Use it when |
| --- | --- |
| `section_missing_or_collapsed` | A whole section is missing or squashed to nothing, such as a heading with nothing under it where content should follow. |
| `empty_area` | A large empty area sits inside the page where content should be. |
| `overlap_or_cut_off` | Blocks overlap, cover each other, or run off the right edge, or a bar covers content. |
| `styles_missing` | The page shows unstyled HTML: default fonts and spacing with no layout at all. |
| `image_blown_past_slot` | An image is drawn far larger than its place in the layout, such as a logo taller than the screen. |
| `promises_missing_content` | Text promises content that is not there, such as "listings below" with nothing below. |

Not broken:

- A plain, sparse, simple, or old-fashioned page. Judge whether the layout works, not whether it looks good.
- Solid blue rectangles that fit their slot. Every image on these pages is a solid blue placeholder.
- The font. Fonts vary with what each page asks for and what the rendering machine has, so ignore the typeface.
- White below the end of a short page. Screenshots are padded with white to 2048 px.
- The cut at the bottom edge. Screenshots stop at 2048 px, so content running past the bottom is not cut off.
- A clean blank band across the very top, above the title or content. It is usually a banner drawn with a CSS
  background image that could not load. A blank area in the middle of the content still counts as `empty_area`.

Write one JSON line per page: `{"n": 12, "broken": "y" or "n", "criteria": [...], "where": "...", "note": "..."}`.
For `broken` = `y`, `criteria` lists one or more criteria above, `where` says where on the page (for example "top
0-300 px" or "right column"), and `note` says what you see in one sentence. For `n`, leave `criteria` empty; `note`
is optional.
"""


def build(a):
	ids = a.ids.split(",")
	sets = dict(s.split("=", 1) for s in a.set)
	items = [(name, i) for name in sets for i in ids]
	random.Random(SEED).shuffle(items)
	out = pathlib.Path(a.out)
	(out / "pages").mkdir(parents=True, exist_ok=True)
	key = {}
	for n, (name, i) in enumerate(items, 1):
		Image.open(pathlib.Path(sets[name]) / f"{i}.png").convert("RGB").resize((640, 1024), Image.Resampling.LANCZOS).save(out / "pages" / f"{n:03d}.png")
		key[n] = [name, i]
	(out / "key.json").write_text(json.dumps(key, indent=1))
	(out / "RUBRIC.md").write_text(RUBRIC)
	nums = list(key)
	(out / "chunks.json").write_text(json.dumps([[c[0], c[-1]] for c in (nums[k:k + a.chunk] for k in range(0, len(nums), a.chunk))]))
	print(f"{len(items)} pages from {len(sets)} sets -> {out}, {-(-len(items) // a.chunk)} chunks of up to {a.chunk}")


def read(path):
	rows, err = {}, []
	for line_no, line in enumerate(open(path), 1):
		if not line.strip():
			continue
		o = json.loads(line)
		n = o.get("n")
		if n in rows:
			err.append(f"line {line_no}: n={n} twice")
		elif o.get("broken") not in ("y", "n"):
			err.append(f"n={n}: broken must be y or n")
		elif o["broken"] == "y" and (not o.get("criteria") or set(o["criteria"]) - CRITERIA or not o.get("where") or not o.get("note")):
			err.append(f"n={n}: broken=y needs criteria from {sorted(CRITERIA)}, where, and note")
		rows[n] = o
	return rows, err


def check(a):
	rows, err = read(a.file)
	total = len(json.load(open(pathlib.Path(a.file).parent / "key.json")))
	print(f"{len(rows)} of {total} rated; not yet rated: {[n for n in range(1, total + 1) if n not in rows][:40]}")
	print("\n".join(err) or "no format errors")
	print("broken:", sorted(n for n, o in rows.items() if o["broken"] == "y"))


def merge(a):
	d = pathlib.Path(a.dir)
	key = {int(n): v for n, v in json.load(open(d / "key.json")).items()}
	(r1, e1), (r2, e2) = read(d / "rater1.jsonl"), read(d / "rater2.jsonl")
	missing = [n for n in key if n not in r1 or n not in r2]
	if e1 or e2 or missing:
		sys.exit(f"fix first: {len(e1) + len(e2)} format errors, {len(missing)} pages not rated by both")
	verdicts = {}
	if (d / "verdicts.txt").exists():
		for line in open(d / "verdicts.txt"):
			if line.strip():
				n, v = line.split()[:2]
				verdicts[int(n)] = v
	agreed = [n for n in key if r1[n]["broken"] == r2[n]["broken"] == "y"]
	one = [n for n in key if (r1[n]["broken"] == "y") != (r2[n]["broken"] == "y")]
	pending = [n for n in one if verdicts.get(n) not in ("keep", "drop")]
	both_n = sum(r1[n]["broken"] == r2[n]["broken"] for n in key)
	print(f"raters agree on {both_n} of {len(key)} pages; {len(agreed)} broken by both, {len(one)} flagged by one rater")
	overruled = [n for n in agreed if verdicts.get(n) == "drop"]  # a reviewed agreed flag, e.g. a screenshot artifact
	if overruled:
		agreed = [n for n in agreed if n not in overruled]
		print(f"{len(overruled)} pages broken by both are dropped by a verdict line: {overruled}")
	if pending:
		print(f"{len(pending)} one-rater flags need a verdict line in verdicts.txt: {pending}")
		return
	broken = sorted({tuple(key[n]) for n in agreed + [n for n in one if verdicts[n] == "keep"]})
	(d / "broken.json").write_text(json.dumps({"broken": [list(b) for b in broken]}, indent=1))
	count = collections.Counter(s for s, _ in broken)
	per = collections.Counter(s for s, _ in key.values())
	print("broken per set: " + ", ".join(f"{s} {count[s]} of {per[s]}" for s in per))
	print(f"wrote {d / 'broken.json'}")


def main():
	ap = argparse.ArgumentParser()
	sub = ap.add_subparsers(dest="cmd", required=True)
	b = sub.add_parser("build")
	b.add_argument("--out", required=True)
	b.add_argument("--ids", required=True)
	b.add_argument("--set", action="append", required=True, help="name=render folder")
	b.add_argument("--chunk", type=int, default=75)
	sub.add_parser("check").add_argument("file")
	sub.add_parser("merge").add_argument("dir")
	a = ap.parse_args()
	{"build": build, "check": check, "merge": merge}[a.cmd](a)


if __name__ == "__main__":
	main()
