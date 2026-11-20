"""Self-check for the wireframe step in src/render.py. Run from the repo root: python -m tests.test_render
Renders a small page that tries to keep its colors (an !important rule, a background photo, a colored image)
and checks that the wireframe is gray only, with the image drawn as a dark box and text as light bars."""
import pathlib, tempfile
from PIL import Image
from playwright.sync_api import sync_playwright
from src.render import render

HTML = """<!DOCTYPE html><html><head><style>
.bg-primary { background-color: #9333ea !important; color: #fff !important; }
.hero { background: url(rick.jpg); height: 200px; }
</style></head><body style="margin:0">
<nav class="bg-primary" style="height:60px">Menu</nav>
<div class="hero"></div>
<img src="rick.jpg" style="width:300px;height:200px;display:block">
<p style="color:red;font-size:40px">Some text</p>
</body></html>"""

with tempfile.TemporaryDirectory() as d, sync_playwright() as p:
	page = pathlib.Path(d) / "t.html"
	page.write_text(HTML)
	browser = p.chromium.launch()
	rec = render(browser, page, pathlib.Path(d), "t")
	browser.close()
	assert rec["ok"] and not rec["js_errors"], rec
	shot, wf = Image.open(pathlib.Path(d) / "t.png"), Image.open(pathlib.Path(d) / "t_wf.png").convert("RGB")
	assert shot.size == wf.size == (1280, 2048)
	assert all(max(px) - min(px) <= 12 for px in wf.getdata()), "a color survived the wireframe"
	assert wf.getpixel((640, 30)) == (255, 255, 255) or max(wf.getpixel((640, 30))) > 190, "the !important nav background survived"
	assert wf.getpixel((640, 160)) == (138, 138, 138), "the background photo is not a dark box"
	assert wf.getpixel((150, 360)) == (138, 138, 138), "the image is not a dark box"
	assert wf.getpixel((640, 2000)) == (255, 255, 255), "the page is not padded with white"
print("all checks passed")

# A bar fixed to the bottom of the window is drawn at the bottom of a long page, not over the content at 650 px.
FIXED = """<!DOCTYPE html><html><body style="margin:0">
<div style="height:1500px"><p style="font-size:40px;margin:0;padding-top:660px">Content under the fold</p></div>
<footer style="position:fixed;bottom:0;left:0;right:0;height:60px;background:#333">Footer</footer>
</body></html>"""
with tempfile.TemporaryDirectory() as d, sync_playwright() as p:
	page = pathlib.Path(d) / "f.html"
	page.write_text(FIXED)
	browser = p.chromium.launch()
	rec = render(browser, page, pathlib.Path(d), "f")
	browser.close()
	wf = Image.open(pathlib.Path(d) / "f_wf.png").convert("RGB")
	assert rec["fixed_bars_moved"] == 1, rec
	assert wf.getpixel((5, 690)) != (196, 196, 196) or wf.getpixel((640, 690)) != (196, 196, 196)  # no footer outline over the text at 660-720
	assert wf.getpixel((0, 1441)) == (196, 196, 196) or wf.getpixel((0, 1499)) == (196, 196, 196), "the footer is not at the page bottom"
print("fixed-bar check passed")

# A form field with id "style" hides the form's .style; the wireframe must still run (Path 2 page 14347).
FORM = """<!DOCTYPE html><html><body><form><input id="style" placeholder="STYLE"><p>Text</p></form></body></html>"""
with tempfile.TemporaryDirectory() as d, sync_playwright() as p:
	page = pathlib.Path(d) / "s.html"
	page.write_text(FORM)
	browser = p.chromium.launch()
	rec = render(browser, page, pathlib.Path(d), "s")
	browser.close()
	assert rec["ok"] and rec["error"] is None, rec
print("form-style check passed")
