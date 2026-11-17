"""Merge both raters and my verdicts into the audit CSV (see common.py).
A flag both raters raised is kept (spot-checked). A one-rater flag is kept only if the verdicts file says keep."""
import csv, re, sys
sys.path.insert(0, "handcheck/audit")
from common import rows, raters, VERDICTS, CSV, K
r = raters()

verdict = {}
for line in open(VERDICTS):
	n, k, v, why = line.rstrip("\n").split(" ", 3)
	verdict[int(n), k] = (v, why)

NOTICE = re.compile(r"not.found|error|notice|denied|not authorized|closed|shut|no longer|off limits|no text in this page|410|placeholder|parked|successfully installed|missing-or", re.I)
out, todo = [], []
for n, b in enumerate(rows, 1):
	rec = {"n": n, "id": b["id"]}
	evidence = []
	for k in K:
		ys = [i for i in (0, 1) if r[i][n][k] == "y"]
		rec[f"{k}_raters"] = "+".join(f"R{i+1}" for i in ys)
		if len(ys) == 2: keep, why = True, "both raters"
		elif len(ys) == 1:
			if (n, k) not in verdict: todo.append((n, k)); keep, why = False, ""
			else: v, why = verdict[n, k]; keep = v == "keep"
		else: keep, why = False, ""
		rec[k] = "y" if keep else "n"
		if keep:
			o = r[ys[0]][n]
			evidence.append(f"{k}: «{o.get(k + '_quote', '')}» {o['note']}" + (f" [check: {why}]" if len(ys) == 1 else ""))
	kind = ""
	if rec["missing"] == "y":
		notes = " ".join(r[i][n]["note"] + " " + r[i][n].get("missing_quote", "") for i in (0, 1) if r[i][n]["missing"] == "y")
		kind = "status notice dropped" if NOTICE.search(notes) else "main item or section not identified"
	rec["missing_kind"] = kind
	rec["fails"] = "y" if "y" in (rec["made_up"], rec["missing"]) or b.get("status") == "no_reply" else "n"  # no brief at all fails too
	# A kept page-type flag flips the writer's call: a mislabelled status page is left out, a normal page wrongly labelled status is kept.
	status = b.get("page_type") == "error or status notice"
	if rec["wrong_purpose"] == "y" and any(r[i][n]["wrong_purpose"] == "y" and r[i][n]["note"].lower().startswith("page type") for i in (0, 1)):
		status = not status
	if "page_type" in b:  # v1 briefs have no page type
		rec["status_page"] = "y" if status else "n"
		rec["in_part0"] = "n" if rec["fails"] == "y" or status else "y"
	rec["evidence"] = " || ".join(evidence)
	out.append(rec)
assert not todo, f"one-rater flags with no verdict: {todo}"
with open(CSV, "w", newline="") as f:
	w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
c = lambda k: sum(x[k] == "y" for x in out)
print({k: c(k) for k in K}, "fails:", c("fails"), "any flag:", sum(any(x[k] == "y" for k in K) for x in out))
if "in_part0" in out[0]: print("status pages:", c("status_page"), "in Part 0:", c("in_part0"))
print("missing kinds:", {v: sum(x["missing_kind"] == v for x in out) for v in ("status notice dropped", "main item or section not identified")})
