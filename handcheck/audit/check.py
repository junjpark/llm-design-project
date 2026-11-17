"""Check a rater's output file. Usage: python handcheck/audit/check.py OUT.jsonl
Each line: {"n", "id", "made_up", "made_up_quote", "missing", "missing_quote", "leak", "leak_quote", "wrong_purpose", "note"}.
Flags are "y" or "n". Every "y" for made_up or leak needs a quote copied exactly from the brief writer's output
(page type, purpose, main item, content, links, or brief). Every "y" for missing needs a quote copied exactly from the page text."""
import json, sys
sys.path.insert(0, "handcheck/audit")
from common import rows, norm, described, K
seen, errors = {}, []
for i, line in enumerate(open(sys.argv[1]), 1):
	o = json.loads(line)
	n = o["n"]
	if n in seen: errors.append(f"line {i}: n={n} appears twice"); continue
	seen[n] = o
	r = rows[n - 1]
	if o["id"] != r["id"]: errors.append(f"n={n}: id {o['id']} should be {r['id']}")
	brief = norm(described(r))
	for k in K:
		if o.get(k) not in ("y", "n"): errors.append(f"n={n}: {k} must be y or n")
		elif o[k] == "y" and not o.get("note"): errors.append(f"n={n}: {k}=y needs a note")
	for k, where, name in (("made_up", brief, "brief"), ("leak", brief, "brief"), ("missing", norm(r["source"]), "page text")):
		if o.get(k) == "y":
			q = norm(o.get(k + "_quote", ""))
			if not q: errors.append(f"n={n}: {k}=y needs {k}_quote")
			elif any(norm(p) not in where for p in q.split(" ... ")): errors.append(f"n={n}: {k}_quote is not copied exactly from the {name}")
missing = [n for n in range(1, len(rows) + 1) if n not in seen]
print(f"{len(seen)} of {len(rows)} rated; not yet rated: {missing[:10]}{'...' if len(missing) > 10 else ''}")
print("\n".join(errors) if errors else "no format errors")
for k in K:
	print(k, sum(o.get(k) == "y" for o in seen.values()))
