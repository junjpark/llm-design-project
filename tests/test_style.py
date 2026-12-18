"""Self-check for src/style.py. Run from the repo root: python -m tests.test_style
Pure helpers first (colors, fonts, vectors, files), then small inline pages in Chromium: the rick.jpg mask,
repeatability, selectors, reduced motion, section failures and the track files."""
import contextlib, csv, io, pathlib, shutil, tempfile, time
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
from src import style
from src.render import PLACEHOLDER, render

# ---- pure helpers ----
lab = style.srgb_to_lab(np.array([[255, 255, 255], [0, 0, 0], [255, 0, 0]], dtype=np.uint8))
assert np.allclose(lab[0], [100, 0, 0], atol=0.02) and np.allclose(lab[1], 0, atol=1e-6)
assert np.allclose(lab[2], [53.24, 80.09, 67.20], atol=0.05), lab[2]

for raw, want in [('"Open Sans", sans-serif', "opensans"), ("-apple-system, BlinkMacSystemFont", "systemui"), ("BlinkMacSystemFont", "systemui"),
		("system-ui", "systemui"), ("Times", "none"), ("monospace", "none"), ("'Helvetica-Neue', Arial", "helveticaneue"),
		('"Font Awesome 5 Free"', None), ("'Material Icons'", None), ("Glyphicons Halflings", None), ("Roboto, sans-serif", "roboto"),
		('"Arial, sans-serif"', "arial"), ("'Roboto, Arial', serif", "roboto")]:
	assert style.family(raw) == want, (raw, style.family(raw), want)

b = style.block([3, 1, 0])
assert abs(np.linalg.norm(b) - 1) < 1e-12 and np.allclose(b, np.sqrt([0.75, 0.25, 0]))
j = style.join(style.block([1, 1]), style.block([1, 0, 0]), style.block([2, 1, 1]))
assert abs(np.linalg.norm(j) - 1) < 1e-12 and len(j) == 8
try:
	style.block([0, 0]); raise SystemExit("an empty block was accepted")
except AssertionError:
	pass

grid = np.array([[r, g, bl] for r in range(0, 256, 15) for g in range(0, 256, 15) for bl in range(0, 256, 15)])
bins = style.color_bins(["#%02x%02x%02x" % tuple(c) for c in grid])
assert bins.min() == 0 and bins.max() == style.COLOR_BINS - 1 and len(set(bins)) == style.COLOR_BINS, (bins.min(), bins.max(), len(set(bins)))
assert style.color_bins(["#000000", "#808080", "#ffffff"]).tolist() == [0, 2, 4]  # grays split by lightness only
none = style.role_block({})
assert none[-1] == 1 and none[:-1].sum() == 0 and len(none) == style.COLOR_BINS + 1
assert style.role_block({"#ff0000": 3, "#0000ff": 1})[-1] == 0

# color_quantiles: two equal halves, black and white, give two flat plateaus along every direction
A = Image.new("RGB", (40, 40), "black"); A.paste((255, 255, 255), (0, 20, 40, 40))
q, share, prev = style.color_quantiles(A, A, [], [])
q = np.array(q).reshape(style.N_DIRS, style.N_LEVELS)
half = style.N_LEVELS // 2
assert share == 0 and prev.size == (20, 20)
for d, row in zip(style.directions(), q):
	assert len(set(row[:half])) == 1 and len(set(row[half:])) == 1
	assert sorted([row[0], row[-1]]) == sorted([0.0, round(100 * d[0], 1)]), (row[0], row[-1])
# a pixel that changed inside a swapped box is dropped, one that changed outside it stays, a frame box drops everything in it
B = A.copy(); B.paste((9, 9, 9), (0, 0, 10, 10)); B.paste((9, 9, 9), (30, 30, 40, 40))
q, share, prev = style.color_quantiles(A, B, [(0, 0, 20, 20)], [])
assert share == 100 / 1600 and prev.getpixel((2, 2)) == (255, 0, 255) and prev.getpixel((16, 16)) == (255, 255, 255)
q, share, prev = style.color_quantiles(A, A, [], [(0, 0, 40, 40)])
assert q is None and share == 1
q, share, prev = style.color_quantiles(A, A, [], [(0, 0, 40, 20)])
assert share == 0.5 and np.allclose(style.color_vector({"color": q}) * np.sqrt(2048), q)

