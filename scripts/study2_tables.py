"""Study 2 tables from the src.score23 outputs in DIR (scripts/score_study2.sh writes them): W, A, content sensitivity
and Vendi as % of human per track and model, plus the model-to-model differences, for all pages and broken-free.
Usage: .venv/bin/python scripts/study2_tables.py DIR md|tex
md prints every table as Markdown. tex prints the paper's main table (broken-free) as a LaTeX table* (needs booktabs)."""
import re, sys, pathlib
D, fmt = pathlib.Path(sys.argv[1]), sys.argv[2]
tracks = ["embeddings", "color", "color_roles", "typography", "interaction", "decoration"]
label = {"embeddings": "Layout", "color": "Color", "color_roles": "Color roles", "typography": "Typography",
	"interaction": "Interaction", "decoration": "Decoration"}
models = ["sonnet", "gemma", "qwen"]
name = {"sonnet": "Sonnet 5.5", "gemma": "Gemma 3 4B", "qwen": "Qwen2.5-Coder-3B"}
num = r"([+-]?[\d.]+)"
row_re = re.compile(rf"(\w+)\s+{num}\s+{num}\s+{num} \[{num}, {num}\]\s+{num} \[{num}, {num}\]")
diff_re = re.compile(rf"(\w+) - (\w+): content sensitivity {num} \[{num}, {num}\], Vendi % of human {num} \[{num}, {num}\]")


def parse(path):
	"""{mode: {"wa": n, "vendi": n, "human": x, "rows": {set: (W, A, cs, lo, hi, v, vlo, vhi)}, "diffs": {(b, a): (...)}}}"""
	out = {}
	for mode, block in zip(("all", "brokenfree"), path.read_text().split("\n## ")[1:]):
		m = re.search(r"W, A on (\d+) briefs; Vendi on (\d+) briefs", block)
		h = re.search(r"human Vendi ([\d.]+)", block)
		rows = {r[0]: tuple(map(float, r[1:])) for r in row_re.findall(block)}
		diffs = {(r[0], r[1]): tuple(map(float, r[2:])) for r in diff_re.findall(block)}
		out[mode] = {"wa": int(m.group(1)), "vendi": int(m.group(2)), "human": float(h.group(1)), "rows": rows, "diffs": diffs}
	return out


R = {t: parse(D / f"study2_{t}.txt") for t in tracks if (D / f"study2_{t}.txt").exists()}
ok = re.findall(r"(\w+): 500 pages, (\d+) ok; rated broken (\d+)", (D / f"study2_{next(iter(R))}.txt").read_text())


def clear(lo, hi):
	return "yes" if lo > 0 or hi < 0 else "no"


