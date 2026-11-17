"""Print briefs where both raters raised the same flag, for a spot check. Usage: python handcheck/audit/agreed.py START END"""
import sys
sys.path.insert(0, "handcheck/audit")
from common import rows, raters, show, K
r = raters()
items = {n: [k for k in K if r[0][n][k] == r[1][n][k] == "y"] for n in range(1, len(rows) + 1)}
ns = [n for n in items if items[n]]
a, b = int(sys.argv[1]), int(sys.argv[2])
print(f"{len(ns)} briefs with a two-rater flag")
for n in ns[a - 1:b]:
	print(show(n, 2500))
	for k in items[n]:
		for i in (0, 1):
			o = r[i][n]
			print(f"  >> R{i+1} {k}: «{o.get(k + '_quote', '')}» {o['note']}")