# vectors from hand-made records
RUN = {"family": '"Open Sans", sans-serif', "size": 16.0, "weight": 400, "italic": False, "upper": False, "ls": 0.0, "lh": 1.5, "smallcaps": False,
	"stretch": 100, "underline": False, "align": "left", "link": False, "color": "#000000", "bg": "#ffffff", "area": 100.0}
BOXES = {"area": 1000.0, "radius": {"0": 900.0, "6": 100.0}, "box_shadow": 100.0, "text_shadow": 0.0, "gradient": 0.0, "border": 50.0, "fill": 500.0, "band_px": 200.0}
COLORS = {"background": {"#ffffff": 800.0, "#336699": 200.0}, "border": {}, "gradient": {}, "button": {"#336699": 50.0}}
REC = {"id": "1", "error": None, "errors": {}, "height": 1000, "masked": 0.0, "color": [1.0] * 2048, "runs": [RUN, {**RUN, "family": "FontAwesome"}, {**RUN, "link": True, "color": "#0000ee"}],
	"boxes": BOXES, "colors": COLORS, "interaction": {"hover": True, "focus": False, "motion": False, "media": False, "vars": False, "grid": False}}
unit = lambda v: abs(np.linalg.norm(v) - 1) < 1e-9
tags, mds = {"opensans": np.array([60.0, 40.0, 0.0])}, {"opensans": np.array([30.0, 70.0])}   # 3 shape tags, 2 moods
tv = lambda rec, unknown=frozenset(): style.typography_vector(rec, tags, mds, unknown)
assert unit(tv(REC)) and len(tv(REC)) == 4 + 3 + 34
assert tv({**REC, "runs": [{**RUN, "family": "FontAwesome"}]}) is None  # icon fonts are dropped
assert tv({**REC, "runs": None}) is None
assert unit(tv({**REC, "runs": [{**RUN, "family": "Times", "lh": "normal"}]}))
roles = style.color_roles_vector(REC)
assert unit(roles) and len(roles) == 5 * (style.COLOR_BINS + 1) + len(style.CONTRAST_EDGES) + 2
assert not np.allclose(roles, style.color_roles_vector({**REC, "runs": [{**RUN, "color": "#ffffff"}]}))  # white on white is low contrast: a different block
assert style.color_roles_vector({**REC, "colors": None}) is None and style.color_vector({**REC, "color": None}) is None
assert unit(style.interaction_vector(REC)) and len(style.interaction_vector(REC)) == 8
assert style.interaction_vector({**REC, "interaction": {**REC["interaction"], "hover": False}})[0] == 0
assert unit(style.decoration_vector(REC)) and len(style.decoration_vector(REC)) == 4 + 5 * 2 + 2
assert style.decoration_vector({**REC, "boxes": {**BOXES, "area": 0.0}}) is None and style.decoration_vector({**REC, "boxes": None}) is None

# font_tags: plain rows win over axis rows, axis-only families are averaged, dropped groups (Expressive too) vanish, extras override, bad rows raise
with tempfile.TemporaryDirectory() as d:
	f1, f2 = pathlib.Path(d) / "a.csv", pathlib.Path(d) / "b.csv"
	f1.write_text("""Open Sans,,/Sans/Humanist,80
Open Sans,,/Serif/Old,20
Open Sans,,/Expressive/Calm,60
Open Sans,,/Quality/Fully Hinted,99
Open Sans,wght@400,/Serif/Old,90
Roboto,,/Serif/Old,50
Arial,,/Expressive/Loud,1
"Axis Only",wght@400,/Serif/Old,40
"Axis Only","ROND,wght@0,400",/Serif/Old,20
"Axis Only",wght@400,/Sans/Humanist,10
Hinted Only,,/Quality/Fully Hinted,50
""")
	f2.write_text("Roboto,,/Theme/Techno,70\n")
	old = style.TAG_FILES
	style.TAG_FILES = [f1, pathlib.Path(d) / "missing.csv"]
	try:
		t = style.font_tags()
		assert sorted(t) == ["axisonly", "opensans", "roboto"], sorted(t)  # a family with no kept tag (Arial: Expressive only) is left out
		# tag order: /Sans/Humanist, /Serif/Old (the Expressive and Quality tags are not in it)
		assert t["opensans"].tolist() == [80, 20] and t["roboto"].tolist() == [0, 50] and t["axisonly"].tolist() == [5, 30], t
		style.TAG_FILES = [f1, f2]  # the extras file replaces Roboto's whole row set and adds a tag
		t = style.font_tags()
		assert t["roboto"].tolist() == [0, 0, 70] and t["opensans"].tolist() == [80, 20, 0] and len(t["axisonly"]) == 3, t
		f2.write_text("Zero,,/Sans/Humanist,0\n")
		assert "zero" not in style.font_tags()  # all-zero shape scores count as lacking
		for bad in ("Roboto,,/Sans/Humanist\n", "Roboto,,/Sans/Humanist,high\n", "Roboto,,/Sans/Humanist,5,6\n", "\n"):
			f2.write_text("Roboto,,/Sans/Humanist,5\n" + bad)
			try:
				style.font_tags(); raise SystemExit(f"a bad row was accepted: {bad!r}")
			except ValueError as e:
				assert f"{f2}:2" in str(e), e
	finally:
		style.TAG_FILES = old