if fmt == "md":
	print("# Study 2 results\n")
	print("Made by `scripts/score_study2.sh` and `scripts/study2_tables.py` from the `study2_<track>.txt` files in this folder.")
	print("Briefs: `briefs/study23_ids.txt` (100), 5 samples per model. Broken rule: `quality/study23_broken_rule.md`.")
	print("Pages: " + ", ".join(f"{name[s]} {o} ok of 500 ({b} rated broken)" for s, o, b in ok) + ".\n")
	print("CS = content sensitivity = (W - A) / (1 - A): 1 means pages change fully with the brief, 0 means they look as alike")
	print("across briefs as within one. Vendi % of human uses one random page per brief (mean of 200 draws). Brackets are 95%")
	print("intervals: bootstrap over briefs for CS, half-samples for Vendi.\n")
	for mode, title in (("brokenfree", "Broken-free (main)"), ("all", "All pages")):
		r0 = next(iter(R.values()))[mode]
		print(f"## {title}\n")
		print(f"W, A and CS on {r0['wa']} briefs; Vendi on {r0['vendi']} briefs.\n")
		print("### Content sensitivity and Vendi % of human\n")
		print("| Track | " + " | ".join(f"CS {name[m]}" for m in models) + " | " + " | ".join(f"Vendi % {name[m]}" for m in models) + " |")
		print("|---|" + "---|" * 6)
		for t, r in R.items():
			rows = r[mode]["rows"]
			cs = [f"{rows[m][2]:.3f} [{rows[m][3]:.3f}, {rows[m][4]:.3f}]" for m in models]
			ve = [f"{rows[m][5]:.1f} [{rows[m][6]:.1f}, {rows[m][7]:.1f}]" for m in models]
			print(f"| {label[t]} | " + " | ".join(cs + ve) + " |")
		print("\n### W (same brief) and A (different briefs)\n")
		print("| Track | " + " | ".join(f"W {name[m]} | A {name[m]}" for m in models) + " |")
		print("|---|" + "---|" * 6)
		for t, r in R.items():
			rows = r[mode]["rows"]
			print(f"| {label[t]} | " + " | ".join(f"{rows[m][0]:.3f} | {rows[m][1]:.3f}" for m in models) + " |")
		print("\n### Differences between models (first model minus second)\n")
		print("| Track | Pair | CS diff [95%] | Interval clear of 0 | Vendi % diff [95%] | Interval clear of 0 |")
		print("|---|---|---|---|---|---|")
		for t, r in R.items():
			for (b, a), d in r[mode]["diffs"].items():
				print(f"| {label[t]} | {name[b]} - {name[a]} | {d[0]:+.3f} [{d[1]:+.3f}, {d[2]:+.3f}] | {clear(d[1], d[2])} | {d[3]:+.1f} [{d[4]:+.1f}, {d[5]:+.1f}] | {clear(d[4], d[5])} |")
		print()
elif fmt == "tex":
	r0 = next(iter(R.values()))["brokenfree"]
	short = {"sonnet": "Sonnet", "gemma": "Gemma", "qwen": "Qwen"}
	# CS without the leading zero (.75) and a math minus, so the 7 columns fit the ACL text width with room to spare
	cs_n = lambda x: ("$-$" if x < 0 else "") + f"{abs(x):.2f}".lstrip("0")
	ve_n = lambda x: ("$-$" if x < 0 else "") + f"{abs(x):.0f}"
	iv = lambda lo, hi, n: f"{{\\scriptsize[{n(lo)}, {n(hi)}]}}"
	print("% Made by scripts/study2_tables.py from the src.score23 outputs (scripts/score_study2.sh). Needs \\usepackage{booktabs}.")
	print("\\begin{table*}[t]\n\\centering\n\\small\n\\setlength{\\tabcolsep}{5pt}\n\\begin{tabular}{l ccc ccc}\n\\toprule")
	print(f" & \\multicolumn{{3}}{{c}}{{Content sensitivity ({r0['wa']} briefs)}} & \\multicolumn{{3}}{{c}}{{Vendi \\% of human ({r0['vendi']} briefs)}} \\\\")
	print("\\cmidrule(lr){2-4} \\cmidrule(lr){5-7}")
	print("Track & " + " & ".join(short[m] for m in models) + " & " + " & ".join(short[m] for m in models) + " \\\\\n\\midrule")
	for t, r in R.items():
		rows = r["brokenfree"]["rows"]
		cs = [f"{cs_n(rows[m][2])} {iv(rows[m][3], rows[m][4], cs_n)}" for m in models]
		ve = [f"{ve_n(rows[m][5])} {iv(rows[m][6], rows[m][7], ve_n)}" for m in models]
		print(f"{label[t]} & " + " & ".join(cs + ve) + " \\\\")
	print("\\bottomrule\n\\end{tabular}")
	print("\\caption{Study 2, broken-free. Content sensitivity $(W - A)/(1 - A)$, where $W$ is the mean similarity of two pages"
		" for the same brief and $A$ of two pages for different briefs; 1 means the design is set by the content, 0 means"
		" pages for one brief are no more alike than pages for different briefs. Vendi as \\% of human uses one page per brief. 100 briefs $\\times$ 5 samples per model;"
		" brackets are 95\\% intervals (bootstrap over briefs for content sensitivity, half-samples for Vendi).}")
	print("\\label{tab:study2}\n\\end{table*}")
