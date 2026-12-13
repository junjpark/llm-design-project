"""Generate one AI page per brief with a Claude model, through the Message Batches API (half price).

Usage (on the Mac; reads ANTHROPIC_API_KEY from the environment or from .env):
	python -m src.generate_claude --config configs/sonnet.yaml --batch 1 --out data/outputs [--sample 50]

Same briefs, prompt, trial stages, and output layout as src/generate.py:
	OUT/<config name>/batch<N>/<id>.html    the extracted page
	OUT/<config name>/batch<N>/pages.jsonl  one line per page: id, finish_reason, tokens, input_tokens, api_batch, reply
	OUT/<config name>/batch<N>/api_batches.jsonl  every batch sent, so a run that stops resumes instead of paying twice
The model runs with the API defaults (no temperature, default thinking and effort). batch 1 and batch 2 are
separate calls, so they are independent draws; the API has no seed, so a rerun does not repeat a page.
Pages that error or expire are not written, so running the same command again retries them.
Before sending, it prints the number of pages and an estimated cost and asks to go on (--yes skips the question)."""
import argparse, json, os, pathlib, time
import yaml
from src.generate import extract_html, fill_prompt, load_briefs, trial_order

POLL_SECONDS = 60


def load_key():
	if os.environ.get("ANTHROPIC_API_KEY"):
		return
	env = pathlib.Path(".env")
	for line in env.read_text().splitlines() if env.exists() else []:
		if line.startswith("ANTHROPIC_API_KEY="):
			os.environ["ANTHROPIC_API_KEY"] = line.split("=", 1)[1].strip().strip('"').strip("'")
			return
	raise SystemExit("ANTHROPIC_API_KEY is not set and not in .env")


def requests_for(cfg, briefs, batch):
	template = pathlib.Path(cfg["prompt_template"]).read_text()
	return [{"custom_id": b["id"], "params": {"model": cfg["model"], "max_tokens": cfg["max_tokens"],
		"messages": [{"role": "user", "content": fill_prompt(template, b, batch)}]}} for b in briefs]


PRICE_IN, PRICE_OUT = 1.00, 5.00  # Sonnet 5.5 batch prices, dollars per million tokens (half of $2 / $10)


def rows_in(log):
	return [json.loads(l) for l in log.open()] if log.exists() else []


def estimate(rows, n):
	"""Dollars for n more pages, from the average page so far (thinking included), or 3,000 output tokens."""
	tin = sum(r["input_tokens"] for r in rows) / len(rows) if rows else 700
	tout = sum(r["tokens"] for r in rows) / len(rows) if rows else 3000
	return n * (tin * PRICE_IN + tout * PRICE_OUT) / 1e6


def record(result, api_batch):
	"""The pages.jsonl line for a succeeded result, or None for one to retry."""
	if result.result.type != "succeeded":
		return None
	msg = result.result.message
	text = "".join(b.text for b in msg.content if b.type == "text")
	return {"id": result.custom_id, "finish_reason": "length" if msg.stop_reason == "max_tokens" else msg.stop_reason,
		"tokens": msg.usage.output_tokens, "input_tokens": msg.usage.input_tokens, "api_batch": api_batch, "reply": text}


def main():
	ap = argparse.ArgumentParser()
	ap.add_argument("--config", required=True)
	ap.add_argument("--batch", type=int, required=True)
	ap.add_argument("--out", required=True)
	ap.add_argument("--sample", type=int, help="trial stage: only the first N briefs of trial_order")
	ap.add_argument("--yes", action="store_true", help="send without asking (the estimated cost is still printed)")
	a = ap.parse_args()
	cfg = yaml.safe_load(open(a.config))
	briefs = load_briefs(cfg)
	if a.sample:
		briefs = trial_order(briefs)[:a.sample]
	out = pathlib.Path(a.out) / cfg["name"] / f"batch{a.batch}"
	out.mkdir(parents=True, exist_ok=True)
	log, sent = out / "pages.jsonl", out / "api_batches.jsonl"
	done = {json.loads(l)["id"] for l in log.open()} if log.exists() else set()

	load_key()
	import anthropic  # imported here so the helpers above work without the SDK
	client = anthropic.Anthropic()
	pending = [json.loads(l) for l in sent.open()] if sent.exists() else []
	pending = [p for p in pending if not p.get("collected")]
	if not pending:
		todo = [b for b in briefs if b["id"] not in done]
		print(f"{cfg['name']} batch {a.batch}: {len(briefs)} briefs{f' (trial stage {a.sample})' if a.sample else ''}, {len(todo)} to generate -> {out}")
		if not todo:
			return
		print(f"estimated cost: about ${estimate(rows_in(log), len(todo)):.2f} at batch prices")
		if not a.yes and input(f"send {len(todo)} requests? [y/N] ").strip().lower() != "y":
			print("nothing sent")
			return
		job = client.messages.batches.create(requests=requests_for(cfg, todo, a.batch))
		pending = [{"api_batch": job.id, "ids": [b["id"] for b in todo]}]
		with sent.open("a") as f:
			f.write(json.dumps(pending[0]) + "\n")
		print(f"sent {len(todo)} requests as {job.id}")

	for p in pending:
		while (job := client.messages.batches.retrieve(p["api_batch"])).processing_status != "ended":
			c = job.request_counts
			print(f"{p['api_batch']}: {c.succeeded} done, {c.processing} processing", flush=True)
			time.sleep(POLL_SECONDS)
		retry = []
		with log.open("a") as f:
			for result in client.messages.batches.results(p["api_batch"]):
				rec = record(result, p["api_batch"])
				if rec is None or rec["id"] in done:
					retry += [] if rec else [f"{result.custom_id} ({result.result.type})"]
					continue
				(out / f"{rec['id']}.html").write_text(extract_html(rec["reply"]))
				f.write(json.dumps(rec) + "\n")
				done.add(rec["id"])
		lines = [json.loads(l) for l in sent.open()]
		sent.write_text("".join(json.dumps(dict(l, collected=True) if l["api_batch"] == p["api_batch"] else l) + "\n" for l in lines))
		if retry:
			print(f"not written, run again to retry: {', '.join(retry)}")
	rows = [json.loads(l) for l in log.open()]
	print(f"done: {len(rows)} pages in {out.name}, {sum(r['finish_reason'] == 'length' for r in rows)} cut off at max_tokens, "
		f"{sum(r['tokens'] for r in rows):,} output and {sum(r['input_tokens'] for r in rows):,} input tokens in all")


if __name__ == "__main__":
	main()
