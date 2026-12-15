"""Violation check for the v5 pages (STYLE_METHODS.md, "Violation check"): which pages load something they may not.

Usage:
	python -m src.violations check --pages DIR
	python -m src.violations retry --pages DIR --config configs/X_v5.yaml
	python -m src.violations merge --pages DIR --retry RETRYDIR

The v5 prompt lets a model use any font, and a page may load a CSS framework or an icon kit instead. Those pages
break the self-contained rule, so each is generated again once, and counts as broken if it fails again.

check   writes DIR/violations.jsonl, one line per <id>.html: id, ok, loads (list of {kind, url}). kind is
        link-stylesheet (<link rel=stylesheet>), @import (in a <style> element or a style attribute), or
        script-src (<script src>). A stylesheet link or @import whose host and path are in FONT_CSS (a font service
        whose CSS holds only @font-face rules) is allowed and not listed. Every other load is listed, relative and
        local URLs too: the page must be self-contained. Images are not checked (rick.jpg is the renderer's job).
        Prints the page counts and the loads by kind and by host. Standard library only, no network.
retry   for the flagged ids, writes an audit CSV (the config's audit with in_part0 = y only for them) and a yaml (the
        config with name <name>_retry and that audit). DIR must be named batch<N>; the retry batch is 10 + N, so
        every page gets a new seed (seed_for), and lands in OUT/<name>_retry/batch<10+N>. Run check on that folder too.
        Claude config (src.generate_claude, runs locally): DIR/retry_audit.csv and DIR/retry.yaml, then prints the command.
        vLLM config (src.generate, Colab only): DIR/colab_retry/<name>_b<N>_retry_audit.csv and <name>_b<N>_retry.yaml, with audit set
        to the Drive path DRIVE/colab_retry/<name>_b<N>_retry_audit.csv. Prints the steps: upload both files to
        MyDrive/llm-design/colab_retry/, run the notebook command, download the retry folder into data/outputs.
merge   writes DIR/final.jsonl, per id: source "original" if the original page is ok, "retry" if the retry page is
        ok, else "broken". Reads the violations.jsonl of both folders. Copies and overwrites no page."""
import argparse, csv, collections, fnmatch, json, pathlib, re
from html.parser import HTMLParser
from urllib.parse import urlparse

FONT_CSS = {  # host: allowed paths (fnmatch). The CSS these serve holds only @font-face rules.
	"fonts.googleapis.com": ["/css", "/css2"],
	"fonts.bunny.net": ["/css"],
	"use.typekit.net": ["/*.css"],
	"api.fontshare.com": ["/v2/css"],
	"fonts.cdnfonts.com": ["/css"],
}
DRIVE = "/content/drive/MyDrive/llm-design"  # the Colab notebooks' OUT is DRIVE/outputs
IMPORT = re.compile(r"@import\s+(?:url\(\s*)?(?:\"([^\"]*)\"|'([^']*)'|([^\"')\s;]+))", re.I)  # a quoted URL may hold ;


def allowed_font_css(url):
	u = urlparse(url.strip())
	if u.scheme not in ("http", "https", ""):
		return False
	return any(fnmatch.fnmatchcase(u.path, p) for p in FONT_CSS.get(u.hostname or "", []))  # no host (relative URL): never allowed


def imports(css):
	return IMPORT.findall(re.sub(r"/\*.*?\*/", "", css, flags=re.S))


class Loads(HTMLParser):
	def __init__(self):
		super().__init__()
		self.loads, self.in_style = [], False

	def add_css(self, css):
		self.loads += [{"kind": "@import", "url": "".join(m).strip()} for m in imports(css)]

	def handle_starttag(self, tag, attrs):
		a = dict(attrs)
		if tag == "link" and "stylesheet" in (a.get("rel") or "").lower().split() and a.get("href"):
			self.loads.append({"kind": "link-stylesheet", "url": a["href"].strip()})
		elif tag == "script" and a.get("src"):
			self.loads.append({"kind": "script-src", "url": a["src"].strip()})
		elif tag == "style":
			self.in_style = True
		if a.get("style"):
			self.add_css(a["style"])

	def handle_endtag(self, tag):
		if tag == "style":
			self.in_style = False

	def handle_data(self, data):
		if self.in_style:
			self.add_css(data)


def loads_of(html):
	"""The loads in a page that are not allowed font CSS."""
	p = Loads()
	p.feed(html)
	p.close()
	return [l for l in p.loads if l["kind"] == "script-src" or not allowed_font_css(l["url"])]


