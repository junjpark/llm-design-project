"""Unblind the trial ratings and score each writer. Usage, from the repo root: python handcheck/audit/score_trial.py   (AUDIT=trial3 scores the first, three-writer round)
A brief fails when both raters flag made_up or missing (the "either" column counts a flag from one rater as well)."""
import json, os
os.environ.setdefault("AUDIT", "trial")
import sys
sys.path.insert(0, "handcheck/audit")
from common import raters, DIR, KEY
r = raters()
key = {int(k): v for k, v in json.load(open(KEY)).items()}
groups = {n: g for g, ns in json.load(open(DIR + "trial_set.json")).items() for n in ns}
both = lambda i, k: r[0][i][k] == r[1][i][k] == "y"
either = lambda i, k: "y" in (r[0][i][k], r[1][i][k])
ptype = lambda i, j: r[j][i]["wrong_purpose"] == "y" and r[j][i]["note"].lower().startswith("page type")
cols = ("fail both", "fail either", "made_up", "missing", "leak", "type wrong", "purpose wrong")
print(f"{'writer':14}" + "".join(f"{c:>15}" for c in cols))
for w in dict.fromkeys(v["writer"] for v in key.values()):
	ids = [i for i in key if key[i]["writer"] == w]
	row = [sum(both(i, "made_up") or both(i, "missing") for i in ids), sum(either(i, "made_up") or either(i, "missing") for i in ids),
		sum(both(i, "made_up") for i in ids), sum(both(i, "missing") for i in ids), sum(both(i, "leak") for i in ids),
		sum(ptype(i, 0) and ptype(i, 1) for i in ids), sum(both(i, "wrong_purpose") for i in ids)]
	print(f"{w:14}" + "".join(f"{x:>12}/{len(ids)}" for x in row))
	fails = {}
	for i in ids:
		if both(i, "made_up") or both(i, "missing") or (ptype(i, 0) and ptype(i, 1)):
			fails.setdefault(groups[key[i]["n"]], []).append(key[i]["n"])
	print("   problems by trial group:", {g: sorted(v) for g, v in fails.items()})
