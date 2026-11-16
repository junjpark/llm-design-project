"""Self-check for page text extraction. Run: python -m tests.test_get_design2code"""
import pathlib
import tempfile

from playwright.sync_api import sync_playwright

from src.get_design2code import clean, extract_text

# One case per line, each in its own block so the expected text is unambiguous.
HTML = """<html><head>
<style>
.x{color:red}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0,0,0,0)}
.jump{position:absolute;clip:rect(1px,1px,1px,1px)}
.new::before{content:"NEW! "}
.chat::before{content:"Chat on "}
.icon::before{content:"\\f099"}
.tip::after{content:"tooltip";opacity:0}
.fade{opacity:0;animation:fade-in 10s forwards}
@keyframes fade-in{to{opacity:1}}
.spin{animation:spin 1s infinite}
@keyframes spin{to{transform:rotate(360deg)}}
</style>
<script>var secret = 1;</script>
<link rel="stylesheet" href="https://example.com/remote.css"></head>
<body>
<h1 class="fade">Cozy   Corner Café</h1>
<p class="spin">Loading spinner text</p>
<div style="display:none">display none</div>
<span class="sr">screen reader only</span>
<a class="jump" href="#main">Jump to navigation</a>
<div style="opacity:0">opacity zero</div>
<div style="position:absolute;left:-9999px">off the page</div>
<p>Open daily<br>7am to 4pm</p>
<p><span class="new">Deal</span></p>
<p><a class="chat" href="#">Discord</a> <span class="icon"></span></p>
<p class="tip">Hover me</p>
<p><input placeholder="Enter your email"><input type="submit" value="Subscribe Now"><input type="hidden" value="token"></p>
<p>Switch Make: <select><option>Acura</option><option selected>Chrysler</option><option>Dodge</option></select></p>
<div style="display:contents"><p>Inside display contents</p></div>
<div style="visibility:hidden">invisible parent <span style="visibility:visible">visible child</span></div>
<img src="rick.jpg" width="40" height="40" alt="Latte art">
<img src="rick.jpg" width="40" height="40" alt="">
<div style="display:none"><img src="rick.jpg" width="40" height="40" alt="hidden logo"></div>
<img src="rick.jpg" width="0" height="0" alt="zero size logo">
<img src="rick.jpg" width="40" height="40" alt="invisible logo" style="visibility:hidden">
<div style="position:absolute;left:-9999px;width:200px"><img src="rick.jpg" width="40" height="40" alt="off page logo"></div>
</body></html>"""

EXPECTED = "\n".join([
	"Cozy Corner Café",
	"Loading spinner text",
	"Open daily",
	"7am to 4pm",
	"NEW! Deal",
	"Chat on Discord",
	"Hover me",
	"Enter your email Subscribe Now",
	"Switch Make: Chrysler",
	"Inside display contents",
	"visible child",
	"Image descriptions: Latte art",
])

assert clean("a  b\t\tc \n\n d ") == "a b c\nd"

with tempfile.TemporaryDirectory() as d, sync_playwright() as p:
	path = pathlib.Path(d) / "1.html"
	path.write_text(HTML)
	browser = p.chromium.launch()
	text = extract_text(browser.new_page(viewport={"width": 1280, "height": 720}), path)
	browser.close()

assert text == EXPECTED, "\n--- got:\n" + text + "\n--- expected:\n" + EXPECTED
print("all checks passed")
