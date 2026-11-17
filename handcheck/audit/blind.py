"""Mix the trial briefs from every writer into one file in random order, with the writer hidden, for blind rating.
Usage, from the repo root: python handcheck/audit/blind.py
Writes trial_blind.jsonl (what raters see, n = 1..90) and trial_key.json (n -> writer and the brief's n in briefs/design2code_v2.jsonl)."""
import json, random
D = "handcheck/audit/"
v2 = [json.loads(l) for l in open("briefs/design2code_v2.jsonl")]
ns = sorted(n for g in json.load(open(D + "trial_set.json")).values() for n in g)
writers = {"llama3.1:8b": {n: v2[n - 1] for n in ns}}
for m, fn in (("qwen2.5:14b", "qwen2.5_14b"), ("gemma3:12b", "gemma3_12b"), ("claude-opus-5-5 (agent)", "opus5.5")):
	writers[m] = {o["n"]: o for o in map(json.loads, open(D + f"trial_{fn}.jsonl"))}
	assert sorted(writers[m]) == ns, f"{m} has not written every trial brief"
items = [(w, n) for w in writers for n in ns]
random.Random(0).shuffle(items)
FIELDS = ("id", "source", "page_type", "purpose", "main_item", "content", "links", "brief")
with open(D + "trial_blind.jsonl", "w") as f:
	for w, n in items:
		f.write(json.dumps({k: writers[w][n][k] for k in FIELDS}) + "\n")
json.dump({i: {"writer": w, "n": n} for i, (w, n) in enumerate(items, 1)}, open(D + "trial_key.json", "w"), indent=1)
print(len(items), "briefs written to", D + "trial_blind.jsonl")
