"""Self-check for the parts of src/generate.py that need no GPU. Run from the repo root: python -m tests.test_generate"""
import pathlib, random
import yaml
from src.generate import brief_text, extract_html, load_briefs, seed_for

for name in ("qwen_inst", "gemma_it"):
	cfg = yaml.safe_load(open(f"configs/{name}.yaml"))
	briefs = load_briefs(cfg)
	assert len(briefs) == 453, len(briefs)
	assert all(b["page_type"] != "error or status notice" or b["id"] == "74" for b in briefs)  # page 11 (id 74) stays in
	assert "{brief}" in pathlib.Path(cfg["prompt_template"]).read_text()

pilot = random.Random(0).sample(briefs, 20)
assert pilot == random.Random(0).sample(briefs, 20)  # the same pilot pages for every model
assert seed_for(1, "74") != seed_for(2, "74") and seed_for(1, "74") == seed_for(1, "74")

b = {"brief": "A page.", "content": ["a"], "links": ["Home"]}
assert brief_text(b) == "A page.\n\nContent on the page:\n- a\n\nLinks on the page:\n- Home"
assert brief_text({"brief": "A page.", "content": [], "links": []}) == "A page."

page = "<!DOCTYPE html>\n<html><body>hi</body></html>"
assert extract_html(page) == page
assert extract_html(f"Here you go:\n```html\n{page}\n```\nEnjoy!") == page
assert extract_html(f"```\n{page}\n```") == page
assert extract_html("```html\n<!DOCTYPE html>\n<html><body>cut off") == "<!DOCTYPE html>\n<html><body>cut off"  # a page cut at max_tokens is kept as is
print("all checks passed")
