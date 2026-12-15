"""Self-check for the merge rule in src/blind_rating.py. Run from the repo root: python -m tests.test_blind_rating"""
import argparse, json, pathlib, tempfile
from src.blind_rating import merge

d = pathlib.Path(tempfile.mkdtemp())
(d / "key.json").write_text(json.dumps({"1": ["qwen", "341"], "2": ["gemma", "341"], "3": ["human", "7"], "4": ["qwen", "7"]}))
y = lambda n: {"n": n, "broken": "y", "criteria": ["empty_area"], "where": "middle", "note": "a hole"}
no = lambda n: {"n": n, "broken": "n", "criteria": [], "where": "", "note": ""}
(d / "rater1.jsonl").write_text("".join(json.dumps(r) + "\n" for r in [y(1), y(2), no(3), y(4)]))
(d / "rater2.jsonl").write_text("".join(json.dumps(r) + "\n" for r in [y(1), no(2), no(3), no(4)]))

merge(argparse.Namespace(dir=d))
assert not (d / "broken.json").exists()  # one-rater flags 2 and 4 still need verdicts
(d / "verdicts.txt").write_text("2 keep the hole is real\n4 drop a deliberate gap\n")
merge(argparse.Namespace(dir=d))
assert json.load(open(d / "broken.json"))["broken"] == [["gemma", "341"], ["qwen", "341"]]  # agreed 1 plus kept 2
(d / "verdicts.txt").write_text("1 drop screenshot artifact\n2 keep the hole is real\n4 drop a deliberate gap\n")
merge(argparse.Namespace(dir=d))
assert json.load(open(d / "broken.json"))["broken"] == [["gemma", "341"]]  # a drop verdict overrules an agreed flag
(d / "verdicts.txt").write_text("1 keep reviewed\n2 keep the hole is real\n4 drop a deliberate gap\n")
merge(argparse.Namespace(dir=d))
assert json.load(open(d / "broken.json"))["broken"] == [["gemma", "341"], ["qwen", "341"]]  # keep on an agreed flag changes nothing
print("all checks passed")