# the real file: every row parses, 1,950 families (no two share a normalized name), the vector spans the kept shape tags
rows = list(csv.reader(open("configs/font_tags.csv", newline="")))
kept = [r for r in rows if r[2].strip("/").split("/")[0] in style.SHAPE_GROUPS]
assert len({style.norm_family(r[0]) for r in rows}) == len({r[0] for r in rows}) == 1950
t = style.read_tags(pathlib.Path("configs/font_tags.csv"))  # this file alone; the extras file adds arial, georgia, ...
# families with no kept tag at all (only Quality, Expressive, ...) get no vector, so write_vectors reports them as missing
assert len(t) == len({style.norm_family(r[0]) for r in kept}) == 1815, len(t)  # 135 of the 1,950 have only Expressive or Quality tags
assert {len(v) for v in style.font_tags().values()} == {len({r[2] for r in kept})}
assert {"opensans", "roboto", "playfairdisplay"} <= set(t) and not {"arial", "georgia"} & set(t)

# the extras file (164 twins, then 5 from the full v5 run, then 30 from Study 3): every family in the sources table is tagged, every non-judgment twin is a Google family in font_tags.csv
ft = style.font_tags()
src = list(csv.DictReader(open("configs/font_tags_extra_sources.csv", newline="")))
# three twins' rows are Expressive only, so their shape (and mood) comes from the raters (font_shape_extra.csv) once merged
assert len(src) == 199 and {style.norm_family(r["family"]) for r in src} - set(ft) <= {"arial", "fritzquad", "albertusextrabold", "sairastencilone", "copperplategothiclight", "papyrus", "luminari", "erasdemibolditalic"}
assert all(style.norm_family(r["twin"]) in {style.norm_family(x[0]) for x in rows} for r in src if r["method"] != "judgment")  # (Arimo, Marcellus have no shape tag)

# name cleaning, extra icon fonts, unknown families
tg = {"opensans": np.array([60.0, 40.0, 0.0])}
c = lambda f, t=tg: style.clean_family(f, t)
assert c("open_sansbold") == "opensans" and c("open_sans") == "opensans" and c("opensans") == "opensans"
assert c("proximanovabold") == "proximanovabold" and c("arialblack") == "arialblack"  # untagged stripped keys are not used
assert c("avenirltstd85heavy", {"avenir": tg["opensans"]}) == "avenir" and c("avenirnextltw01regular", {"avenirnext": tg["opensans"]}) == "avenirnext"
assert c("proximanovabold", {"proximanovabold": tg["opensans"]}) == "proximanovabold"  # a key that has tags is kept
assert c("opensanscondensed") == "opensanscondensed" and c("dincondensed") == "dincondensed" and c("regular") == "regular"
assert c("timesnewroman") == "timesnewroman" and c("none") == "none" and c(None) is None
assert tv({**REC, "runs": [{**RUN, "family": "open_sansbold"}]}) is not None  # no KeyError: cleaned to opensans
for icon in ("Socicon", "Socialico", "picto"):
	assert tv({**REC, "runs": [{**RUN, "family": icon}]}) is None, icon
