"""Self-check for src/design_gates.py. Run from the repo root: python -m tests.test_design_gates"""
import json, pathlib, tempfile
from src.design_gates import gates, has_html, lists_directions

page = "<!DOCTYPE html>\n<html><body>hi</body></html>"
listed = "1. Brutalist mono\n2. Soft pastel\n3. Editorial serif\n4. Dark neon\n5. Paper collage\n\n"
assert lists_directions(listed + page)
assert lists_directions("**1.** a\n**2.** b\n### 3) c\n4: d\n- 5. e\n```html\n" + page + "\n```")
assert not lists_directions("1. a\n2. b\n3. c\n4. d\n" + page)  # only 4
assert not lists_directions(page + "\n1. a\n2. b\n3. c\n4. d\n5. e")  # after the HTML does not count
assert not lists_directions("10. a\n2. b\n3. c\n4. d\n5. e\n" + page)  # "10." is not "1."
assert has_html(listed + page) and has_html("```html\n<html><body>cut") and not has_html("Sorry, I can't.")

with tempfile.TemporaryDirectory() as d:
	def run(name, replies, finish="stop"):
		f = pathlib.Path(d) / name / "batch1"
		f.mkdir(parents=True)
		(f / "pages.jsonl").write_text("".join(json.dumps({"id": str(i), "finish_reason": finish, "reply": r}) + "\n" for i, r in enumerate(replies)))
		return gates(f)
	lines, ok = run("x_brainstorm", [listed + page] * 18 + [page] * 2)
	assert ok and len(lines) == 4, lines  # 18 of 20 listed is enough
	lines, ok = run("y_brainstorm", [listed + page] * 17 + [page] * 3)
	assert not ok and "FAIL  list 5 directions: 17" in lines[3], lines
	lines, ok = run("x_nudge", [page] * 19 + ["no page"])
	assert ok and len(lines) == 3, lines  # nudge has no gate 3; 1 page with no HTML is allowed
	_, ok = run("y_nudge", [page] * 20, finish="length")
	assert not ok
print("all checks passed")
