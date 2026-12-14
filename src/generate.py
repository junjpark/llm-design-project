"""Generate one AI page per brief with an open model through vLLM.

Usage (Colab GPU):
	python -m src.generate --config configs/qwen_inst.yaml --batch 1 --out OUT [--sample 50]
	python -m src.generate --config configs/qwen_inst.yaml --sample 50 --print-ids   (the ids of a trial stage)

Reads the briefs in the config, keeps the pages the audit marks in_part0 (449 of 484), and writes
	OUT/<config name>/batch<N>/<id>.html    the extracted page
	OUT/<config name>/batch<N>/pages.jsonl  one line per page: id, seed, finish_reason, tokens, raw reply
Pages already in pages.jsonl are skipped, so a run that stops can be restarted.

Each request has its own seed, built from the batch and the page id, so batch 1 and batch 2 are independent
draws and a rerun of a batch repeats it.

--sample N runs a trial stage: the first N briefs of one fixed order (trial_order), written into the normal
batch folder. Stages nest (the first 20 are inside the first 50, and so on) and a page's seed does not depend
on the stage, so trial pages are real batch pages and the full run only adds the rest. If the prompt or a
config changes after a stage, delete that batch folder and start again: never mix pages from two setups.

The model sees the brief paragraph plus the content and links lists, filled into the config's prompt template.
Instruct models get it as a chat message; base models (chat: false) get it as plain text to continue. A base
model's prompt is the start of the HTML file (prompts/base.txt), so its page is the prompt plus the
continuation, and generation stops at the first </html> (base models otherwise run on into a second page)."""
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


def trial_order(briefs):
	"""One fixed order of the briefs for trial stages: the 20 pilot briefs first (the sample the 20-brief pilot
	used), then the rest shuffled. Every model and batch uses the same order."""
	pilot = random.Random(0).sample(briefs, 20)
	ids = {b["id"] for b in pilot}
	rest = [b for b in briefs if b["id"] not in ids]
	random.Random(1).shuffle(rest)
	return sorted(pilot, key=briefs.index) + rest


def sampling(cfg):
	"""vLLM SamplingParams from a config. top_p defaults to 1.0 (vLLM's own default), so configs without it run as before."""
	return {"temperature": cfg["temperature"], "top_p": cfg.get("top_p", 1.0), "min_p": cfg["min_p"], "max_tokens": cfg["max_tokens"]}


def seed_for(batch, pid):
	return zlib.crc32(f"{batch}:{pid}".encode())  # stable across runs and machines, unlike hash()


DIRECTIONS = 5  # the brainstorm prompt (prompts/instruct_v5_brainstorm.txt) asks for this many directions


def direction_for(batch, pid):
	"""Which listed direction a brainstorm page builds. A brief's batches 1 to 5 take directions 1 to 5 once each,
	in an order fixed by the page id, so its 5 samples cover every direction; batch 6 starts the order again."""
	order = random.Random(zlib.crc32(f"direction:{pid}".encode())).sample(range(1, DIRECTIONS + 1), DIRECTIONS)
	return order[(batch - 1) % DIRECTIONS]


def fill_prompt(template, b, batch):
	"""The prompt for one brief: {brief} becomes the brief text, {k} (brainstorm prompt only) the direction number."""
	return template.replace("{k}", str(direction_for(batch, b["id"]))).replace("{brief}", brief_text(b))  # {k} first: a brief may contain "{k}"


def extract_html(reply):
	"""The HTML document in a reply, without code fences or chatter around it."""
	m = re.search(r"```(?:html)?\s*\n(.*?)(?:```|$)", reply, re.S | re.I)
	text = m.group(1) if m else reply
	start = re.search(r"<!doctype html|<html", text, re.I)
	if start:
		text = text[start.start():]
	end = text.lower().rfind("</html>")
	return (text[:end + len("</html>")] if end != -1 else text).strip()


def page_of(cfg, prompt, reply):
	"""The saved page: base models continue the prompt, so the prompt is the start of their page."""
	return extract_html(reply) if cfg.get("chat", True) else prompt + reply


def main():
	ap = argparse.ArgumentParser()
	ap.add_argument("--config", required=True)
	ap.add_argument("--batch", type=int)
	ap.add_argument("--out")
	ap.add_argument("--sample", type=int, help="trial stage: only the first N briefs of trial_order")
	ap.add_argument("--print-ids", action="store_true", help="print the stage's ids, comma-separated, and stop")
	a = ap.parse_args()
	cfg = yaml.safe_load(open(a.config))

	briefs = load_briefs(cfg)
	if a.sample:
		briefs = trial_order(briefs)[:a.sample]
	if a.print_ids:
		print(",".join(b["id"] for b in briefs))
		return
	if a.batch is None or a.out is None:
		ap.error("--batch and --out are required unless --print-ids")
	out = pathlib.Path(a.out) / cfg["name"] / f"batch{a.batch}"
	out.mkdir(parents=True, exist_ok=True)
	log = out / "pages.jsonl"
	done = {json.loads(l)["id"] for l in log.open()} if log.exists() else set()
	todo = [b for b in briefs if b["id"] not in done]
	print(f"{cfg['name']} batch {a.batch}: {len(briefs)} briefs{f' (trial stage {a.sample})' if a.sample else ''}, {len(todo)} to generate -> {out}")
	if not todo:
		return

	from vllm import LLM, SamplingParams  # imported here so the helpers above work without a GPU
	llm = LLM(model=cfg["model"], dtype=cfg["dtype"], max_model_len=cfg["max_model_len"], seed=cfg["seed"], **cfg.get("llm_kwargs", {}))
	template = pathlib.Path(cfg["prompt_template"]).read_text()
	prompts = [fill_prompt(template, b, a.batch) for b in todo]
	stop = {} if cfg.get("chat", True) else {"stop": ["</html>"], "include_stop_str_in_output": True}
	params = [SamplingParams(**sampling(cfg), seed=seed_for(a.batch, b["id"]), **stop) for b in todo]
	if cfg.get("chat", True):
		results = llm.chat([[{"role": "user", "content": p}] for p in prompts], params)
	else:
		results = llm.generate(prompts, params)

	with log.open("a") as f:
		for b, prompt, p, r in zip(todo, prompts, params, results):
			o = r.outputs[0]
			(out / f"{b['id']}.html").write_text(page_of(cfg, prompt, o.text))
			f.write(json.dumps({"id": b["id"], "seed": p.seed, "finish_reason": o.finish_reason, "tokens": len(o.token_ids), "reply": o.text}) + "\n")
	rows = [json.loads(l) for l in log.open()]
	cut = sum(r["finish_reason"] == "length" for r in rows)
	print(f"done: {len(rows)} pages in {out.name}, {cut} cut off at max_tokens")


if __name__ == "__main__":
	main()
