"""Render pages to a screenshot and a layout-only wireframe, and record whether each page renders.

Usage:
	python -m src.render --pages data/design2code --part0 --out data/renders/human
	python -m src.render --pages OUT/qwen_inst/batch1 --out data/renders/qwen_inst_batch1 [--ids 341,1800]

Every page is rendered the same way, human or AI: a 1280 px wide window, no network (only local files load),
and data/design2code/rick.jpg served for every image named rick.jpg, the placeholder Design2Code uses.
For each page, writes to --out:
	<id>.png     the top 1280 x 2048 px of the page as a visitor sees it, padded with white below a shorter page;
	             a bar fixed to the bottom of the window is drawn at the bottom of the page (see SETTLE_JS)
	<id>_wf.png  the same area as a wireframe (see WIREFRAME_JS)
	render.jsonl one line per page: id, ok, error, height, fixed_bars_moved, text_chars, js_errors, blank
A page is not ok when it fails to load or comes out blank. Pages already in render.jsonl are skipped."""
import argparse, csv, io, json, pathlib
from PIL import Image, ImageStat
from playwright.sync_api import sync_playwright

WIDTH, HEIGHT = 1280, 2048          # the measured area: the top 2048 px of every page
VIEWPORT = {"width": WIDTH, "height": 720}  # a laptop window, so 100vh sections keep their usual height
PLACEHOLDER = pathlib.Path("data/design2code/rick.jpg")
TIMEOUT_MS = 15000

# Strips a page to its layout. Measures everything first, then changes only paint, never size or position:
# text becomes light-gray bars (one per line), images and media dark-gray boxes, form controls mid-gray boxes,
# and every other visible box a thin outline. Colors, photos, fonts, shadows, and backgrounds are gone.
WIREFRAME_JS = r"""() => {
	const TEXT = '#d4d4d4', MEDIA = '#8a8a8a', CONTROL = '#b4b4b4', LINE = '#c4c4c4';
	// A <form> with a field whose name or id is "style" hides form.style behind that field; read the real one.
	const css = el => typeof el.style?.setProperty === 'function' ? el.style : Object.getOwnPropertyDescriptor(HTMLElement.prototype, 'style').get.call(el);
	for (const a of document.getAnimations()) { try { a.finish(); } catch (e) {} }
	const all = [...document.body.querySelectorAll('*')];
	const media = /^(IMG|SVG|VIDEO|CANVAS|IFRAME|PICTURE|OBJECT|EMBED)$/i;
	const control = /^(BUTTON|INPUT|SELECT|TEXTAREA)$/;
	const kind = new Map(all.map(el => {
		const cs = getComputedStyle(el);
		if (media.test(el.tagName) || (el.tagName === 'INPUT' && el.type === 'image')) return [el, 'media'];
		if (control.test(el.tagName)) return [el, 'control'];
		if (/url\(/.test(cs.backgroundImage)) return [el, 'bgimage'];  // a photo set as a CSS background
		return [el, cs.display === 'inline' || cs.display === 'contents' ? 'inline' : 'box'];
	}));
	// Text nodes outside controls and media get wrapped, so each line paints as a bar.
	const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
	const texts = [];
	while (walker.nextNode()) {
		const n = walker.currentNode, p = n.parentElement;
		if (!n.textContent.trim() || !p || p.closest('button,select,textarea,svg,script,style,noscript')) continue;
		texts.push(n);
	}
	const style = document.createElement('style');
	style.textContent = `
		*, *::before, *::after { color: transparent !important; background: none !important; box-shadow: none !important;
			text-shadow: none !important; border-color: transparent !important; outline: none !important;
			caret-color: transparent !important; -webkit-text-fill-color: transparent !important; filter: none !important; }
		html, body { background: #fff !important; }
		input::placeholder, textarea::placeholder { color: transparent !important; }
		svg * { visibility: hidden !important; }
		.wf-text { background: ${TEXT} !important; -webkit-box-decoration-break: clone; box-decoration-break: clone; }`;
	document.head.appendChild(style);
	for (const n of texts) {
		const s = document.createElement('span');
		s.className = 'wf-text';
		s.style.setProperty('background', TEXT, 'important');
		n.replaceWith(s);
		s.appendChild(n);
	}
	// Inline !important beats every stylesheet, including a page's own !important rules (Bootstrap's .bg-primary).
	// The <style> above still covers ::before and ::after, which have no inline style.
	const RESET = {'color': 'transparent', 'background': 'none', 'box-shadow': 'none', 'text-shadow': 'none',
		'border-color': 'transparent', 'outline': 'none', 'filter': 'none', '-webkit-text-fill-color': 'transparent'};
	for (const el of [document.documentElement, document.body, ...all]) {
		for (const [p, v] of Object.entries(RESET)) css(el).setProperty(p, v, 'important');
	}
	for (const el of [document.documentElement, document.body]) css(el).setProperty('background', '#fff', 'important');
	for (const [el, k] of kind) {
		const set = (p, v) => css(el).setProperty(p, v, 'important');
		if (k === 'media' || k === 'bgimage') {
			set('background', MEDIA);
			if (el.tagName === 'IMG' || el.tagName === 'VIDEO') set('object-position', '-99999px -99999px');
		} else if (k === 'control') {
			set('background', CONTROL);
		} else if (k === 'box') {
			set('outline', `1px solid ${LINE}`);
			set('outline-offset', '-1px');
		}
	}
}"""


