"""Print briefs where exactly one rater flagged a question, for verification. Usage: python handcheck/audit/disagree.py START END"""
import sys
sys.path.insert(0, "handcheck/audit")
from common import rows, raters, show, K
r = raters()
items = {}
for n in range(1, len(rows) + 1):
	for k in K:
		ys = [i for i in (0, 1) if r[i][n][k] == "y"]
		if len(ys) == 1: items.setdefault(n, []).append((k, ys[0]))
ns = sorted(items)
a, b = int(sys.argv[1]), int(sys.argv[2])
print(f"{len(ns)} briefs with a one-rater flag")
for n in ns[a - 1:b]:
	print(show(n, 2500))
	for k, i in items[n]:
		o = r[i][n]
		print(f"  >> R{i+1} only {k}: «{o.get(k + '_quote', '')}» {o['note']}")
