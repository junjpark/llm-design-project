"""Path 2 trial gates (quality/path2_criteria.md) for every base-prompt arm at one trial stage.

Usage: python -m src.path2_gates --stage 20 [--batch 1]
Render each arm first: python -m src.render --pages data/outputs/<arm>/batch1 --out data/renders/<arm>_batch1

Per arm, on the stage's briefs (the first N of src.generate.trial_order):
	gate 1, mechanics   every page starts with its prompt, holds one document, and ends at its </html> if it has
	                    one; the renderer ran on every page without an error. vLLM reports finish_reason "stop" both
	                    for the </html> stop and for the model ending on its own, so a page may stop without </html>
	gate 2, format      at least 80% of pages render non-blank, at most 10% cut off at the token cap
	gate 3, on topic    mean link coverage at least half that of the same model's instruct pages on the same briefs
It never computes a diversity number: the criteria keep diversity out of the trials."""
import argparse, json, pathlib, statistics
import yaml
from src.generate import brief_text, load_briefs, trial_order
from src.validity import link_coverage

ARMS = {"qwen_base": "qwen_inst", "qwen_inst_baseprompt": "qwen_inst", "gemma_pt": "gemma_it", "gemma_it_baseprompt": "gemma_it"}


def mechanics_ok(prompt, page):
	"""Gate 1 for one page: it starts with its prompt, holds one document, and ends at its </html> if it has one.
	A page without </html> was cut off or ended by the model; that is a model result for gate 2 and the raters."""
	low = page.lower()
	ends = low.count("</html>") == 0 or (low.count("</html>") == 1 and low.rstrip().endswith("</html>"))
	return page.startswith(prompt) and low.count("<!doctype") == 1 and ends


def jsonl(path):
	return {r["id"]: r for r in map(json.loads, open(path))}


def main():
	ap = argparse.ArgumentParser()
	ap.add_argument("--stage", type=int, required=True)
	ap.add_argument("--batch", type=int, default=1)
	a = ap.parse_args()
	print(f"## Stage {a.stage}, batch {a.batch}\n")
	print("| Arm | Pages | G1 prompt + one </html> | G1 render errors | G2 non-blank | G2 cut off | G3 coverage (instruct) | Gates |")
	print("| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |")
	for arm, inst in ARMS.items():
		out = pathlib.Path(f"data/outputs/{arm}/batch{a.batch}")
		if not out.exists():
			print(f"| {arm} | not generated | | | | | | |")
			continue
		cfg = yaml.safe_load(open(f"configs/{arm}.yaml"))
		briefs = trial_order(load_briefs(cfg))[:a.stage]
		gen, ren = jsonl(out / "pages.jsonl"), jsonl(f"data/renders/{arm}_batch{a.batch}/render.jsonl")
		missing = [b["id"] for b in briefs if b["id"] not in gen or b["id"] not in ren]
		if missing:
			print(f"| {arm} | missing or unrendered: {', '.join(missing)} | | | | | | |")
			continue
		template = pathlib.Path(cfg["prompt_template"]).read_text()
		n = len(briefs)
		mech = sum(mechanics_ok(template.replace("{brief}", brief_text(b)), (out / f"{b['id']}.html").read_text()) for b in briefs)
		errors = sum(ren[b["id"]]["error"] is not None for b in briefs)
		shown = sum(ren[b["id"]]["ok"] and not ren[b["id"]]["blank"] for b in briefs)
		cut = sum(gen[b["id"]]["finish_reason"] == "length" for b in briefs)
		cov = lambda d: statistics.mean(c for b in briefs if (c := link_coverage((d / f"{b['id']}.html").read_text(errors="replace"), b["links"])) is not None)
		mine, theirs = cov(out), cov(pathlib.Path(f"data/outputs/{inst}/batch{a.batch}"))
		g1, g2, g3 = mech == n and errors == 0, shown >= 0.8 * n and cut <= 0.1 * n, mine >= 0.5 * theirs
		gates = f"1 {'pass' if g1 else 'FAIL'}" + (f", 2 {'pass' if g2 else 'FAIL'}, 3 {'pass' if g3 else 'FAIL'}" if a.stage >= 20 else "")
		print(f"| {arm} | {n} | {mech} / {n} | {errors} | {shown} / {n} ({shown / n:.0%}) | {cut} ({cut / n:.0%}) | {mine:.2f} ({theirs:.2f}) | {gates} |")
	print("\nGates 2 and 3 are judged from stage 20 on; at stage 5 their numbers are shown for information only.")


if __name__ == "__main__":
	main()
