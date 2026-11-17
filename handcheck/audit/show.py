"""Print briefs START to END (1-based, inclusive) for rating. Usage: python handcheck/audit/show.py START END"""
import sys
sys.path.insert(0, "handcheck/audit")
from common import rows, show
a, b = int(sys.argv[1]), int(sys.argv[2])
for n in range(a, min(b, len(rows)) + 1):
	print(show(n))
