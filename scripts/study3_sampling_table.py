"""Study 3 sampling table (LaTeX) from the src.score23 outputs in DIR (scripts/score_study3.sh writes them),
broken-free. For Gemma and Qwen, the change from the default setting at temperature 0.7 and 1.3 and top_p 0.80 and
0.95: Vendi as % of human (points) and content sensitivity, per track. Bold: the 95% interval of the change excludes 0.
Usage: .venv/bin/python scripts/study3_sampling_table.py DIR > DIR/sampling_table.tex"""
import re, sys, pathlib

D = pathlib.Path(sys.argv[1])
tracks = ["embeddings", "color", "color_roles", "typography", "interaction", "decoration"]
label = {"embeddings": "Layout", "color": "Color", "color_roles": "Color roles", "typography": "Typography",
	"interaction": "Interaction", "decoration": "Decoration"}
models = ["gemma", "qwen"]
settings = [("temp", "temp07"), ("temp", "temp13"), ("topp", "topp080"), ("topp", "topp095")]
num = r"([+-]?[\d.]+)"
diff_re = re.compile(rf"(\w+?)_(\w+) - \w+_none: content sensitivity {num} \[{num}, {num}\], Vendi % of human {num} \[{num}, {num}\]")

d, briefs = {}, {}
for lever in ("temp", "topp"):
	for t in tracks:
		block = (D / f"sampling_{lever}_{t}.txt").read_text().split("\n## ")[2]   # header, All pages, Broken-free
		assert block.startswith("Broken-free"), (lever, t)
		briefs[lever] = re.search(r"W, A on (\d+) briefs; Vendi on (\d+) briefs", block).groups()
		for m, s, c, clo, chi, v, vlo, vhi in diff_re.findall(block):
			d[t, m, s] = {"cs": (float(c), float(clo) * float(chi) > 0), "vendi": (float(v), float(vlo) * float(vhi) > 0)}
assert len(d) == len(tracks) * len(models) * len(settings)


def cell(x, sig, cs):
	s = f"{x:+.2f}".replace("0.", ".") if cs else f"{x:+.1f}"
	if float(s) == 0:   # a change that rounds to zero gets no sign
		s = ".00" if cs else "0.0"
	s = s.replace("-", "\\textminus{}")   # a text minus, so bold cells get a bold sign
	return f"\\textbf{{{s}}}" if sig else s


print(f"""% Made by scripts/study3_sampling_table.py from the src.score23 outputs (scripts/score_study3.sh). Needs booktabs.
\\begin{{table*}}[t]   % full width, so the appendix floats stay in order
\\centering
\\small
\\setlength{{\\tabcolsep}}{{6pt}}
\\begin{{tabular}}{{l cccc cccc}}
\\toprule
 & \\multicolumn{{4}}{{c}}{{Gemma}} & \\multicolumn{{4}}{{c}}{{Qwen}} \\\\
\\cmidrule(lr){{2-5}} \\cmidrule(lr){{6-9}}
 & \\multicolumn{{2}}{{c}}{{T}} & \\multicolumn{{2}}{{c}}{{$p$}} & \\multicolumn{{2}}{{c}}{{T}} & \\multicolumn{{2}}{{c}}{{$p$}} \\\\
\\cmidrule(lr){{2-3}} \\cmidrule(lr){{4-5}} \\cmidrule(lr){{6-7}} \\cmidrule(lr){{8-9}}
Track & 0.7 & 1.3 & .80 & .95 & 0.7 & 1.3 & .80 & .95 \\\\""")
for key, title in (("vendi", "Change in relative diversity (RD, points)"), ("cs", "Change in content sensitivity")):
	print(f"\\midrule\n\\multicolumn{{9}}{{l}}{{\\emph{{{title}}}}} \\\\")
	for t in tracks:
		cells = [cell(*d[t, m, s][key], key == "cs") for m in models for _, s in settings]
		print(f"{label[t]} & " + " & ".join(cells) + " \\\\")
print(f"""\\bottomrule
\\end{{tabular}}
\\caption{{Study 3, sampling: change from the default (T 1.0, $p$ 1.0). T: temperature; $p$: top-$p$. Bold: 95\\% interval excludes 0. Briefs (Vendi / CS): {briefs['temp'][1]} / {briefs['temp'][0]} for T, {briefs['topp'][1]} / {briefs['topp'][0]} for $p$.}}
\\label{{tab:study3sampling}}
\\end{{table*}}""")
