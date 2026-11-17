"""Self-check for the brief fix rules. Run: python -m tests.test_write_briefs (no Ollama needed)."""
import yaml

import src.write_briefs as wb

cfg = yaml.safe_load(open("configs/briefs_llama.yaml"))
rx = wb.layout_regex(cfg["layout_words"])

# The filter catches layout and style words and phrases but not look-alike content words.
assert wb.leaks(rx, "A Hero section on the left") == ["hero", "on the left"]
assert wb.leaks(rx, "Navigation Bar with a dreamy, minimalist look") == ["dreamy", "minimalist", "navigation bar"]
assert wb.leaks(rx, "Gift cards, dark chocolate, top 10 picks, cleaning services") == []
# Emphasis and usability phrases count too.
assert wb.leaks(rx, "Highlight the menu so it is easy to navigate and clearly visible") == ["clearly visible", "easy to navigate", "highlight"]
# Words that are already in the page text are allowed.
assert wb.leaks(rx, "Cozy Corner Café, clean homes", frozenset({"cozy", "clean"})) == []


def fake(replies):
	calls = iter(replies)
	wb.ask = lambda cfg, prompt, temperature, seed, schema: (lambda x: dict(x) if x else None)(next(calls))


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

# Page mode checks the main item and links too. A leaking link is dropped like a content item.
def page_reply(brief, content, links, main_item=""):
	return {"page_type": "single item", "purpose": "p", "main_item": main_item, "content": content, "links": links, "brief": brief}


fake([page_reply("A post about running.", ["Post"], ["Home", "Sidebar widgets"])] * 4)
out, seed, status = wb.write_brief(cfg, rx, T, "a post about running", "page")
assert (status, out["links"]) == ("items_dropped", ["Home"])
fake([page_reply("A post.", ["Post"], ["Home"], "A highlighted post")] * 4)
assert wb.write_brief(cfg, rx, T, "a post", "page")[2] == "failed"
# The page prompt fences the page text and asks for every page field.
page_prompt = open(cfg["prompts"]["page"]).read()
assert "<page_text>\n{source}\n</page_text>" in page_prompt and "{layout_words}" in page_prompt
assert all(f'"{k}"' in page_prompt for k in wb.PAGE_SCHEMA["properties"])

# A reply cut off at max_tokens (ask returns None) counts as a failed attempt and moves on to the next seed.
fake([None, r("A yoga studio.", ["Classes"])])
out, seed, status = wb.write_brief(cfg, rx, T, "x", "idea")
assert (status, seed) == ("retried", 1)
fake([None] * 4)
assert wb.write_brief(cfg, rx, T, "x", "idea")[1:] == (None, "failed")

print("all checks passed")
