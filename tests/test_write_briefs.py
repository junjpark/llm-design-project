"""Self-check for the brief fix rules. Run: python -m tests.test_write_briefs (no Ollama needed)."""
import yaml

import src.write_briefs as wb

cfg = yaml.safe_load(open("configs/briefs_llama.yaml"))
rx = wb.layout_regex(cfg["layout_words"])

# The filter catches layout and style words and phrases but not look-alike content words.
assert wb.leaks(rx, "A Hero section on the left") == ["hero", "on the left"]
assert wb.leaks(rx, "Navigation Bar with a dreamy, minimalist look") == ["dreamy", "minimalist", "navigation bar"]
assert wb.leaks(rx, "Gift cards, dark chocolate, top 10 picks, cleaning services") == []
# Words that are already in the page text are allowed.
assert wb.leaks(rx, "Cozy Corner Café, clean homes", frozenset({"cozy", "clean"})) == []


def fake(replies):
	calls = iter(replies)
	wb.ask = lambda cfg, prompt, temperature, seed: dict(next(calls))


def r(brief, content):
	return {"purpose": "p", "content": content, "brief": brief}


T = "{source}"

fake([r("A yoga studio.", ["Classes"])])
assert wb.write_brief(cfg, rx, T, "x", "idea")[2] == "clean"

fake([r("A yoga studio.", ["Hero image"]), r("A yoga studio.", ["Studio photo"])])
out, seed, status = wb.write_brief(cfg, rx, T, "x", "idea")
assert (status, seed, out["content"]) == ("retried", 1, ["Studio photo"])

fake([r("A yoga studio.", ["Hero image", "Map"])] * 4)
out, seed, status = wb.write_brief(cfg, rx, T, "x", "idea")
assert (status, seed, out["content"]) == ("items_dropped", 0, ["Map"])

fake([r("A page with a sidebar.", ["Map"])] * 4)
assert wb.write_brief(cfg, rx, T, "x", "idea")[2] == "failed"

# Page mode: a style word from the page's own name is content, not a leak.
fake([r("Cozy Corner Café sells coffee.", ["Menu"])])
assert wb.write_brief(cfg, rx, T, "Cozy Corner Café menu", "page")[2] == "clean"
# Idea mode: the same word is a leak.
fake([r("Cozy Corner Café sells coffee.", ["Menu"])] * 4)
assert wb.write_brief(cfg, rx, T, "Cozy Corner Café menu", "idea")[2] == "failed"
# Page mode still flags style words the page does not use.
fake([r("An elegant café.", ["Menu"])] * 4)
assert wb.write_brief(cfg, rx, T, "Cozy Corner Café menu", "page")[2] == "failed"

print("all checks passed")
