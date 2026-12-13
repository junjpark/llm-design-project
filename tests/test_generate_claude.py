"""Self-check for src/generate_claude.py without calling the API. Run from the repo root: python -m tests.test_generate_claude"""
from types import SimpleNamespace as NS
import yaml
from src.generate import brief_text, load_briefs, trial_order
from src.generate_claude import estimate, record, requests_for

cfg = yaml.safe_load(open("configs/sonnet.yaml"))
briefs = trial_order(load_briefs(cfg))[:3]
reqs = requests_for(cfg, briefs, 1)
assert [r["custom_id"] for r in reqs] == [b["id"] for b in briefs]
p = reqs[0]["params"]
assert set(p) == {"model", "max_tokens", "messages"}  # API defaults: no temperature, thinking, or effort set
assert p["model"] == "claude-sonnet-5-5" and brief_text(briefs[0]) in p["messages"][0]["content"]

usage = NS(output_tokens=900, input_tokens=700)
msg = lambda stop: NS(content=[NS(type="thinking", thinking="plan"), NS(type="text", text="<!DOCTYPE html><html></html>")], stop_reason=stop, usage=usage)
ok = record(NS(custom_id="341", result=NS(type="succeeded", message=msg("end_turn"))), "b1")
assert ok["reply"] == "<!DOCTYPE html><html></html>" and ok["finish_reason"] == "end_turn" and ok["tokens"] == 900  # thinking text is not part of the page
assert record(NS(custom_id="341", result=NS(type="succeeded", message=msg("max_tokens"))), "b1")["finish_reason"] == "length"
assert record(NS(custom_id="341", result=NS(type="errored")), "b1") is None  # retried on the next run
assert abs(estimate([], 100) - 100 * (700 * 1 + 3000 * 5) / 1e6) < 1e-9  # no pages yet: assume 3,000 output tokens
assert abs(estimate([{"input_tokens": 665, "tokens": 2444}], 1) - 0.012885) < 1e-9  # the first live page
print("all checks passed")
