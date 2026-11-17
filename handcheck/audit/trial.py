"""Run one candidate brief writer on the trial set (trial_set.json), with the same prompt and settings as the v2 run.
Usage, from the repo root: PYTHONPATH=. python handcheck/audit/trial.py MODEL   (an Ollama model name, e.g. qwen2.5:14b)
Writes handcheck/audit/trial_<MODEL>.jsonl and skips briefs already in it."""
import json, pathlib, sys, time
import yaml
import src.write_briefs as wb
cfg = yaml.safe_load(open("configs/briefs_llama.yaml")) | {"model": sys.argv[1]}
rx = wb.layout_regex(cfg["layout_words"])
template = pathlib.Path(cfg["prompts"]["page"]).read_text()
rows = [json.loads(l) for l in open("briefs/design2code_v2.jsonl")]
ns = sorted(n for g in json.load(open("handcheck/audit/trial_set.json")).values() for n in g)
out = pathlib.Path(f"handcheck/audit/trial_{sys.argv[1].replace(':', '_')}.jsonl")
done = {json.loads(l)["n"] for l in out.open()} if out.exists() else set()
with out.open("a") as f:
	for n in ns:
		if n in done: continue
		t = time.time()
		new, seed, status = wb.write_brief(cfg, rx, template, rows[n - 1]["source"], "page")
		f.write(json.dumps({"n": n, "id": rows[n - 1]["id"], "source": rows[n - 1]["source"], **new, "model": cfg["model"], "seed": seed, "status": status}) + "\n")
		f.flush()
		print(n, status, f"{time.time() - t:.0f}s", flush=True)
