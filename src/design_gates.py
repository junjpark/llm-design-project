"""Check-stage gates for the Study 3 design instruction lever (quality/study3_design_instruction.md), per batch folder:
	python -m src.design_gates data/outputs/qwen_inst_v5_nudge/batch1 data/outputs/qwen_inst_v5_brainstorm/batch1
Gate 3 (5 numbered directions before the HTML) applies only to folders of a brainstorm config."""
import json, pathlib, re, sys
from src.generate import DIRECTIONS


def has_html(reply):
	return re.search(r"<!doctype html|<html", reply, re.I) is not None


def lists_directions(reply):
	"""True if every number 1..DIRECTIONS starts a line before the HTML (or its code fence) begins."""
	head = re.split(r"```|<!doctype html|<html", reply, maxsplit=1, flags=re.I)[0]
	return all(re.search(rf"^\W*{k}[.):]", head, re.M) for k in range(1, DIRECTIONS + 1))  # \W* allows "**1." and "### 1."


def gates(folder):
	"""(lines to print, passed) for one batch folder. Limits are the doc's 2, 1 and 18 of 20, scaled to the page count."""
	rows = [json.loads(l) for l in open(pathlib.Path(folder) / "pages.jsonl") if l.strip()]
	n = len(rows)
	checks = [("cut off at max_tokens", sum(r["finish_reason"] == "length" for r in rows), "<=", n // 10),
		("no HTML document", sum(not has_html(r["reply"]) for r in rows), "<=", n // 20)]
	if "brainstorm" in pathlib.Path(folder).parent.name:
		checks.append(("list 5 directions", sum(lists_directions(r["reply"]) for r in rows), ">=", n - n // 10))
	ok = [v <= lim if op == "<=" else v >= lim for _, v, op, lim in checks]
	lines = [f"{folder}: {n} pages"] + [f"  {'pass' if g else 'FAIL'}  {name}: {v} (gate {op} {lim})" for (name, v, op, lim), g in zip(checks, ok)]
	return lines, all(ok)


if __name__ == "__main__":
	results = [gates(f) for f in sys.argv[1:]]
	for lines, _ in results:
		print("\n".join(lines))
	print("all gates pass" if all(ok for _, ok in results) else "a gate failed: stop for a decision (see the doc)")
