"""Self-check for the parts of src/generate.py that need no GPU. Run from the repo root: python -m tests.test_generate"""
import pathlib, random
import yaml
from src.generate import brief_text, extract_html, load_briefs, page_of, seed_for, trial_order

for name in ("qwen_inst", "gemma_it", "qwen_base", "gemma_pt", "qwen_inst_baseprompt", "gemma_it_baseprompt"):
	cfg = yaml.safe_load(open(f"configs/{name}.yaml"))
	briefs = load_briefs(cfg)
	assert len(briefs) == 449, len(briefs)
	assert all(b["page_type"] != "error or status notice" or b["id"] == "74" for b in briefs)  # page 11 (id 74) stays in
	assert not {"9656", "9948"} & {b["id"] for b in briefs}  # the 2 failed v4 briefs (pages 259 and 268) are left out
	assert "{brief}" in pathlib.Path(cfg["prompt_template"]).read_text()

order = trial_order(briefs)
assert [b["id"] for b in order] == [b["id"] for b in trial_order(load_briefs(cfg))]  # one fixed order, every run
assert sorted(b["id"] for b in order) == sorted(b["id"] for b in briefs)  # every brief exactly once
pilot = {b["id"] for b in random.Random(0).sample(briefs, 20)}  # the sample the 20-brief pilot used
assert {b["id"] for b in order[:20]} == pilot  # the pilot pages count toward every later stage
assert {b["id"] for b in order[:50]} < {b["id"] for b in order[:150]}  # stages nest
assert seed_for(1, "74") != seed_for(2, "74") and seed_for(1, "74") == seed_for(1, "74")

b = {"brief": "A page.", "content": ["a"], "links": ["Home"]}
assert brief_text(b) == "A page.\n\nContent on the page:\n- a\n\nLinks on the page:\n- Home"
assert brief_text({"brief": "A page.", "content": [], "links": []}) == "A page."

page = "<!DOCTYPE html>\n<html><body>hi</body></html>"
assert extract_html(page) == page
assert extract_html(f"Here you go:\n```html\n{page}\n```\nEnjoy!") == page
assert extract_html(f"```\n{page}\n```") == page
assert extract_html("```html\n<!DOCTYPE html>\n<html><body>cut off") == "<!DOCTYPE html>\n<html><body>cut off"  # a page cut at max_tokens is kept as is
base = yaml.safe_load(open("configs/qwen_base.yaml"))
prompt = pathlib.Path(base["prompt_template"]).read_text().replace("{brief}", "A page.")
assert prompt.startswith("<!DOCTYPE html>\n<!--") and prompt.endswith("-->\n<html>\n")
assert page_of(base, prompt, "<body>hi</body></html>") == prompt + "<body>hi</body></html>"  # a base page keeps its prompt as its start
assert page_of({"chat": True}, prompt, f"Sure:\n```html\n{page}\n```") == page  # instruct pages are still extracted from the reply
print("all checks passed")
