"""After the raters and verdicts on data/renders/study2_retry_blind (blind_rating merge -> broken.json), write
data/renders/study2_retry_broken_fix.json and data/renders/study2_default_broken.json.

Run from the repo root: .venv/bin/python scripts/combine_default_ratings.py [BLIND_DIR] [OUT_DIR]

Why: the 10 retry pages of the default level (qwen_inst_v5, gemma_it_v5) in the 100 briefs were rated as their
pre-retry page in v5_blind (batches 1-2) and study2_b345_blind (3-5). Those ratings are of the old page.
The fix file lists "drop" (all 10 old ratings, broken or not) and "broken" (the retry pages the raters kept as broken).
score23 only unions --broken files, so it cannot drop: study2_default_broken.json is the union of the two old files
minus "drop" plus the new entries. Pass it in place of v5_blind/broken.json and study2_b345_blind/broken.json.
"""
import json, pathlib, sys
BLIND = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "data/renders/study2_retry_blind")
OUT = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else "data/renders")
R = pathlib.Path("data/renders")

key = json.load(open(BLIND / "key.json"))
drop = sorted({tuple(tok.split("~")) for _, tok in key.values()})  # (rating set, id): the page the old rating saw
new = sorted({tuple(tok.split("~")) for s, tok in json.load(open(BLIND / "broken.json"))["broken"]})
assert len(drop) == 10 and set(new) <= set(drop), "unexpected retry set"

old = {tuple(p) for f in ("v5_blind", "study2_b345_blind") for p in json.load(open(R / f / "broken.json"))["broken"]}
(OUT / "study2_retry_broken_fix.json").write_text(json.dumps({"drop": [list(p) for p in drop], "broken": [list(p) for p in new]}, indent=1))
final = sorted((old - set(drop)) | set(new))
(OUT / "study2_default_broken.json").write_text(json.dumps({"broken": [list(p) for p in final]}, indent=1))
print(f"old {len(old)}, dropped {len(old & set(drop))} pre-retry flags, added {len(new)} retry flags -> {len(final)}")
