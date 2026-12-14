"""Self-check for the parts of src/generate.py that need no GPU. Run from the repo root: python -m tests.test_generate"""
import pathlib, random
import yaml
from src.generate import DIRECTIONS, brief_text, direction_for, extract_html, fill_prompt, load_briefs, page_of, sampling, seed_for, trial_order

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

# Study 3 design instruction: a brief's 5 batches build each listed direction once; batch 6 repeats batch 1
for pid in ("74", "341", "12024"):
	assert sorted(direction_for(n, pid) for n in range(1, DIRECTIONS + 1)) == list(range(1, DIRECTIONS + 1))
	assert direction_for(6, pid) == direction_for(1, pid)
assert len({tuple(direction_for(n, b["id"]) for n in range(1, 6)) for b in briefs[:50]}) > 10  # orders differ by brief
for level in ("nudge", "brainstorm"):
	for m in ("sonnet", "qwen_inst", "gemma_it"):
		new, old = (yaml.safe_load(open(f"configs/{m}_v5{s}.yaml")) for s in (f"_{level}", ""))
		assert {k: v for k, v in new.items() if k not in ("name", "prompt_template")} == {k: v for k, v in old.items() if k not in ("name", "prompt_template")}
	t5 = pathlib.Path("prompts/instruct_v5.txt").read_text()
	tl = pathlib.Path(f"prompts/instruct_v5_{level}.txt").read_text()
	assert t5.split("</brief>")[1].split("Write the whole page")[1].split("Reply")[0] == tl.split("Write the whole page")[1].split("Reply")[0]  # same page rules
LEVERS = {"temp07": ("temperature", 0.7), "temp13": ("temperature", 1.3), "topp080": ("top_p", 0.8), "topp095": ("top_p", 0.95)}
for m in ("qwen_inst", "gemma_it"):
	old = yaml.safe_load(open(f"configs/{m}_v5.yaml"))
	assert sampling(old) == {"temperature": 1.0, "top_p": 1.0, "min_p": 0.0, "max_tokens": 6000}  # the Study 2 level of both levers
	for s, (k, v) in LEVERS.items():
		new = yaml.safe_load(open(f"configs/{m}_v5_{s}.yaml"))
		assert new["name"] == f"{m}_v5_{s}"
		assert {x: y for x, y in new.items() if x not in ("name", k)} == {x: y for x, y in old.items() if x not in ("name", k)}
		assert sampling(new) == {**sampling(old), k: v}  # one setting moves, the other stays at 1.0
b0 = briefs[0]
plain = fill_prompt(pathlib.Path("prompts/instruct_v5.txt").read_text(), b0, 3)
assert brief_text(b0) in plain and "{" not in plain.replace(brief_text(b0), "")
bs = fill_prompt(pathlib.Path("prompts/instruct_v5_brainstorm.txt").read_text(), b0, 3)
assert f"build the page in direction {direction_for(3, b0['id'])}." in bs and "{k}" not in bs
assert extract_html("1. Bold serif editorial\n2. Neon\n3. Pastel\n4. Grid\n5. Mono\n\n" + page) == page  # the directions list is not part of the page

# Studies 2-3 prompt set: the first 100 briefs of the trial order, so --sample 100 runs exactly these
assert open("briefs/study23_ids.txt").read().split() == [b["id"] for b in order[:100]]
