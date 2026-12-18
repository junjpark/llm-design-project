"""Study 1 markdown tables from the src.score outputs in DIR (scripts/score_study1.sh writes them): main Vendi row per
track and model, % of human, and the mean pair distance check. Usage: .venv/bin/python scripts/study1_tables.py DIR"""
import re, sys, pathlib
S = pathlib.Path(sys.argv[1])
tracks = ["embeddings", "color", "color_roles", "typography", "interaction", "decoration"]
label = {"embeddings": "layout"}
for b in (1, 2):
	for mode in ("all", "brokenfree"):
		print(f"\n### batch {b}, {mode}\n")
		print("| track | briefs | human | model | Vendi | diff [95% half-sample] | p | % of human | pair dist diff, p |")
		print("|---|---|---|---|---|---|---|---|---|")
		for t in [t for t in tracks if (S / f"b{b}_{t}_{mode}.txt").exists() and (S / f"b{b}_{t}_{mode}.txt").stat().st_size]:
			txt = (S / f"b{b}_{t}_{mode}.txt").read_text()
			n = re.match(r"(\d+) briefs", txt).group(1)
			blocks = txt.split("\n\n")
			main = next(x for x in blocks if x.startswith("Vendi (main)") or "(main)" in x.split("\n")[0])
			check = next(x for x in blocks if x.startswith("Mean pair distance"))
			rows = {l.split()[0]: l for l in main.splitlines()[2:]}
			crow = {l.split()[0]: l for l in check.splitlines()[2:]}
			h = float(rows["human"].split()[1])
			for m in ("sonnet", "qwen", "gemma"):
				mm = re.match(r"(\S+)\s+([\d.]+)\s+([+-][\d.]+) \[([+-][\d.]+), ([+-][\d.]+)\], p = ([\d.]+)", rows[m])
				cm = re.match(r"(\S+)\s+([\d.]+)\s+([+-][\d.]+) \[.*\], p = ([\d.]+)", crow[m])
				v = float(mm.group(2))
				print(f"| {label.get(t, t)} | {n} | {h:.3f} | {m} | {v:.3f} | {mm.group(3)} [{mm.group(4)}, {mm.group(5)}] | {mm.group(6)} | {100*v/h:.1f}% | {cm.group(3)}, {cm.group(4)} |")
