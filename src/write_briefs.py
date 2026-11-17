"""Turn page text or website ideas into briefs with no layout or style words, using a local Ollama model.

Usage:
	python -m src.write_briefs --config configs/briefs_llama.yaml --source page --input data/pages.jsonl --out briefs/design2code.jsonl
	python -m src.write_briefs --config configs/briefs_llama.yaml --source idea --input data/ideas.jsonl --out briefs/websight.jsonl

Each input line is {"id": ..., "source": ...}, where source is a page's visible text or an idea.
A rerun skips ids already in --out, so a crash loses nothing.

A "leak" is a word from the config's layout_words list in the brief, main item, content list, or links.
With --source page, a word that also appears in the page text is content (a name or slogan), not a leak.
With --source idea, the idea's layout words are instructions, so they always count.

Fix rules, applied the same way to every brief:
1. Ask at the config's temperature and seed.
2. If there is a leak, or the reply runs to max_tokens (the model got stuck repeating itself), ask again at
   retry_temperature with each retry seed.
3. If every attempt leaks, keep the first complete attempt and drop the content items and links that leak.
4. If the brief text or main item still leaks, or no attempt was complete, mark it "failed".
   Failed briefs are excluded and reported.
"""
import argparse
import collections
import json
import pathlib
import re
import urllib.request

import yaml

IDEA_SCHEMA = {
	"type": "object",
	"properties": {
		"purpose": {"type": "string"},
		"content": {"type": "array", "items": {"type": "string"}},
		"brief": {"type": "string"},
	},
	"required": ["purpose", "content", "brief"],
}
# Page briefs also record the page type, so error and status pages can be found and left out later,
# the one item a single-item page is about, and the menu links kept apart from the content shown.
PAGE_TYPES = ["error or status notice", "single item", "list or index", "home page", "other"]
PAGE_SCHEMA = {
	"type": "object",
	"properties": {
		"page_type": {"type": "string", "enum": PAGE_TYPES},
		"purpose": {"type": "string"},
		"main_item": {"type": "string"},
		"content": {"type": "array", "items": {"type": "string"}},
		"links": {"type": "array", "items": {"type": "string"}},
		"brief": {"type": "string"},
	},
	"required": ["page_type", "purpose", "main_item", "content", "links", "brief"],
}
SCHEMAS = {"page": PAGE_SCHEMA, "idea": IDEA_SCHEMA}


def layout_regex(words):
	# Longest first, so "navigation bar" matches before a shorter overlapping word.
	alternatives = "|".join(re.escape(w) for w in sorted(words, key=len, reverse=True))
	return re.compile(rf"\b({alternatives})\b", re.IGNORECASE)


def leaks(rx, text, allowed=frozenset()):
	return sorted({m.lower() for m in rx.findall(text)} - allowed)


def ask(cfg, prompt, temperature, seed, schema):
	"""The parsed reply, or None when it ran to max_tokens and so is cut off."""
	body = {
		"model": cfg["model"],
		"prompt": prompt,
		"format": schema,
		"stream": False,
		"options": {"temperature": temperature, "seed": seed, "num_ctx": cfg["num_ctx"], "num_predict": cfg["max_tokens"]},
	}
	req = urllib.request.Request(cfg["ollama_url"], json.dumps(body).encode(), {"Content-Type": "application/json"})
	with urllib.request.urlopen(req, timeout=300) as r:
		reply = json.loads(r.read())
	if reply.get("done_reason") == "length":
		return None
	return json.loads(reply["response"])


def described(out):
	"""All the text a brief hands to the page builder, for the leak check."""
	return " ".join([out["brief"], out.get("main_item", "")] + out["content"] + out.get("links", []))


def write_brief(cfg, rx, template, source, mode):
	allowed = frozenset(leaks(rx, source)) if mode == "page" else frozenset()
	prompt = template.replace("{layout_words}", ", ".join(cfg["layout_words"])).replace("{source}", source)
	attempts = [(cfg["temperature"], cfg["seed"])] + [(cfg["retry_temperature"], s) for s in cfg["retry_seeds"]]
	first = None
	for temperature, seed in attempts:
		out = ask(cfg, prompt, temperature, seed, SCHEMAS[mode])
		if out is None:
			continue
		first = first or (out, seed)
		if not leaks(rx, described(out), allowed):
			return out, seed, "clean" if seed == cfg["seed"] else "retried"
	if first is None:
		return {k: [] if v["type"] == "array" else "" for k, v in SCHEMAS[mode]["properties"].items()}, None, "failed"
	out, seed = first
	for k in ("content", "links"):
		if k in out:
			out[k] = [c for c in out[k] if not leaks(rx, c, allowed)]
	return out, seed, "failed" if leaks(rx, out["brief"] + " " + out.get("main_item", ""), allowed) else "items_dropped"


def main():
	ap = argparse.ArgumentParser()
	ap.add_argument("--config", required=True)
	ap.add_argument("--source", required=True, choices=["page", "idea"])
	ap.add_argument("--input", required=True)
	ap.add_argument("--out", required=True)
	a = ap.parse_args()

	cfg = yaml.safe_load(open(a.config))
	rx = layout_regex(cfg["layout_words"])
	template = pathlib.Path(cfg["prompts"][a.source]).read_text()
	rows = [json.loads(line) for line in open(a.input)]

	out_path = pathlib.Path(a.out)
	out_path.parent.mkdir(parents=True, exist_ok=True)
	done = {json.loads(line)["id"] for line in out_path.open()} if out_path.exists() else set()

	with out_path.open("a") as f:
		for i, row in enumerate(rows, 1):
			if row["id"] in done:
				continue
			out, seed, status = write_brief(cfg, rx, template, row["source"], a.source)
			record = {"id": row["id"], "source": row["source"], **out, "model": cfg["model"], "mode": a.source, "seed": seed, "status": status}
			f.write(json.dumps(record) + "\n")
			f.flush()
			print(f"[{i}/{len(rows)}] {row['id']}: {status}")

	counts = collections.Counter(json.loads(line)["status"] for line in out_path.open())
	print("summary:", dict(counts))


if __name__ == "__main__":
	main()