look = lambda v: v[:4] * np.sqrt(11)  # the shape block of the joined 11-block vector: 3 tags + "no font set"
mood = lambda v: v[4:7] * np.sqrt(11)  # the mood block: 2 moods + "no font set"
two = {**REC, "runs": [RUN, {**RUN, "family": "jyjz", "size": 40.0, "weight": 700, "area": 300.0}]}
v0 = style.typography_vector(two, {**tags, "jyjz": np.array([0.0, 0.0, 1.0])}, {**mds, "jyjz": np.array([1.0, 0.0])})
v1 = tv(two, {"jyjz"})
assert unit(v1) and len(v1) == len(v0) == 41
assert np.allclose(look(v1), np.sqrt([0.6, 0.4, 0, 0])) and np.allclose(mood(v1), np.sqrt([0.3, 0.7, 0]))
assert not np.allclose(look(v0), look(v1)) and not np.allclose(mood(v0), mood(v1)) and np.allclose(v0[7:], v1[7:])  # unknown run: out of both font blocks, still in size, weight, ...
assert not np.allclose(v1[7:], tv({**REC, "runs": [RUN]})[7:])
# a no-font run lands in the "no font set" bin of both blocks
nf = tv({**REC, "runs": [{**RUN, "family": "Times"}]})
assert np.allclose(look(nf), [0, 0, 0, 1]) and np.allclose(mood(nf), [0, 0, 1])
all_unknown = tv({**REC, "runs": [{**RUN, "family": "jyjz"}]}, {"jyjz"})
assert all_unknown is not None and not look(all_unknown).any() and not mood(all_unknown).any()
with tempfile.TemporaryDirectory() as d:
	f = pathlib.Path(d) / "u.csv"
	old = style.UNKNOWN_FILE
	style.UNKNOWN_FILE = pathlib.Path(d) / "missing.csv"
	try:
		assert style.read_unknown(style.UNKNOWN_FILE) == set()
		f.write_text("family,reason\nJyjz,obfuscated\n\"Ab Cd\",other\n")
		assert style.read_unknown(f) == {"jyjz", "abcd"}
		for bad in ("jyjz\n", "jyjz,a,b\n", ",no name\n", "\n"):
			f.write_text("family,reason\njyjz,ok\n" + bad)
			try:
				style.read_unknown(f); raise SystemExit(f"a bad row was accepted: {bad!r}")
			except ValueError as e:
				assert f"{f}:3" in str(e), e
	finally:
		style.UNKNOWN_FILE = old
assert style.read_unknown(style.UNKNOWN_FILE) and "jyjz" in style.read_unknown(style.UNKNOWN_FILE)  # the real file parses

# ---- pages in Chromium ----
tmp = pathlib.Path(tempfile.mkdtemp())
shutil.copy(PLACEHOLDER, tmp / "rick.jpg")
n_pages = 0


def write(html):
	global n_pages
	n_pages += 1
	path = tmp / f"p{n_pages}.html"
	path.write_text(html)
	return path


def ex(browser, html, mask=False):
	path = write(html)
	rec = style.extract(browser, path, tmp / f"{path.stem}_mask.png" if mask else None)
	return (rec, Image.open(tmp / f"{path.stem}_mask.png")) if mask else rec


def page(css="", body="", head=""):
	return f"<!DOCTYPE html><html><head><style>body{{margin:0}} {css}</style>{head}</head><body>{body}</body></html>"


def rick_blue(img):  # a pixel that is rick.jpg's blue or its near twin
	px = np.asarray(img.convert("RGB")).astype(int)
	return (px[..., 0] <= 2) & (px[..., 1] <= 2) & (px[..., 2] >= 250)


