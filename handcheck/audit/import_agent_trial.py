"""Turn an agent writer's raw replies (trial_<name>_raw.jsonl: {"n", "reply"}) into a trial file like trial.py writes.
Usage, from the repo root: PYTHONPATH=. python handcheck/audit/import_agent_trial.py NAME MODEL_LABEL
Checks each reply against the page schema and applies the same word filter as src/write_briefs.py.
An agent cannot be retried at another seed, so a leaking reply goes straight to item dropping and "failed"."""
import json, sys
import yaml
import src.write_briefs as wb
name, label = sys.argv[1], sys.argv[2]
D = "handcheck/audit/"
cfg = yaml.safe_load(open("configs/briefs_llama.yaml"))
rx = wb.layout_regex(cfg["layout_words"])
rows = [json.loads(l) for l in open("briefs/design2code_v2.jsonl")]
ns = sorted(n for g in json.load(open(D + "trial_set.json")).values() for n in g)
raw = {o["n"]: o["reply"] for o in map(json.loads, open(D + f"trial_{name}_raw.jsonl"))}
assert sorted(raw) == ns, f"replies for {sorted(set(ns) - set(raw))} missing, extra {sorted(set(raw) - set(ns))}"
props = wb.PAGE_SCHEMA["properties"]
with open(D + f"trial_{name}.jsonl", "w") as f:
	for n in ns:
		out, source = raw[n], rows[n - 1]["source"]
		assert set(out) == set(props), f"n={n}: fields {sorted(out)}"
		assert out["page_type"] in props["page_type"]["enum"], f"n={n}: page_type {out['page_type']!r}"
		assert all(isinstance(out[k], list) and all(isinstance(c, str) for c in out[k]) for k in ("content", "links")), f"n={n}: lists"
		allowed = frozenset(wb.leaks(rx, source))
		if not wb.leaks(rx, wb.described(out), allowed):
			status = "clean"
		else:
			for k in ("content", "links"):
				out[k] = [c for c in out[k] if not wb.leaks(rx, c, allowed)]
			status = "failed" if wb.leaks(rx, out["brief"] + " " + out["main_item"], allowed) else "items_dropped"
		f.write(json.dumps({"n": n, "id": rows[n - 1]["id"], "source": source, **out, "model": label, "seed": None, "status": status}) + "\n")
		print(n, status, out["page_type"])
