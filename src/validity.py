"""Validity next to diversity for every v4 set: the plan's rule that diversity is never reported without validity.

Usage: python -m src.validity > data/renders/v4_validity.txt

Two brief samples, the two the blind broken ratings cover:
	first 150 briefs   all seven sets rated (data/renders/v4_blind)
	all 449 briefs     human and both Qwen batches rated (v4_blind plus data/renders/v4_blind_rest);
	                   Sonnet and Gemma were rated on the first 150 only, so their broken count shows "-"
Per set and sample:
	no render   render error or blank screenshot (render.jsonl from src.render)
	cut off     stopped at the token cap (finish_reason "length" in the generator's pages.jsonl)
	refused     the model refused (finish_reason "refusal"); counts as broken (quality/README.md)
	broken      flagged by both raters, plus the one-rater flags the user kept (broken.json), plus refused
	valid       share of pages not broken
	on brief    mean link coverage (link_coverage below): content fidelity, reported, never used to drop pages;
	            brokenness is layout only (quality/path2_criteria.md, 2026-11-18)
	Vendi       on all pages of the same briefs, so every row puts validity and diversity side by side
Vendi differences only; their intervals and p-values are in v4_stage150_scores.txt and v4_full_scores.txt."""
import csv, json
from html.parser import HTMLParser
from src.score import load, vendi

R = "data/renders/"
SETS = {  # blind-rating name: (render folder, generator output folder)
	"human": (R + "human", None),
	"sonnet_b1": (R + "sonnet_batch1", "data/outputs/sonnet/batch1"),
	"sonnet_b2": (R + "sonnet_batch2", "data/outputs/sonnet/batch2"),
	"gemma_b1": (R + "gemma_it_batch1", "data/outputs/gemma_it/batch1"),
	"gemma_b2": (R + "gemma_it_batch2", "data/outputs/gemma_it/batch2"),
	"qwen_b1": (R + "qwen_inst_batch1", "data/outputs/qwen_inst/batch1"),
	"qwen_b2": (R + "qwen_inst_batch2", "data/outputs/qwen_inst/batch2"),
}
RATINGS = [R + "v4_blind", R + "v4_blind_rest"]


def jsonl(path):
	return {r["id"]: r for r in map(json.loads, open(path))}


class _Text(HTMLParser):
	"""Visible text of a page: tag contents, minus comments, <style>, <script> and <head>."""
	def __init__(self):
		super().__init__()
		self.parts, self.skip = [], 0
	def handle_starttag(self, tag, attrs):
		self.skip += tag in ("style", "script", "head")
	def handle_endtag(self, tag):
		self.skip -= tag in ("style", "script", "head") and self.skip > 0
	def handle_data(self, data):
		if not self.skip:
			self.parts.append(data)


def link_coverage(page, links):
	"""On-topic check: the share of the brief's link labels found in the page's visible text, or None when the
	brief lists no links. Comments do not count, so the brief inside a base prompt's comment never matches."""
	if not links:
		return None
	p = _Text()
	p.feed(page)
	text = " ".join(" ".join(p.parts).split()).lower()
	return sum(" ".join(l.split()).lower() in text for l in links) / len(links)


def broken_count(name, ids, rated, broken, refused):
	"""Broken pages of one set on ids, or None when some of those pages were never rated."""
	ids = set(ids)
	if not ids <= {i for s, i in rated if s == name} | refused:
		return None
	return len(ids & ({i for s, i in broken if s == name} | refused))


def main():
	part0 = [r["id"] for r in csv.DictReader(open("briefs/design2code_v4_audit.csv")) if r["in_part0"] == "y"]
	stage = open(RATINGS[0] + "/ids.txt").read().strip().split(",")
	assert len(part0) == 449 and len(stage) == 150 and set(stage) <= set(part0)
	rated, broken = set(), set()
	for d in RATINGS:
		rated |= {tuple(v) for v in json.load(open(d + "/key.json")).values()}
		broken |= {tuple(v) for v in json.load(open(d + "/broken.json"))["broken"]}
	assert broken <= rated
	links = {b["id"]: b["links"] for b in map(json.loads, open("briefs/design2code_v4.jsonl"))}
	for title, ids in [("First 150 briefs (stage 150): all seven sets rated", stage),
			("All 449 Part 0 briefs: human and Qwen rated, Sonnet and Gemma only on the first 150", part0)]:
		print(f"## {title}\n")
		print("| Set | Pages | No render | Cut off | Refused | Broken | Valid | On brief | Vendi | vs human |")
		print("| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
		human = None
		for name, (renders, outputs) in SETS.items():
			ren = jsonl(renders + "/render.jsonl")
			gen = jsonl(outputs + "/pages.jsonl") if outputs else {}
			fin = [gen[i]["finish_reason"] for i in ids if gen]
			refused = {i for i in ids if gen and gen[i]["finish_reason"] == "refusal"}
			b = broken_count(name, ids, rated, broken, refused)
			v = vendi(load(renders, ids))
			human = v if human is None else human
			html = outputs or "data/design2code"
			cov = [c for i in ids if (c := link_coverage(open(f"{html}/{i}.html", errors="replace").read(), links[i])) is not None]
			print(f"| {name} | {len(ids)} | {sum(not ren[i]['ok'] or ren[i]['blank'] for i in ids)} | "
				f"{fin.count('length')} | {len(refused)} | "
				+ ("-" if b is None else f"{b} ({b / len(ids):.0%})") + " | "
				+ ("-" if b is None else f"{1 - b / len(ids):.0%}") + f" | {sum(cov) / len(cov):.2f} | {v:.3f} | "
				+ ("" if name == "human" else f"{v - human:+.3f}") + " |")
		print()


if __name__ == "__main__":
	main()
