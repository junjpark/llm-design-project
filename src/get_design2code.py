"""Download Design2Code and extract each page's visible text for the brief writer.

Usage:
	python -m src.get_design2code

Writes data/design2code/ (the 484 .html and .png files) and data/pages.jsonl, one line per page:
	{"id": "10018", "source": "<visible text>", "chars": 2345, "truncated": false}

Design2Code (Si et al., 2024), https://huggingface.co/datasets/SALT-NLP/Design2Code, license ODC-By.
"""
import json
import pathlib
import re

from huggingface_hub import snapshot_download
from playwright.sync_api import sync_playwright

DATA = pathlib.Path("data/design2code")
OUT = pathlib.Path("data/pages.jsonl")
VIEWPORT = {"width": 1280, "height": 720}
# shortcut: a fixed character cap keeps long pages inside Llama's 8192-token context; raise it with num_ctx.
MAX_CHARS = 12000

# innerText follows the DOM, not the screen: it keeps text that is clipped, transparent, or off the page, and
# drops form-control labels and CSS ::before/::after text. So the script first reduces the page to what a visitor
# sees, using the layout as rendered, and then reads innerText for reading order and line breaks.
EXTRACT_JS = r"""() => {
	const body = document.body;
	if (!body) return '';
	// Measure the settled page, not the first frame of a fade-in. Looping animations cannot finish, so they stay.
	for (const a of document.getAnimations()) { try { a.finish(); } catch (e) {} }

	const clipped = (cs) => {
		const rect = cs.clip.match(/rect\(([^)]*)\)/);
		if (rect) {
			const [t, r, b, l] = rect[1].split(/[\s,]+/).map(parseFloat);
			if (r - l <= 1 || b - t <= 1) return true;
		}
		const inset = cs.clipPath.match(/^inset\(\s*([\d.]+)%/);
		return !!inset && parseFloat(inset[1]) >= 50;
	};

	const hidden = (el) => {
		const cs = getComputedStyle(el);
		if (cs.display === 'contents') return false;  // no box of its own, its children are checked one by one
		if (!el.checkVisibility({opacityProperty: true})) return true;  // display:none or opacity 0, here or above
		if (clipped(cs)) return true;
		const r = el.getBoundingClientRect();
		if (/hidden|clip/.test(cs.overflowX + cs.overflowY) && (r.width <= 1 || r.height <= 1)) return true;  // screen-reader-only
		// Moved off the page. A box with no height or width does not count: its content can still spill onto the page.
		return r.width > 0 && r.height > 0 && (r.right <= 0 || r.bottom <= 0);
	};

	// The text a form control shows on screen, or null for an element that is not a form control.
	const controlText = (el) => {
		if (el.tagName === 'SELECT') {
			const opts = [...el.options];
			if (el.multiple || el.size > 1) return opts.map(o => o.text).join('\n');  // an open list box
			return el.selectedIndex >= 0 ? opts[el.selectedIndex].text : '';
		}
		if (el.tagName === 'TEXTAREA') return el.value || el.placeholder;
		if (el.tagName !== 'INPUT') return null;
		switch (el.type) {
			case 'submit': return el.value || 'Submit';
			case 'reset': return el.value || 'Reset';
			case 'button': return el.value;
			case 'image': return el.alt;
			case 'password': return el.placeholder;
			case 'checkbox': case 'radio': case 'file': case 'range': case 'color': case 'hidden': return '';
			default: return el.value || el.placeholder;
		}
	};

	const pseudoText = (el, which) => {
		const ps = getComputedStyle(el, which);
		if (ps.display === 'none' || ps.visibility === 'hidden' || parseFloat(ps.opacity) === 0) return null;
		const quoted = ps.content.match(/^"([\s\S]*)"$/);
		if (!quoted) return null;  // none, normal, counters, images
		const text = quoted[1].replace(/\\"/g, '"').replace(/[-]/g, '').trim();  // drop icon-font glyphs
		return text ? {text, display: ps.display} : null;
	};

	const textSpan = (text, display = 'inline') => {
		const span = document.createElement('span');
		span.style.display = display;
		span.textContent = ' ' + text + ' ';
		return span;
	};

	// Read everything from the page as rendered, then change it, so no change shifts a later measurement.
	const all = [...body.querySelectorAll('*')];
	const toHide = new Set(all.filter(hidden));
	const shown = all.filter(el => !toHide.has(el));
	const controls = shown.map(el => [el, controlText(el)]).filter(([, t]) => t !== null);
	const noPseudo = /^(INPUT|SELECT|TEXTAREA|OPTION|IMG|BR|HR|IFRAME|VIDEO|AUDIO|CANVAS)$/;  // never render ::before/::after
	const pseudos = shown.filter(el => !noPseudo.test(el.tagName))
		.flatMap(el => ['::before', '::after'].map(w => [el, w, pseudoText(el, w)])).filter(([, , p]) => p);

	for (const [el, which, p] of pseudos) {
		const span = textSpan(p.text, p.display);
		which === '::before' ? el.prepend(span) : el.append(span);
	}
	for (const [el, text] of controls) el.replaceWith(textSpan(text || ''));
	for (const el of toHide) el.style.setProperty('display', 'none', 'important');

	const alts = [...document.images].filter(img => {
		const r = img.getBoundingClientRect();
		return img.checkVisibility({opacityProperty: true, visibilityProperty: true}) && r.width > 1 && r.height > 1;
	}).map(img => (img.alt || '').trim()).filter(Boolean);
	const text = body.innerText;
	return alts.length ? text + '\n\nImage descriptions: ' + alts.join('; ') : text;
}"""


def clean(text):
	text = re.sub(r"[ \t ]+", " ", text)
	text = re.sub(r" *\n[ \n]*", "\n", text)
	return text.strip()


def extract_text(page, html_path):
	# Only load local files. Blocking web requests keeps runs fast and the same every time.
	page.route("**/*", lambda route: route.continue_() if route.request.url.startswith("file:") else route.abort())
	page.goto(pathlib.Path(html_path).resolve().as_uri(), wait_until="load")
	return clean(page.evaluate(EXTRACT_JS))


def main():
	snapshot_download("SALT-NLP/Design2Code", repo_type="dataset", local_dir=DATA, allow_patterns=["*.html", "*.png", "*.jpg"])
	paths = sorted(DATA.glob("*.html"), key=lambda p: int(p.stem))
	assert len(paths) == 484, f"expected 484 pages, found {len(paths)}"

	rows = []
	with sync_playwright() as p:
		browser = p.chromium.launch()
		for i, path in enumerate(paths, 1):
			page = browser.new_page(viewport=VIEWPORT)
			text = extract_text(page, path)
			page.close()
			rows.append({"id": path.stem, "source": text[:MAX_CHARS], "chars": len(text), "truncated": len(text) > MAX_CHARS})
			if i % 50 == 0:
				print(f"{i}/{len(paths)}")
		browser.close()

	OUT.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
	chars = sorted(r["chars"] for r in rows)
	print(f"wrote {len(rows)} pages to {OUT}")
	print(f"characters: min {chars[0]}, median {chars[len(chars) // 2]}, max {chars[-1]}")
	print(f"truncated at {MAX_CHARS}: {sum(r['truncated'] for r in rows)}")
	print(f"under 100 characters: {sum(c < 100 for c in chars)}")


if __name__ == "__main__":
	main()