# A full-page screenshot draws a position:fixed element once, where it sits before scrolling. For a bar fixed to
# the bottom of the window that is the window's bottom edge, partway down a long page, on top of the content.
# A visitor who scrolls sees the bar at the end of the page instead, so move it there. Bars fixed to the top
# already sit at the top of the page; elements fixed elsewhere stay where they are.
SETTLE_JS = r"""() => {
	// A <form> with a field whose name or id is "style" hides form.style behind that field; read the real one.
	const css = el => typeof el.style?.setProperty === 'function' ? el.style : Object.getOwnPropertyDescriptor(HTMLElement.prototype, 'style').get.call(el);
	for (const a of document.getAnimations()) { try { a.finish(); } catch (e) {} }
	const vh = window.innerHeight, docH = document.documentElement.scrollHeight;
	const bars = [...document.querySelectorAll('*')].filter(el => getComputedStyle(el).position === 'fixed').map(el => [el, el.getBoundingClientRect()])
		.filter(([, r]) => r.height > 0 && r.height < vh / 2 && Math.abs(r.bottom - vh) <= 2);
	for (const [el, r] of bars) {
		css(el).setProperty('position', 'absolute', 'important');
		css(el).setProperty('bottom', 'auto', 'important');
		css(el).setProperty('top', '0px', 'important');
		const parentTop = el.getBoundingClientRect().top + window.scrollY;  // where top:0 lands in this containing block
		css(el).setProperty('top', `${docH - r.height - parentTop}px`, 'important');
	}
	return bars.length;
}"""


def serve_locally(route):
	"""Only local files load. Any image named rick.jpg gets the Design2Code placeholder."""
	url = route.request.url
	if url.split("?")[0].endswith("rick.jpg"):
		return route.fulfill(path=str(PLACEHOLDER))
	return route.continue_() if url.startswith("file:") else route.abort()


def shot(page, height):
	"""The top HEIGHT px of the page, padded with white to exactly WIDTH x HEIGHT."""
	png = page.screenshot(full_page=True, clip={"x": 0, "y": 0, "width": WIDTH, "height": min(height, HEIGHT)}, animations="disabled")
	canvas = Image.new("RGB", (WIDTH, HEIGHT), "white")
	canvas.paste(Image.open(io.BytesIO(png)).convert("RGB"), (0, 0))
	return canvas


def render(browser, html_path, out, pid):
	page = browser.new_page(viewport=VIEWPORT)
	js_errors = []
	page.on("pageerror", lambda e: js_errors.append(str(e)[:200]))
	page.route("**/*", serve_locally)
	rec = {"id": pid, "ok": False, "error": None, "height": 0, "text_chars": 0, "js_errors": js_errors, "blank": None}
	try:
		page.goto(html_path.resolve().as_uri(), wait_until="load", timeout=TIMEOUT_MS)
		rec["height"] = page.evaluate("() => Math.ceil(document.documentElement.scrollHeight)")
		rec["fixed_bars_moved"] = page.evaluate(SETTLE_JS)
		rec["text_chars"] = page.evaluate("() => (document.body ? document.body.innerText.trim().length : 0)")
		img = shot(page, rec["height"])
		img.save(out / f"{pid}.png")
		# Blank: almost no variation in the visible page, such as a white or single-color screen.
		rec["blank"] = max(ImageStat.Stat(img.convert("L")).stddev) < 2 or rec["height"] < 20
		page.evaluate(WIREFRAME_JS)
		shot(page, rec["height"]).save(out / f"{pid}_wf.png")
		rec["ok"] = not rec["blank"]
	except Exception as e:  # a page that cannot load or render is invalid, not a crash of the whole run
		rec["error"] = f"{type(e).__name__}: {str(e)[:200]}"
	finally:
		page.close()
	return rec


def main():
	ap = argparse.ArgumentParser()
	ap.add_argument("--pages", required=True, help="folder of <id>.html files")
	ap.add_argument("--out", required=True)
	ap.add_argument("--ids", help="comma-separated ids to render (default: every page in --pages)")
	ap.add_argument("--part0", action="store_true", help="only the 449 Part 0 pages (in_part0 in the v4 audit)")
	a = ap.parse_args()

	paths = {p.stem: p for p in pathlib.Path(a.pages).glob("*.html")}
	ids = sorted(paths, key=lambda s: (len(s), s))
	if a.ids:
		ids = [i for i in a.ids.split(",") if i in paths]
	if a.part0:
		keep = {r["id"] for r in csv.DictReader(open("briefs/design2code_v4_audit.csv")) if r["in_part0"] == "y"}
		ids = [i for i in ids if i in keep]
	out = pathlib.Path(a.out)
	out.mkdir(parents=True, exist_ok=True)
	log = out / "render.jsonl"
	done = {json.loads(l)["id"] for l in log.open()} if log.exists() else set()
	todo = [i for i in ids if i not in done]
	print(f"{len(ids)} pages, {len(todo)} to render -> {out}")

	with sync_playwright() as p, log.open("a") as f:
		browser = p.chromium.launch()
		for n, pid in enumerate(todo, 1):
			rec = render(browser, paths[pid], out, pid)
			f.write(json.dumps(rec) + "\n")
			f.flush()
			if not rec["ok"] or n % 50 == 0:
				print(f"[{n}/{len(todo)}] {pid}: {'ok' if rec['ok'] else rec['error'] or 'blank'}")
		browser.close()
	rows = [json.loads(l) for l in log.open()]
	print(f"done: {sum(r['ok'] for r in rows)} of {len(rows)} ok, {sum(bool(r['blank']) for r in rows)} blank, {sum(bool(r['error']) for r in rows)} failed to load")


if __name__ == "__main__":
	main()
