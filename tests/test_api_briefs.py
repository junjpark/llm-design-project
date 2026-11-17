"""Self-check for src/api_briefs.py without calling the API. Run from the repo root: python -m tests.test_api_briefs"""
import json, pathlib, tempfile
from types import SimpleNamespace as NS
import yaml
from src.api_briefs import reply_of, request, to_send
from src.write_briefs import PAGE_SCHEMA, layout_regex

r = request(7, "prompt text")
assert r["custom_id"] == "7" and r["params"]["messages"][0]["content"] == "prompt text"
assert set(r["params"]) == {"model", "max_tokens", "messages", "output_config"}  # API defaults otherwise
assert r["params"]["output_config"]["format"]["schema"]["additionalProperties"] is False and "additionalProperties" not in PAGE_SCHEMA

good = {"page_type": "single item", "purpose": "p", "main_item": "m", "content": ["a"], "links": [], "brief": "A page."}
msg = lambda stop, text: NS(type="succeeded", message=NS(stop_reason=stop, content=[NS(type="thinking"), NS(type="text", text=text)]))
assert reply_of(NS(custom_id="7", result=msg("end_turn", json.dumps(good)))) == good
assert reply_of(NS(custom_id="7", result=msg("max_tokens", "{"))) is None
assert reply_of(NS(custom_id="7", result=NS(type="errored"))) is None

rx = layout_regex(yaml.safe_load(open("configs/briefs_llama.yaml"))["layout_words"])
rows = [{"source": "x"}] * 3
with tempfile.TemporaryDirectory() as t:
	d = pathlib.Path(t); (d / "raw").mkdir()
	assert to_send(d, rows, rx, None) == [1, 2, 3]
	(d / "raw" / "round01.jsonl").write_text(json.dumps({"n": 1, "reply": good}) + "\n" + json.dumps({"n": 2, "reply": dict(good, brief="A modern page.")}) + "\n")
	(d / "api_batches.jsonl").write_text(json.dumps({"api_batch": "b", "round": 1, "ns": [1, 2, 3], "collected": True}) + "\n")
	assert to_send(d, rows, rx, None) == [2, 3]  # page 1 is clean; page 2 leaks; page 3 failed
	(d / "api_batches.jsonl").write_text("".join(json.dumps({"api_batch": f"b{i}", "round": i, "ns": [2], "collected": True}) + "\n" for i in range(1, 5)))
	assert to_send(d, rows, rx, None) == [3]  # page 2 has used its 4 tries
print("all checks passed")
