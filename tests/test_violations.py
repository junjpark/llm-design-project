"""Self-check for src/violations.py. Run from the repo root: python -m tests.test_violations"""
import csv, json, pathlib, tempfile, types
from src.violations import check, jsonl, loads_of, merge, retry

page = lambda head, body="<p>hi</p>": f"<!DOCTYPE html><html><head>{head}</head><body>{body}</body></html>"
kinds = lambda head, body="<p>hi</p>": [(l["kind"], l["url"]) for l in loads_of(page(head, body))]

GF = "https://fonts.googleapis.com/css2?family=Inter:wght@400;700&display=swap"
assert kinds(f'<link rel="preconnect" href="https://fonts.gstatic.com"><link href="{GF}" rel="stylesheet">') == []  # font CSS is allowed
assert kinds(f"<style>@import url('{GF}'); body{{margin:0}}</style>") == []
assert kinds('<link rel="stylesheet" href="https://use.typekit.net/abc1def.css">') == []
assert kinds(f'<script src="{GF}"></script>') == [("script-src", GF)]  # a font service never allows a script
assert kinds('<link rel="stylesheet" href="https://fonts.googleapis.com/icon?family=Material+Icons">') == [
	("link-stylesheet", "https://fonts.googleapis.com/icon?family=Material+Icons")]  # right host, wrong path
bad = {
	"tailwind": ('<script src="https://cdn.tailwindcss.com"></script>', [("script-src", "https://cdn.tailwindcss.com")]),
	"bootstrap": ('<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css">',
		[("link-stylesheet", "https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css")]),
	"fontawesome": ('<script src="https://kit.fontawesome.com/abc123.js" crossorigin="anonymous"></script>',
		[("script-src", "https://kit.fontawesome.com/abc123.js")]),
	"import": ('<style>@import url("https://example.com/reset.css");</style>', [("@import", "https://example.com/reset.css")]),
	"import attr": ('', [("@import", "a.css")]),
	"relative": ('<link rel="stylesheet" href="style.css">', [("link-stylesheet", "style.css")]),
}
for name, (head, want) in bad.items():
	body = '<div style="@import \'a.css\'">x</div>' if name == "import attr" else "<p>hi</p>"
	assert kinds(head, body) == want, (name, kinds(head, body))
assert kinds('<style>/* @import "x.css"; */ body{margin:0}</style><img src="rick.jpg"><link rel="icon" href="f.ico">',
	'<img src="rick.jpg"><div style="background:url(rick.jpg)">') == []  # comments, images, and icons are not loads

with tempfile.TemporaryDirectory() as t:
	t = pathlib.Path(t)
	out = t / "outputs"
	d = out / "m" / "batch1"
	d.mkdir(parents=True)
	(d / "1.html").write_text(page(f'<link rel="stylesheet" href="{GF}"><style>p{{color:red}}</style>', '<img src="rick.jpg">'))
	(d / "2.html").write_text(page('<script src="https://cdn.tailwindcss.com"></script>'))
	(d / "3.html").write_text(page('<link rel="stylesheet" href="style.css">'))
	(d / "4.html").write_text(page("<style>body{margin:0}</style>"))
	check(types.SimpleNamespace(pages=d))
	rows = jsonl(d / "violations.jsonl")
	assert [(r["id"], r["ok"]) for r in rows] == [("1", True), ("2", False), ("3", False), ("4", True)]
	assert rows[1]["loads"] == [{"kind": "script-src", "url": "https://cdn.tailwindcss.com"}]

	audit = t / "audit.csv"
	audit.write_text("n,id,in_part0,evidence\n1,1,y,a\n2,2,y,b\n3,3,y,c\n4,4,y,d\n5,5,n,e\n")
	cfg = t / "m_v5.yaml"
	cfg.write_text(f"# v5\nname: m_v5\nmodel: some/model\nbriefs: b.jsonl\naudit: {audit}   # only y\nprompt_template: p.txt\n")
	vcfg = t / "v_v5.yaml"  # a vLLM config: its retry files are for Colab
	vcfg.write_text(cfg.read_text().replace("m_v5", "v_v5"))
	d2 = out / "m" / "batch2"
	d2.mkdir()
	(d2 / "violations.jsonl").write_text(json.dumps({"id": "4", "ok": False, "loads": []}) + "\n")
	retry(types.SimpleNamespace(pages=d, config=vcfg))
	retry(types.SimpleNamespace(pages=d2, config=vcfg))
	c = d / "colab_retry"
	assert sorted(p.name for p in c.iterdir()) == ["v_v5_b1_retry.yaml", "v_v5_b1_retry_audit.csv"]  # batch 2 wrote beside batch 1, not here
	assert sorted(p.name for p in (d2 / "colab_retry").iterdir()) == ["v_v5_b2_retry.yaml", "v_v5_b2_retry_audit.csv"]
	assert not (d / "retry.yaml").exists() and not (d / "retry_audit.csv").exists()
	drive = "audit: /content/drive/MyDrive/llm-design/colab_retry/v_v5_b%d_retry_audit.csv\n"
	text = (c / "v_v5_b1_retry.yaml").read_text()
	assert "name: v_v5_retry\n" in text and drive % 1 in text and "model: some/model" in text and "# v5" in text
	assert drive % 2 in (d2 / "colab_retry" / "v_v5_b2_retry.yaml").read_text()
	got = list(csv.DictReader(open(c / "v_v5_b1_retry_audit.csv")))
	assert [(r["id"], r["in_part0"]) for r in got] == [("1", "n"), ("2", "y"), ("3", "y"), ("4", "n"), ("5", "n")]
	assert [r["in_part0"] for r in csv.DictReader(open(d2 / "colab_retry" / "v_v5_b2_retry_audit.csv"))] == ["n", "n", "n", "y", "n"]

	scfg = t / "s_v5.yaml"  # a Claude config runs locally: unchanged
	scfg.write_text(cfg.read_text().replace("model: some/model", "model: claude-x").replace("m_v5", "s_v5"))
	retry(types.SimpleNamespace(pages=d, config=scfg))
	got = list(csv.DictReader(open(d / "retry_audit.csv")))
	assert [(r["id"], r["in_part0"]) for r in got] == [("1", "n"), ("2", "y"), ("3", "y"), ("4", "n"), ("5", "n")]
	assert got[1]["evidence"] == "b"  # the other columns are copied
	text = (d / "retry.yaml").read_text()
	assert "name: s_v5_retry\n" in text and f"audit: {d / 'retry_audit.csv'}\n" in text and "model: claude-x" in text and "# v5" in text

	r = out / "m_v5_retry" / "batch11"  # the retry folder: page 2 comes back clean, page 3 fails again
	r.mkdir(parents=True)
	(r / "2.html").write_text(page("<style>body{margin:0}</style>"))
	(r / "3.html").write_text(page('<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap@5/dist/css/bootstrap.min.css">'))
	check(types.SimpleNamespace(pages=r))
	merge(types.SimpleNamespace(pages=d, retry=r))
	assert {x["id"]: x["source"] for x in jsonl(d / "final.jsonl")} == {"1": "original", "2": "retry", "3": "broken", "4": "original"}
	assert sorted(p.name for p in d.glob("*.html")) == ["1.html", "2.html", "3.html", "4.html"]  # no page copied or overwritten
print("all checks passed")
