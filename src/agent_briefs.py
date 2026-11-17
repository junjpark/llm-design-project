"""Briefs written by Claude Opus 5.5 running as Claude Code agents, with the same prompt and checks as src/write_briefs.py.

An agent cannot be called like Ollama, so the run has three steps:
	python -m src.agent_briefs prompts --config configs/briefs_llama.yaml --input data/pages.jsonl --dir data/brief_prompts
		writes N.txt (the filled-in page prompt for the Nth page, 1-based) and schema.json
	(agents answer each N.txt and append {"n": N, "reply": {...}} lines to data/brief_prompts/raw/*.jsonl)
	python -m src.agent_briefs import --config configs/briefs_llama.yaml --input data/pages.jsonl --dir data/brief_prompts --out briefs/design2code_v3.jsonl

Import reads the raw files in name order and keeps, for each page, the first valid reply that passes the word filter,
like write_briefs keeps the first clean attempt. A page with no clean reply keeps its first valid reply, with leaking
content items and links dropped ("items_dropped"), or "failed" when the brief or main item still leaks.
Pages with no valid reply are listed so they can be asked again; import writes nothing until every page has one,
unless --allow-missing, which writes them with empty fields and status "no_reply" (they fail the audit).
--keep FILE lists pages ("n reason" per line) whose filter hits a person checked and found to be ordinary words,
such as "inviting" as a verb; their first valid reply is kept whole, with status "kept_after_review"."""
import argparse, collections, json, pathlib
import yaml
from src.write_briefs import PAGE_SCHEMA, described, layout_regex, leaks

MODEL = "claude-opus-5-5 (Claude Code agent)"


def valid(out):
	props = PAGE_SCHEMA["properties"]
	return (isinstance(out, dict) and set(out) == set(props)
		and out["page_type"] in props["page_type"]["enum"]
		and all(isinstance(out[k], str) for k in ("purpose", "main_item", "brief"))
		and all(isinstance(out[k], list) and all(isinstance(c, str) for c in out[k]) for k in ("content", "links")))


def choose(replies, rx, source):
	"""(out, attempt, status) from one page's replies in order, or None when none is valid."""
	allowed = frozenset(leaks(rx, source))
	ok = [(i, r) for i, r in enumerate(replies, 1) if valid(r)]
	if not ok:
		return None
	for i, r in ok:
		if not leaks(rx, described(r), allowed):
			return r, i, "clean" if i == 1 else "retried"
	i, out = ok[0]
	out = dict(out)
	for k in ("content", "links"):
		out[k] = [c for c in out[k] if not leaks(rx, c, allowed)]
	return out, i, "failed" if leaks(rx, out["brief"] + " " + out["main_item"], allowed) else "items_dropped"


def main():
	ap = argparse.ArgumentParser()
	ap.add_argument("step", choices=["prompts", "import"])
	ap.add_argument("--config", required=True)
	ap.add_argument("--input", required=True)
	ap.add_argument("--dir", required=True)
	ap.add_argument("--out")
	ap.add_argument("--model", default=MODEL, help="the writer recorded in each brief")
	ap.add_argument("--keep", help="file of 'n reason' lines: filter hits checked by hand and kept")
	ap.add_argument("--allow-missing", action="store_true")
	a = ap.parse_args()
	cfg = yaml.safe_load(open(a.config))
	rows = [json.loads(line) for line in open(a.input)]
	d = pathlib.Path(a.dir)

	if a.step == "prompts":
		template = pathlib.Path(cfg["prompts"]["page"]).read_text()
		(d / "raw").mkdir(parents=True, exist_ok=True)
		for n, row in enumerate(rows, 1):
			(d / f"{n}.txt").write_text(template.replace("{layout_words}", ", ".join(cfg["layout_words"])).replace("{source}", row["source"]))
		json.dump(PAGE_SCHEMA, open(d / "schema.json", "w"), indent=1)
		print(f"wrote {len(rows)} prompts to {d}")
		return

	replies = collections.defaultdict(list)
	for f in sorted((d / "raw").glob("*.jsonl")):
		for line in f.open():
			o = json.loads(line)
			replies[o["n"]].append(o["reply"])
	rx = layout_regex(cfg["layout_words"])
	keep = {int(l.split()[0]) for l in open(a.keep) if l.strip()} if a.keep else set()
	records, redo = [], []
	for n, row in enumerate(rows, 1):
		got = choose(replies[n], rx, row["source"])
		if got is None:
			redo.append(n)
			if a.allow_missing:
				empty = {k: [] if v["type"] == "array" else "" for k, v in PAGE_SCHEMA["properties"].items()}
				records.append({"id": row["id"], "source": row["source"], **empty, "model": a.model, "mode": "page", "seed": None, "attempt": None, "status": "no_reply"})
			continue
		out, attempt, status = got
		if n in keep and status in ("failed", "items_dropped"):
			attempt, out = next((i, r) for i, r in enumerate(replies[n], 1) if valid(r))
			status = "kept_after_review"
		records.append({"id": row["id"], "source": row["source"], **out, "model": a.model, "mode": "page", "seed": None, "attempt": attempt, "status": status})
	if redo:
		print(f"{len(redo)} pages have no valid reply yet, ask again: {redo}")
		if not a.allow_missing:
			return
	with open(a.out, "w") as f:
		f.writelines(json.dumps(r) + "\n" for r in records)
	print("summary:", dict(collections.Counter(r["status"] for r in records)))
	print("page types:", dict(collections.Counter(r["page_type"] for r in records)))
	print("not clean:", [n for n, r in enumerate(records, 1) if r["status"] in ("failed", "items_dropped")])


if __name__ == "__main__":
	main()
