"""Write the page briefs with Claude Opus 5.5 through the Message Batches API: one separate request per page,
so no brief can pick up wording from another (the v3 agents each wrote about 24 briefs in one session and
left a per-session house style; see handcheck/README.md).

Usage, from the repo root (needs ANTHROPIC_API_KEY in .env; the prompts come from `agent_briefs prompts`):
	python -m src.api_briefs --dir data/brief_prompts_api [--only 1,2] [--yes]
	python -m src.agent_briefs import --config configs/briefs_llama.yaml --input data/pages.jsonl \
		--dir data/brief_prompts_api --out briefs/design2code_v4.jsonl --model "claude-opus-5-5 (Message Batches API)"

Each run sends every page that has no clean reply yet, as one batch, and writes the replies to
DIR/raw/roundNN.jsonl ({"n", "reply"}), the format agent_briefs import reads. A page is tried at most
MAX_TRIES times, like write_briefs.py's first try plus three seed retries. The model runs with the API
defaults; structured outputs make every reply valid JSON for the page schema. Batches sent are recorded in
DIR/api_batches.jsonl, so a run that stops resumes the same batch instead of paying twice."""
import argparse, collections, json, pathlib, time
import yaml
from src.agent_briefs import choose
from src.generate_claude import load_key
from src.write_briefs import PAGE_SCHEMA, layout_regex

MODEL, MAX_TOKENS, MAX_TRIES, POLL_SECONDS = "claude-opus-5-5", 16000, 4, 60
PRICE_IN, PRICE_OUT = 2.00, 10.00  # Opus 5.5 batch prices, dollars per million tokens (half of $4 / $20)


def schema():
	"""PAGE_SCHEMA as structured outputs need it: no fields beyond the six."""
	return dict(PAGE_SCHEMA, additionalProperties=False)


def request(n, prompt):
	return {"custom_id": str(n), "params": {"model": MODEL, "max_tokens": MAX_TOKENS, "messages": [{"role": "user", "content": prompt}],
		"output_config": {"format": {"type": "json_schema", "schema": schema()}}}}


def reply_of(result):
	"""The parsed brief from a batch result, or None when it errored, was cut off, or refused."""
	if result.result.type != "succeeded" or result.result.message.stop_reason != "end_turn":
		return None
	text = next((b.text for b in result.result.message.content if b.type == "text"), "")
	try:
		return json.loads(text)
	except json.JSONDecodeError:
		return None


def to_send(d, rows, rx, only):
	"""Pages with no clean reply yet and fewer than MAX_TRIES tries."""
	replies, tries = collections.defaultdict(list), collections.Counter()
	for f in sorted((d / "raw").glob("*.jsonl")):
		for line in f.open():
			o = json.loads(line)
			replies[o["n"]].append(o["reply"])
	for line in (d / "api_batches.jsonl").open() if (d / "api_batches.jsonl").exists() else []:
		tries.update(json.loads(line)["ns"])
	ns = only or range(1, len(rows) + 1)
	ok = lambda n: (got := choose(replies[n], rx, rows[n - 1]["source"])) and got[2] in ("clean", "retried")
	return [n for n in ns if not ok(n) and tries[n] < MAX_TRIES]


def main():
	ap = argparse.ArgumentParser()
	ap.add_argument("--dir", required=True, help="where raw replies and the batch record go")
	ap.add_argument("--prompts", default="data/brief_prompts", help="the filled-in N.txt prompts")
	ap.add_argument("--input", default="data/pages.jsonl")
	ap.add_argument("--config", default="configs/briefs_llama.yaml", help="for the banned-word list")
	ap.add_argument("--only", help="comma-separated page numbers, for a test")
	ap.add_argument("--yes", action="store_true")
	a = ap.parse_args()
	d = pathlib.Path(a.dir)
	(d / "raw").mkdir(parents=True, exist_ok=True)
	sent = d / "api_batches.jsonl"
	rows = [json.loads(l) for l in open(a.input)]
	rx = layout_regex(yaml.safe_load(open(a.config))["layout_words"])
	load_key()
	import anthropic
	client = anthropic.Anthropic()

	pending = [json.loads(l) for l in sent.open()] if sent.exists() else []
	pending = [p for p in pending if not p.get("collected")]
	if not pending:
		ns = to_send(d, rows, rx, [int(x) for x in a.only.split(",")] if a.only else None)
		print(f"{len(ns)} pages to send")
		if not ns:
			return
		# about 1,700 input and 1,500 output tokens a brief (thinking included), from the trial briefs' size
		print(f"estimated cost: about ${len(ns) * (1700 * PRICE_IN + 1500 * PRICE_OUT) / 1e6:.2f} at batch prices")
		if not a.yes and input(f"send {len(ns)} requests? [y/N] ").strip().lower() != "y":
			print("nothing sent")
			return
		job = client.messages.batches.create(requests=[request(n, (pathlib.Path(a.prompts) / f"{n}.txt").read_text()) for n in ns])
		rnd = len(list((d / "raw").glob("round*.jsonl"))) + 1
		pending = [{"api_batch": job.id, "round": rnd, "ns": ns}]
		with sent.open("a") as f:
			f.write(json.dumps(pending[0]) + "\n")
		print(f"sent {len(ns)} requests as {job.id}")

	for p in pending:
		while (job := client.messages.batches.retrieve(p["api_batch"])).processing_status != "ended":
			print(f"{p['api_batch']}: {job.request_counts.succeeded} done, {job.request_counts.processing} processing", flush=True)
			time.sleep(POLL_SECONDS)
		got, failed, tin, tout = 0, [], 0, 0
		with (d / "raw" / f"round{p['round']:02d}.jsonl").open("a") as f:
			for result in client.messages.batches.results(p["api_batch"]):
				if result.result.type == "succeeded":
					tin += result.result.message.usage.input_tokens
					tout += result.result.message.usage.output_tokens
				reply = reply_of(result)
				if reply is None:
					failed.append(result.custom_id)
					continue
				f.write(json.dumps({"n": int(result.custom_id), "reply": reply}) + "\n")
				got += 1
		lines = [json.loads(l) for l in sent.open()]
		sent.write_text("".join(json.dumps(dict(l, collected=True) if l["api_batch"] == p["api_batch"] else l) + "\n" for l in lines))
		print(f"round {p['round']}: {got} replies, {len(failed)} failed {failed[:10]}, cost about ${(tin * PRICE_IN + tout * PRICE_OUT) / 1e6:.2f}")
	left = to_send(d, rows, rx, None)
	print(f"{len(left)} pages still need a clean reply{': run again to retry them' if left else ''}")


if __name__ == "__main__":
	main()