def magenta(img, y0, y1):
	px = np.asarray(img.convert("RGB"))[y0 // 2:y1 // 2]
	return int(((px[..., 0] == 255) & (px[..., 1] == 0) & (px[..., 2] == 255)).sum())


with sync_playwright() as p:
	browser = p.chromium.launch()

	# Mask: a div in rick's exact blue is kept; every way rick.jpg can paint is dropped, and no blue is left over.
	rows = [
		'<div style="height:120px;background:#0000fe">kept</div>',
		'<img src="rick.jpg" style="width:300px;height:120px;display:block">',
		'<div style="height:120px;background:url(rick.jpg)"></div>',
		'<iframe style="width:300px;height:120px;border:0;display:block"></iframe>',
		'<div style="height:60px;border:30px solid transparent;border-image:url(rick.jpg) 30;box-sizing:content-box"></div>',
		'<div class="row c"></div>',
		'<div class="row"><ul style="list-style-image:url(rick.jpg);margin:0 0 0 60px"><li>bullet</li></ul></div>',
		'<div style="height:120px;background-image:image-set(url(rick.jpg) 1x)"></div>',
		'<div class="row p"></div>',
		'<picture><source srcset="rick.jpg 1x"><img src="x.png" style="width:300px;height:120px;display:block"></picture>',
		'<input type="image" src="rick.jpg" style="width:200px;height:100px;display:block;margin-bottom:20px">',
		'<svg width="300" height="120" style="display:block"><image href="rick.jpg" width="300" height="120"/></svg>',
	]
	css = (".row{height:120px;overflow:hidden}.c::before{content:url(rick.jpg)}"
		".p::before{content:'';display:block;height:120px;background:url(rick.jpg)}")
	rec, prev = ex(browser, page(css, "".join(rows)), mask=True)
	assert rec["error"] is None and rec["errors"] == {}, rec["errors"]
	assert not prev.getpixel((100, 30)) == (255, 0, 255) and prev.getpixel((100, 30)) == (0, 0, 254), "the blue div was dropped"
	assert not rick_blue(prev.crop((0, 60, prev.width, prev.height))).any(), "rick.jpg blue is left in the color data"
	y = 120
	for k in range(1, len(rows)):
		assert magenta(prev, y, y + 120) > 0, f"row {k} is not masked: {rows[k][:60]}"
		y += 120
	assert rec["color"] is not None and rec["masked"] > 0.3

	# hidden lazy images and <input type=image> finish fast and cleanly; a lazy image far below the fold waits at most 3 s
	t = time.time()
	rec = ex(browser, page("", '<img loading="lazy" src="rick.jpg" style="display:none"><input type="image" src="rick.jpg" style="width:80px;height:40px"><p>text</p>'))
	assert rec["error"] is None and rec["errors"] == {} and time.time() - t < 5, (rec["errors"], time.time() - t)
	t = time.time()
	rec = ex(browser, page("", '<div style="height:6000px"></div><img loading="lazy" src="rick.jpg" width="100" height="100">'))
	assert rec["error"] is None and rec["errors"] == {} and time.time() - t < 5 and rec["height"] > 6000, (rec["errors"], time.time() - t)

	# movement is never masked as rick.jpg: a timer that recolors a div, and a looping animation, with no rick.jpg
	for html in [page("", '<div id="d" style="height:300px;background:#ff0000"></div><script>setTimeout(() => d.style.background = "#00ff00", 500); setInterval(() => d.style.opacity = Math.random(), 50)</script>'),
			page("@keyframes k{from{background:#f00}to{background:#00f}} #d{height:300px;animation:k 1s infinite}", '<div id="d"></div>')]:
		rec = ex(browser, html)
		assert rec["masked"] == 0 and rec["color"] is not None, rec["masked"]
		assert "#ff0000" not in rec["colors"]["background"] or "keyframes" in html, "the page's timer did not run before the shot"

	# An exact repeat gives an identical record (random numbers and timers are frozen)
	rnd = page("", '<div id="d" style="height:300px"></div><script>d.style.background = "hsl(" + Math.floor(Math.random() * 360) + ",60%,50%)"; setTimeout(() => d.textContent = Date.now(), 300)</script>')
	r1, r2 = ex(browser, rnd), ex(browser, rnd)
	assert r1["color"] is not None and r1 == r2, "the same page gave two different records"
	# A looping CSS animation is read at the same frame every time (Sonnet 10685 was not)
	spin = page("@keyframes w{from{width:100px;background:#c00;border-radius:0}to{width:900px;background:#00c;border-radius:40px}} .a{height:80px;animation:w 1.3s linear infinite}", '<div class="a"></div>')
	assert ex(browser, spin)["boxes"] == ex(browser, spin)["boxes"] and ex(browser, spin)["colors"] == ex(browser, spin)["colors"], "an animated page read two different frames"

	# Changing only CSS colors moves the color vector but not the wireframe
	base = page("nav{background:%s;color:%s;height:60px} h1{color:%s}", '<nav>Menu</nav><h1>Title</h1><p>Some text here</p>')
	pa, pb = write(base % ("#336699", "#ffffff", "#222222")), write(base % ("#993366", "#ffeecc", "#006600"))
	ra, rb = style.extract(browser, pa), style.extract(browser, pb)
	assert np.linalg.norm(style.color_vector(ra) - style.color_vector(rb)) > 1, "a CSS color edit did not move the color vector"
	wf = {}
	for path in (pa, pb):
		out = tmp / f"wf_{path.stem}"
		out.mkdir()
		assert render(browser, path, out, "w")["ok"]
		wf[path.stem] = np.asarray(Image.open(out / "w_wf.png"))
	assert (wf[pa.stem] == wf[pb.stem]).all(), "a CSS color edit moved the wireframe"

	# Selectors: each stripped form still matches, with no error and the right flag
	def flags(css, body, **want):
		rec = ex(browser, page(css, body))
		assert rec["error"] is None and rec["errors"] == {}, (css, rec["errors"])
		got = rec["interaction"]
		assert all(got[k] == v for k, v in want.items()), (css, got, want)
		return rec
	flags("button:focus-visible{outline:1px solid red}", "<button>b</button>", focus=True, hover=False)
	flags("button:focus-within{outline:1px solid red}", "<button>b</button>", focus=True)
	flags(":hover > .card{background:red}", '<div><div class="card">x</div></div>', hover=True, focus=False)
	flags("a:not(:hover){color:red}", '<a href="#">x</a>', hover=True)
	flags(":focus{outline:0}", "<p>x</p>", focus=True)
	flags('.x::before{content:"";transition:opacity .3s}', '<div class="x">x</div>', motion=True, hover=False)
	flags(".zzz:hover{color:red}", "<p>x</p>", hover=False)
	flags(r".hover\:bg:hover{color:red}", '<div class="hover:bg">x</div>', hover=True)
	flags(r".sm\:hover\:x{color:red}", '<div class="sm:hover:x">x</div>', hover=False)
	flags("a:hover, .nothing:hover{color:red}", '<a href="#">x</a>', hover=True)
	flags("a:hover, p:focus{color:red}", '<a href="#">x</a>', hover=True, focus=False)
	flags("@keyframes k{from{opacity:0}} .a{animation:k 1s}", '<div class="a">x</div>', motion=True)
	flags("@keyframes k{from{opacity:0}} .a{animation:k 1s}", "<div>x</div>", motion=False)
	flags("@media (min-width:2000px){.m{color:red}}", '<div class="m">x</div>', media=True)
	flags(":root{--a:1}.g{display:grid}", '<div class="g">x</div>', vars=True, grid=True)
	flags("p{color:red}", "<p>x</p>", hover=False, focus=False, motion=False, media=False, vars=False, grid=False)

	# prefers-reduced-motion: reduce switches motion off; it does not count as motion
	kill = "@media (prefers-reduced-motion: reduce){*{transition-duration:.01ms !important;animation-duration:.01ms !important}}"
	flags(kill, "<p>x</p>", motion=False)
	flags(kill + ".a{transition:color .3s}", '<div class="a">x</div>', motion=True)
	flags(":root{--t:.3s}.b{transition:background var(--t)}", '<div class="b">x</div>', motion=True)
	flags(":root{--t:0s}.b{transition:background var(--t)}", '<div class="b">x</div>', motion=False)

	# Text runs: an unstyled page is "no font set"; the browser's link underline is removed, the page's own is kept
	rec = ex(browser, page("", '<p>hello</p><a href="#">link</a><u>under</u>'))
	assert {style.family(r["family"]) for r in rec["runs"]} == {"none"}, rec["runs"]
	assert [(r["link"], r["underline"]) for r in rec["runs"]] == [(False, False), (True, False), (False, True)], rec["runs"]
	rec = ex(browser, page("a{text-decoration:underline;color:#c00}.s{font:italic 700 20px/1.5 'Open Sans';text-transform:uppercase;letter-spacing:.1em}", '<a href="#">link</a><p class="s">Hi</p>'))
	link, s = rec["runs"]
	assert link["underline"] and link["color"] == "#cc0000" and s["italic"] and s["upper"] and s["weight"] == 700 and s["size"] == 20 and s["lh"] == 1.5 and s["ls"] == 0.1, rec["runs"]
	assert style.family(s["family"]) == "opensans"

	# Colors parse through a canvas: oklch, color-mix and names; boxes record radius, shadow, gradient, border, bands
	rec = ex(browser, page("#a{background:oklch(0.6 0.2 30);height:50px}#b{background:color-mix(in srgb, red 50%, blue);height:50px}#c{background:linear-gradient(red, blue);height:50px;border-radius:12px;box-shadow:0 0 4px #000;border:2px solid #0f0}", '<div id="a"></div><div id="b"></div><div id="c">t</div>'))
	assert rec["errors"] == {} and all(h.startswith("#") and len(h) == 7 for h in rec["colors"]["background"]), rec["colors"]
	assert "#800080" in rec["colors"]["background"] and set(rec["colors"]["gradient"]) == {"#ff0000", "#0000ff"} and "#00ff00" in rec["colors"]["border"]
	bx = rec["boxes"]
	assert bx["radius"].get("12", 0) > 0 and bx["box_shadow"] > 0 and bx["gradient"] > 0 and bx["border"] > 0 and bx["band_px"] == 154, bx

	# A failure in one section leaves the others filled: Range.getClientRects throwing breaks only the text runs
	rec = ex(browser, page("", '<p>text</p><script>Range.prototype.getClientRects = () => { throw new Error("boom") }</script>'))
	hurt = {"id": "9", **rec}
	assert rec["error"] is None and list(rec["errors"]) == ["runs"] and rec["runs"] is None, rec["errors"]
	assert rec["color"] and rec["boxes"] and rec["colors"] and rec["interaction"]
	assert tv(rec) is None and style.color_roles_vector(rec) is None
	assert style.color_vector(rec) is not None and style.interaction_vector(rec) is not None and style.decoration_vector(rec) is not None

	# A page that cannot load gets `error` and nothing else
	rec = style.extract(browser, tmp / "missing.html")
	assert rec["error"] and rec["color"] is None and rec["runs"] is None

	# The track files: every track from the ok pages, the broken-section page only where its sections work
	good = [{"id": str(i), **ex(browser, page(f"nav{{background:hsl({i * 60},50%,40%);height:60px;color:#fff}}", "<nav>Menu</nav><p>text</p><a href='#'>l</a>"))} for i in range(1, 4)]
	dead = {"id": "10", **style.extract(browser, tmp / "missing.html")}
	browser.close()

outdir = tmp / "out"
outdir.mkdir()
style.write_vectors(outdir, good + [hurt, dead])
z = np.load(outdir / "color.npz")
assert z["ids"].tolist() == ["1", "2", "3", "9"] and z["vecs"].shape == (4, style.N_DIRS * style.N_LEVELS) and z["vecs"].dtype == np.float32 and str(z["metric"]) == "euclidean"
for name, ids in [("color_roles", ["1", "2", "3"]), ("interaction", ["1", "2", "3", "9"]), ("decoration", ["1", "2", "3", "9"])]:
	z = np.load(outdir / f"{name}.npz")
	assert z["ids"].tolist() == ids and str(z["metric"]) == "cosine" and np.allclose(np.linalg.norm(z["vecs"], axis=1), 1, atol=1e-5), name
assert np.load(outdir / "typography.npz")["ids"].tolist() == ["1", "2", "3"]  # these pages set no font, so no tags are missing

# An Arial-like family: only Expressive tags in font_tags, so its shape must come from font_shape_extra and its moods from font_moods
arial = [{**good[0], "runs": [{**good[0]["runs"][0], "family": "Arial"}]}]
(tmp / "gt.csv").write_text("Arial,,/Expressive/Loud,1\nArial,,/Expressive/Vintage,20\nRoboto,,/Sans/Humanist,60\n")
(tmp / "se.csv").write_text("arial,,/Sans/Neo Grotesque,90\narial,,/Sans/Humanist,10\n")
(tmp / "fm.csv").write_text("family,Calm,Loud\nArial,40,20.5\nroboto,0,0\n")  # roboto's all-zero moods count as lacking
old_files = style.TAG_FILES, style.MOODS_FILE
style.TAG_FILES, style.MOODS_FILE = [tmp / "gt.csv", tmp / "none.csv"], tmp / "fm.csv"
try:
	assert sorted(style.font_tags()) == ["roboto"] and sorted(style.font_moods()) == ["arial"] and style.font_moods()["arial"].tolist() == [40, 20.5]
	shown = io.StringIO()
	with contextlib.redirect_stdout(shown):
		style.write_vectors(outdir, arial)
	assert not (outdir / "typography.npz").exists() and "arial: 1 (shape)" in shown.getvalue(), shown.getvalue()
	style.TAG_FILES = [tmp / "gt.csv", tmp / "se.csv"]  # read last: adds Arial's shape
	assert sorted(style.font_tags()) == ["arial", "roboto"]
	style.write_vectors(outdir, arial)
	z = np.load(outdir / "typography.npz")
	assert z["ids"].tolist() == ["1"] and z["vecs"].shape[1] == 3 + 3 + 34 and abs(np.linalg.norm(z["vecs"][0]) - 1) < 1e-5  # 2 shape tags, 2 moods
	(outdir / "typography.npz").unlink()
	style.MOODS_FILE = tmp / "none.csv"  # no mood file: no mood scores, so no typography
	assert style.font_moods() == {}
	shown = io.StringIO()
	with contextlib.redirect_stdout(shown):
		style.write_vectors(outdir, arial)
	assert not (outdir / "typography.npz").exists() and "arial: 1 (mood)" in shown.getvalue(), shown.getvalue()
	style.MOODS_FILE = tmp / "fm.csv"
	for bad in ("Arial,40\n", "Arial,40,x\n", "Arial,40,101\n", ",1,2\n", "\n"):
		(tmp / "fm.csv").write_text("family,Calm,Loud\nroboto,1,1\n" + bad)
		try:
			style.font_moods(); raise SystemExit(f"a bad mood row was accepted: {bad!r}")
		except ValueError as e:
			assert f"{tmp / 'fm.csv'}:3" in str(e), e
finally:
	style.TAG_FILES, style.MOODS_FILE = old_files

withfont = [{**good[0], "runs": [{**good[0]["runs"][0], "family": "Zzz Missing Sans"}]}]
(outdir / "typography.npz").unlink(missing_ok=True)
style.write_vectors(outdir, withfont)
assert not (outdir / "typography.npz").exists(), "typography was written while Zzz Missing Sans has no tags"
style.font_tags = lambda: {"zzzmissingsans": np.array([1.0, 2.0])}
shown = io.StringIO()
with contextlib.redirect_stdout(shown):
	style.write_vectors(outdir, withfont)
assert not (outdir / "typography.npz").exists() and "zzzmissingsans: 1 (mood)" in shown.getvalue(), "typography was written while the font has no mood scores"
style.font_moods = lambda: {"zzzmissingsans": np.array([3.0, 4.0, 5.0])}
style.write_vectors(outdir, withfont)
z = np.load(outdir / "typography.npz")
assert z["ids"].tolist() == ["1"] and abs(np.linalg.norm(z["vecs"][0]) - 1) < 1e-5 and str(z["metric"]) == "cosine"
assert z["vecs"].shape[1] == 3 + 4 + 34
(outdir / "typography.npz").unlink()
(tmp / "unk.csv").write_text("family,reason\nzzzother,test\n")  # the run "Zzz Other" normalizes to zzzother: unknown, so not missing
style.UNKNOWN_FILE = tmp / "unk.csv"
unk = [{**good[0], "runs": [{**good[0]["runs"][0], "family": "Zzz Missing Sans"}, {**good[0]["runs"][0], "family": "Zzz Other"}]}]
style.write_vectors(outdir, unk)
assert (outdir / "typography.npz").exists()
style.UNKNOWN_FILE = tmp / "none.csv"
style.write_vectors(outdir, unk)
assert not (outdir / "typography.npz").exists(), "an unlisted family must still count as missing"
shutil.rmtree(tmp)
print("all checks passed")
