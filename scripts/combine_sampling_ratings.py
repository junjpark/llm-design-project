"""Build data/renders/study3_sampling_final_broken.json, the sampling ratings file src.score23 --broken reads.

Run from the repo root: .venv/bin/python scripts/combine_sampling_ratings.py [OUT]
(data/ is gitignored, so this script is the record of how the file is made.)

Steps:
1. Merge the b1 and b2345 blind ratings.
2. Add the check stage (first 20 briefs of batch 1). It named its sets qwen_temp07, not
   qwen_inst_v5_temp07_b1, so score23 could not match them. Rename them to the b1 set names.
3. Drop the (set, id) pairs whose page was replaced by a retry: those ratings are of the old page.
4. Add the retry blind set's verdicts. Its tokens are "<set>~<id>" (the rater saw only a number).
"""
import json, pathlib, sys
R = pathlib.Path("data/renders")
OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else R / "study3_sampling_final_broken.json"


def load(name):
	return [tuple(p) for p in json.load(open(R / name / "broken.json"))["broken"]]


b1, b2345 = load("study3_sampling_b1_blind"), load("study3_sampling_b2345_blind")
# family -> set stem, read off the b1 names (qwen_inst_v5_temp07_b1 -> qwen: qwen_inst_v5)
b1_sets = {s for s, _ in b1}
STEM = {s.split("_")[0]: s[:-len("_b1")].rsplit("_", 1)[0] for s in b1_sets if s.endswith("_b1")}
check = load("study3_sampling_check_blind")
renamed = [(f"{STEM[s.split('_')[0]]}_{s.split('_', 1)[1]}_b1", i) for s, i in check]
old = b1 + b2345 + renamed

key = json.load(open(R / "study3_sampling_retry_blind" / "key.json"))
retried = {tuple(tok.split("~")) for _, tok in key.values()}
new = [tuple(tok.split("~")) for _, tok in load("study3_sampling_retry_blind")]
out = sorted(set(p for p in old if p not in retried) | set(new))

assert len(retried) == 20
assert all(s.endswith(("_b1", "_b2", "_b3", "_b4", "_b5")) for s, _ in out), "set without a _bN suffix"
assert {s for s, _ in renamed} <= b1_sets, "check set not mapped to a b1 set"
assert not set(out) & (retried - set(new)), "pre-retry flag survived"

OUT.write_text(json.dumps({"broken": [list(p) for p in out]}, indent=1))
print(f"old {len(old)}, removed {sum(p in retried for p in old)} pre-retry flags, added {len(new)} retry flags -> {len(out)}")
