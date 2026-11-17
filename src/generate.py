"""Generate one AI page per brief with an open model through vLLM.

Usage (Colab GPU):
	python -m src.generate --config configs/part0_qwen_inst.yaml --batch 1 --out OUT [--sample 20]

Reads the briefs in the config, keeps the pages the audit marks in_part0 (453 of 484), and writes
	OUT/<config name>/batch<N>/<id>.html    the extracted page
	OUT/<config name>/batch<N>/pages.jsonl  one line per page: id, seed, finish_reason, tokens, raw reply
Pages already in pages.jsonl are skipped, so a run that stops can be restarted.

Each request has its own seed, built from the batch and the page id, so batch 1 and batch 2 are independent
draws and a rerun of a batch repeats it. --sample N takes a fixed random sample of N pages (the same N pages
for every model), for pilots.

The model sees the brief paragraph plus the content and links lists, filled into the config's prompt template.
Instruct models get it as a chat message; base models (chat: false) get it as plain text to continue."""
import argparse, csv, json, pathlib, random, re, zlib
import yaml


def load_briefs(cfg):
	"""The briefs that go into Part 0, in file order."""
	keep = {r["id"] for r in csv.DictReader(open(cfg["audit"])) if r["in_part0"] == "y"}
	return [b for b in map(json.loads, open(cfg["briefs"])) if b["id"] in keep]


def brief_text(b):
	parts = [b["brief"]]
	if b["content"]:
		parts.append("Content on the page:\n" + "\n".join(f"- {c}" for c in b["content"]))
	if b["links"]:
		parts.append("Links on the page:\n" + "\n".join(f"- {l}" for l in b["links"]))
	return "\n\n".join(parts)


def seed_for(batch, pid):
	return zlib.crc32(f"{batch}:{pid}".encode())  # stable across runs and machines, unlike hash()


def extract_html(reply):
	"""The HTML document in a reply, without code fences or chatter around it."""
	m = re.search(r"```(?:html)?\s*\n(.*?)(?:```|$)", reply, re.S | re.I)
	text = m.group(1) if m else reply
	start = re.search(r"<!doctype html|<html", text, re.I)
	if start:
		text = text[start.start():]
	end = text.lower().rfind("</html>")
	return (text[:end + len("</html>")] if end != -1 else text).strip()


def main():
	ap = argparse.ArgumentParser()
	ap.add_argument("--config", required=True)
	ap.add_argument("--batch", type=int, required=True)
	ap.add_argument("--out", required=True)
	ap.add_argument("--sample", type=int, help="fixed random sample of N briefs, for pilots")
	a = ap.parse_args()
	cfg = yaml.safe_load(open(a.config))

	briefs = load_briefs(cfg)
	if a.sample:
		briefs = sorted(random.Random(0).sample(briefs, a.sample), key=lambda b: briefs.index(b))
	out = pathlib.Path(a.out) / cfg["name"] / (f"pilot{a.sample}_batch{a.batch}" if a.sample else f"batch{a.batch}")
	out.mkdir(parents=True, exist_ok=True)
	log = out / "pages.jsonl"
	done = {json.loads(l)["id"] for l in log.open()} if log.exists() else set()
	todo = [b for b in briefs if b["id"] not in done]
	print(f"{cfg['name']} batch {a.batch}: {len(briefs)} briefs, {len(todo)} to generate -> {out}")
	if not todo:
		return

	from vllm import LLM, SamplingParams  # imported here so the helpers above work without a GPU
	llm = LLM(model=cfg["model"], dtype=cfg["dtype"], max_model_len=cfg["max_model_len"], seed=cfg["seed"], **cfg.get("llm_kwargs", {}))
	template = pathlib.Path(cfg["prompt_template"]).read_text()
	prompts = [template.replace("{brief}", brief_text(b)) for b in todo]
	params = [SamplingParams(temperature=cfg["temperature"], min_p=cfg["min_p"], max_tokens=cfg["max_tokens"], seed=seed_for(a.batch, b["id"])) for b in todo]
	if cfg.get("chat", True):
		results = llm.chat([[{"role": "user", "content": p}] for p in prompts], params)
	else:
		results = llm.generate(prompts, params)

	with log.open("a") as f:
		for b, p, r in zip(todo, params, results):
			o = r.outputs[0]
			(out / f"{b['id']}.html").write_text(extract_html(o.text))
			f.write(json.dumps({"id": b["id"], "seed": p.seed, "finish_reason": o.finish_reason, "tokens": len(o.token_ids), "reply": o.text}) + "\n")
	rows = [json.loads(l) for l in log.open()]
	cut = sum(r["finish_reason"] == "length" for r in rows)
	print(f"done: {len(rows)} pages, {cut} cut off at max_tokens")


if __name__ == "__main__":
	main()
