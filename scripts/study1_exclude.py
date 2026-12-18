"""Write the Study 1 broken-free exclude files OUT_DIR/study1_exclude_b1.json and _b2.json for src.score --exclude.

Run from the repo root: .venv/bin/python scripts/study1_exclude.py OUT_DIR

A brief is dropped from every set when any of its pages is broken. Sources: the 56 "human" entries of
data/renders/v4_blind_rest/broken_449_human_qwen.json (its qwen entries rate the old v4 Qwen pages and are left out),
and the v5 entries for that batch (sonnet_bB, qwen_bB, gemma_bB) in data/renders/v5_blind/broken.json.
"""
import json, pathlib, sys
out = pathlib.Path(sys.argv[1])
human = [p for p in json.load(open("data/renders/v4_blind_rest/broken_449_human_qwen.json"))["broken"] if p[0] == "human"]
v5 = json.load(open("data/renders/v5_blind/broken.json"))["broken"]
assert len(human) == 56, len(human)
for b in (1, 2):
	mine = [p for p in v5 if p[0] in {f"{m}_b{b}" for m in ("sonnet", "qwen", "gemma")}]
	(out / f"study1_exclude_b{b}.json").write_text(json.dumps({"broken": human + mine}, indent=1))
	print(f"batch {b}: {len(human)} human + {len(mine)} model entries, {len({i for _, i in human + mine})} briefs dropped")