def jsonl(path):
	return [json.loads(l) for l in open(path)]


def check(a):
	pages = pathlib.Path(a.pages)
	rows = []
	for f in sorted(pages.glob("*.html")):
		loads = loads_of(f.read_text(errors="replace"))
		rows.append({"id": f.stem, "ok": not loads, "loads": loads})
	(pages / "violations.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
	flagged = [r for r in rows if not r["ok"]]
	hosts = lambda r: urlparse(r["url"]).hostname or "(local)"
	print(f"pages {len(rows)}, ok {len(rows) - len(flagged)}, flagged {len(flagged)}")
	for name, key in (("kind", lambda l: l["kind"]), ("host", hosts)):
		print(f"loads by {name}:", dict(collections.Counter(key(l) for r in flagged for l in r["loads"]).most_common()))


def retry(a):
	pages = pathlib.Path(a.pages)
	n = re.fullmatch(r"batch(\d+)", pages.resolve().name)
	assert n, f"{pages} is not named batch<N>"
	batch = int(n[1])
	text = pathlib.Path(a.config).read_text()
	name = re.search(r"^name:\s*(\S+)", text, re.M)[1]
	flagged = {r["id"] for r in jsonl(pages / "violations.jsonl") if not r["ok"]}
	with open(re.search(r"^audit:\s*(\S+)", text, re.M)[1], newline="") as f:
		reader = csv.DictReader(f)
		rows = list(reader)
	assert flagged <= {r["id"] for r in rows if r["in_part0"] == "y"}, "a flagged id is not in the audit's Part 0 pages"
	for r in rows:
		r["in_part0"] = "y" if r["id"] in flagged else "n"
	module = "src.generate_claude" if re.search(r"^model:\s*claude", text, re.M) else "src.generate"
	colab = module == "src.generate"  # vLLM configs only run in Colab, which cannot see data/
	dest = pages / "colab_retry" if colab else pages
	dest.mkdir(exist_ok=True)
	stem = f"{name}_b{batch}_retry" if colab else "retry"  # the name keeps configs apart in the one Drive folder
	audit, yaml = dest / f"{stem}_audit.csv", dest / f"{stem}.yaml"
	with open(audit, "w", newline="") as f:
		w = csv.DictWriter(f, reader.fieldnames)
		w.writeheader()
		w.writerows(rows)
	text = re.sub(r"^name:.*", f"name: {name}_retry", text, flags=re.M)
	text = re.sub(r"^audit:.*", f"audit: {DRIVE + '/colab_retry/' + audit.name if colab else audit}", text, flags=re.M)
	yaml.write_text(text)
	out = pages.resolve().parent.parent
	new = f"{name}_retry/batch{10 + batch}"
	print(f"{len(flagged)} flagged pages; wrote {audit} and {yaml}.")
	if not colab:
		print(f"Run, then check the new folder ({out / new}):")
		print(f"python -m {module} --config {yaml} --batch {10 + batch} --out {out}")
		return
	print("1. Upload those two files (unzipped) directly into MyDrive/llm-design/colab_retry/")
	print("2. In the notebook, after cells 1-6, run:")
	print(f"!python -m src.generate --config {DRIVE}/colab_retry/{yaml.name} --batch {10 + batch} --out $OUT")
	print(f"3. Download outputs/{new} into data/outputs/{new}, then run check on it.")


def merge(a):
	pages, retry_dir = pathlib.Path(a.pages), pathlib.Path(a.retry)
	again = {r["id"]: r["ok"] for r in jsonl(retry_dir / "violations.jsonl")}
	rows = [{"id": r["id"], "source": "original" if r["ok"] else "retry" if again.get(r["id"]) else "broken"}
		for r in jsonl(pages / "violations.jsonl")]
	(pages / "final.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
	print(dict(collections.Counter(r["source"] for r in rows)))


def main():
	ap = argparse.ArgumentParser()
	sub = ap.add_subparsers(dest="cmd", required=True)
	for name, fn in (("check", check), ("retry", retry), ("merge", merge)):
		p = sub.add_parser(name)
		p.set_defaults(fn=fn)
		p.add_argument("--pages", required=True, help="folder of <id>.html files (batch<N>)")
		if name == "retry":
			p.add_argument("--config", required=True)
		if name == "merge":
			p.add_argument("--retry", required=True, help="folder of the retry pages, already checked")
	a = ap.parse_args()
	a.fn(a)


if __name__ == "__main__":
	main()
