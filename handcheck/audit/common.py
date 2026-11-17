"""Paths shared by the audit scripts. Run every script from the repo root.
Set AUDIT=v1, v2, or v3 for the earlier brief sets or AUDIT=trial for the blind writer trial (AUDIT=trial3 for its first, three-writer round); the default is v4 (Opus 5.5 through the API, one request per page)."""
import json, os, re
VERSION = os.environ.get("AUDIT", "v4")
BRIEFS = {"v1": "briefs/design2code.jsonl", "v2": "briefs/design2code_v2.jsonl", "v3": "briefs/design2code_v3.jsonl", "v4": "briefs/design2code_v4.jsonl", "trial": "handcheck/audit/trial_blind.jsonl", "trial3": "handcheck/audit/trial3_blind.jsonl"}[VERSION]
CSV = {"v1": "briefs/design2code_audit.csv", "v2": "briefs/design2code_v2_audit.csv", "v3": "briefs/design2code_v3_audit.csv", "v4": "briefs/design2code_v4_audit.csv", "trial": "handcheck/audit/trial_audit.csv", "trial3": "handcheck/audit/trial3_audit.csv"}[VERSION]
DIR = "handcheck/audit/"
RATER = [DIR + f"{VERSION}_rater{i}.jsonl" for i in (1, 2)]
KEY = DIR + f"{VERSION}_key.json"
VERDICTS = DIR + f"{VERSION}_verdicts.txt"
K = ("made_up", "missing", "leak", "wrong_purpose")
rows = [json.loads(l) for l in open(BRIEFS)]
norm = lambda s: re.sub(r"\s+", " ", s).strip().lower()

def raters():
	return [{o["n"]: o for o in map(json.loads, open(p))} for p in RATER]

def described(r):
	"""Everything the brief writer produced, as one string (v1 briefs have no page_type, main_item, or links)."""
	return " | ".join([r.get("page_type", ""), r["purpose"], r.get("main_item", ""), " | ".join(r["content"]), " | ".join(r.get("links", [])), r["brief"]])

def show(n, limit=None):
	r = rows[n - 1]
	src = r["source"] if limit is None else r["source"][:limit]
	out = [f"===== n={n} id={r['id']}", "PAGE TEXT:\n" + src]
	if "page_type" in r: out += [f"PAGE TYPE: {r['page_type']}"]
	out += [f"PURPOSE: {r['purpose']}"]
	if "main_item" in r: out += [f"MAIN ITEM: {r['main_item']}"]
	out += [f"CONTENT: {' | '.join(r['content'])}"]
	if "links" in r: out += [f"LINKS: {' | '.join(r['links'])}"]
	out += [f"BRIEF: {r['brief']}"]
	return "\n".join(out)
