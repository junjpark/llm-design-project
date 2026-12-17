"""Style tracks of a page set: color pixels, color roles, typography, interaction, decoration.

Usage:
	python -m src.style --pages data/design2code --renders data/renders/human

One browser pass per ok page in RDIR/render.jsonl that is not yet in RDIR/style.jsonl; each record is appended and
flushed, so a crash loses nothing and a rerun continues. Then every track's vectors are rebuilt from the whole log:
RDIR/{color,color_roles,typography,interaction,decoration}.npz (`ids`, `vecs`, `metric`), plus RDIR/<id>_mask.png.
The log holds raw facts (hex colors, px, raw font-family strings, color quantiles); every policy (bin edges, font
rules, weights) lives in the constants and vector functions below, so changing one never reopens a browser.

Load order matters: freeze the page's clock and Math.random, load, take the color screenshot A, swap every
rick.jpg for a color-inverted copy, take screenshot B, and only then insert the underline rule and read styles.
Pixels that differ between A and B inside a swapped element's box are exactly what rick.jpg painted; they, and the
boxes of <iframe> and <video> (which cannot load offline), are dropped from the color data. Everything else stays.

Colors are CIELAB quantiles along 64 fixed random directions, so the Euclidean distance between two color vectors is
the sliced-Wasserstein-2 distance. Histogram-style blocks hold square roots of shares (unit length) and a track's
blocks are joined with equal weight, so cosine and Euclidean both read as differences between shares.
Typography has a font shape block (tag files configs/font_tags.csv, font_tags_extra.csv, font_shape_extra.csv, rows of family,
axis, tag, score; shape groups only) and a font mood block (configs/font_moods.csv, scores 0-100, from src.font_moods) of equal
weight; until every identifiable font has both, typography.npz is not written and the missing families are printed.
Design: style_design.md. Method: STYLE_METHODS.md."""
import argparse, csv, functools, io, json, math, pathlib, re, time
import numpy as np
from PIL import Image, ImageOps
from playwright.sync_api import sync_playwright
from src.render import SETTLE_JS, serve_locally, VIEWPORT, TIMEOUT_MS, WIDTH, PLACEHOLDER

MAX_HEIGHT = 3292                    # tallest human page; the color screenshot stops here
UNDERLINE_RULE = ":where(a){text-decoration:none}"
N_DIRS, N_LEVELS, SEED = 64, 32, 0   # one seed for every page and set (also seeds the page's Math.random)
FIXED_EPOCH = 1_767_225_600_000      # ms, 2026-01-01 UTC: the page clock's start on every load
SWAP_WAIT_MS = 3000                  # longest wait for the swapped images
SIZE_EDGES = [12, 14, 16, 18, 24, 32, 48]          # px
WEIGHT_EDGES = [400, 500, 600, 700]                # light, regular, medium, semibold, bold
LS_EDGES = [-0.005, 0.005, 0.05]                   # em
LH_EDGES = [1.2, 1.4, 1.6, 1.8]                    # em, plus its own "normal" bin (line-height not set)
RADIUS_EDGES = [1, 5, 13]                          # 0, 1-4, 5-12, 13+ px
CONTRAST_EDGES = [3, 4.5, 7, 12]                   # WCAG ratio
COLOR_BINS = 41                                    # chroma < CHROMA_MIN: 5 lightness bins; else 12 hue sectors x 3 lightness bins
CHROMA_MIN, GRAY_L_EDGES, COLOR_L_EDGES = 12, [20, 40, 60, 80], [40, 70]
ICON_FONTS = ("fontawesome", "materialicons", "materialsymbols", "glyphicons", "icomoon", "ionicons", "bootstrapicons", "socicon", "socialico", "picto")
TAG_FILES = [pathlib.Path("configs/font_tags.csv"), pathlib.Path("configs/font_tags_extra.csv"), pathlib.Path("configs/font_shape_extra.csv")]
MOODS_FILE = pathlib.Path("configs/font_moods.csv")       # header family,<mood>,...; scores 0-100 (made by src.font_moods merge)
UNKNOWN_FILE = pathlib.Path("configs/font_unknown.csv")   # family, reason: names that identify no typeface
WEIGHT_SUFFIX = re.compile(r"(?:extralight|extrabold|semibold|demibold|thin|light|book|regular|(?<!new)roman|normal|medium|bold|heavy|black|italic|oblique|ltstd|ltw01|wf|web|\d\d)$")
SHAPE_GROUPS = ("Sans", "Serif", "Slab", "Script", "Monospace", "Theme")   # kept first segments of a tag path (Expressive = mood, not shape)

FREEZE_JS = f"""(() => {{
	let s = {SEED} >>> 0;
	Math.random = () => {{ s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ t >>> 15, t | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); return ((t ^ t >>> 14) >>> 0) / 4294967296; }};
}})()"""

# Swaps every place an image can come from to rick.jpg?inv (the inverted copy), then starts loading them so the
# screenshot sees them. Returns the swapped elements' boxes, the iframe/video boxes and how many loads it started;
# window.__rk.done counts the finished ones (Python polls it: the page clock is paused, so page timers never fire).
SWAP_JS = r"""() => {
	const css = el => typeof el.style?.setProperty === 'function' ? el.style : Object.getOwnPropertyDescriptor(HTMLElement.prototype, 'style').get.call(el);
	const inv = s => s.replace(/rick\.jpg(?!\?inv)/g, 'rick.jpg?inv');
	const box = el => {
		const r = el.getBoundingClientRect();
		const x0 = Math.floor(r.left + scrollX), y0 = Math.floor(r.top + scrollY);
		return [x0, y0, Math.ceil(r.right + scrollX) - x0, Math.ceil(r.bottom + scrollY) - y0];
	};
	const shown = el => { const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
	window.__rk = {done: 0};
	const loads = [], urls = new Set(), hit = new Set(), rules = [], ids = new Map(), extra = [];
	const track = p => loads.push(p.catch(() => {}).then(() => { window.__rk.done++; }));
	const preload = s => { for (const u of inv(s).match(/[^"'()\s,]*rick\.jpg\?inv/g) || []) if (!urls.has(u)) { urls.add(u); const i = document.createElement('img'); i.src = u; track(i.decode()); } };
	const PROPS = ['background-image', 'border-image-source', 'list-style-image', 'content', 'mask-image', '-webkit-mask-image'];
	for (const el of document.querySelectorAll('*')) {
		const tag = el.localName;
		if (tag === 'img' || tag === 'source' || tag === 'image' || (tag === 'input' && el.type === 'image')) {
			for (const attr of ['src', 'srcset', 'href', 'xlink:href']) {
				const v = el.getAttribute(attr);
				if (!v || !/rick\.jpg/.test(v)) continue;
				el.setAttribute(attr, inv(v));
				const host = tag === 'source' ? el.closest('picture')?.querySelector('img') : el;
				if (!host || !shown(host)) continue;
				hit.add(host);
				if (host.localName === 'img') track(host.decode()); else preload(v);
			}
		}
		const cs = getComputedStyle(el);
		for (const p of PROPS) {
			const v = cs.getPropertyValue(p);
			if (!v.includes('rick.jpg')) continue;
			css(el).setProperty(p, inv(v), 'important');
			if (!shown(el)) continue;
			hit.add(el); preload(v);
			if (p === 'list-style-image') { const [x, y, w, h] = box(el); extra.push([x - 2000, y - 1100, 2000, h + 2200]); }  // shortcut: the bullet sits outside the item's box; padded by rick.jpg's own 1920 x 1080 size
		}
		for (const ps of ['::before', '::after']) {
			const cp = getComputedStyle(el, ps);
			for (const p of PROPS) {
				const v = cp.getPropertyValue(p);
				if (!v.includes('rick.jpg')) continue;
				if (!ids.has(el)) { ids.set(el, ids.size); el.setAttribute('data-rk', ids.get(el)); }
				rules.push(`[data-rk="${ids.get(el)}"]${ps}{${p}:${inv(v)} !important}`);
				if (shown(el)) { hit.add(el); preload(v); }  // shortcut: the host's box, so a pseudo-element that overflows it is not masked; use its own rect when a page needs it
			}
		}
	}
	if (rules.length) { const s = document.createElement('style'); s.textContent = rules.join('\n'); document.head.appendChild(s); }
	return {rick: [...hit].map(box).concat(extra), frames: [...document.querySelectorAll('iframe,video')].filter(shown).map(box), total: loads.length};
}"""

# Reads computed styles and style rules; changes nothing. Each section has its own try/catch: a failure lands in
# errors[section] and the others still return. Values are raw (px, hex, raw family string), rounded to 2 decimals.
STYLE_JS = r"""() => {
	// See the frame the screenshots show, every load: Playwright's animations="disabled" finishes one-time animations
	// and cancels looping ones (its own rule, copied), but resumes the looping ones after each screenshot.
	for (const a of document.getAnimations()) {
		try { Number.isFinite(a.effect?.getComputedTiming().endTime) ? a.finish() : a.cancel(); } catch (e) {}
	}
	const out = {errors: {}};
	const r2 = x => Math.round(x * 100) / 100;
	const cv = document.createElement('canvas'); cv.width = cv.height = 1;
	const cx = cv.getContext('2d', {willReadFrequently: true});
	const cache = new Map();
	const color = s => {  // any CSS color (oklch, color-mix, names) -> sRGB hex and alpha, through a 1x1 canvas
		let c = cache.get(s);
		if (!c) {
			cx.clearRect(0, 0, 1, 1); cx.fillStyle = '#000'; cx.fillStyle = s; cx.fillRect(0, 0, 1, 1);
			const d = cx.getImageData(0, 0, 1, 1).data;
			c = {hex: '#' + [d[0], d[1], d[2]].map(v => v.toString(16).padStart(2, '0')).join(''), a: d[3] / 255};
			cache.set(s, c);
		}
		return c;
	};
	const vis = el => el.checkVisibility({checkOpacity: true, checkVisibilityCSS: true, opacityProperty: true, visibilityProperty: true});
	const run = (name, f) => { try { out[name] = f(); } catch (e) { out[name] = null; out.errors[name] = String(e).slice(0, 200); } };
	const rnd = o => Object.fromEntries(Object.entries(o).map(([k, v]) => [k, r2(v)]));
	let _els;
	const visible = () => _els ||= [...document.body.querySelectorAll('*')].filter(el => {
		if (!(el instanceof HTMLElement)) return false;
		const r = el.getBoundingClientRect();
		return r.width * r.height > 0 && vis(el);
	});
	const SIDES = [['Top', 'width'], ['Right', 'height'], ['Bottom', 'width'], ['Left', 'height']];
	const sideColor = (cs, s) => {  // the border color of a side that paints, else null
		const w = parseFloat(cs['border' + s + 'Width']), st = cs['border' + s + 'Style'];
		if (!(w > 0) || st === 'none' || st === 'hidden') return null;
		const c = color(cs['border' + s + 'Color']);
		return c.a > 0 ? {hex: c.hex, w} : null;
	};
	const fillOf = cs => { const c = color(cs.backgroundColor); return c.a > 0 && c.hex !== '#ffffff'; };
	const GRADIENT = (cs) => cs.backgroundImage.includes('gradient(');

	run('runs', () => {
		const groups = new Map(), bgMemo = new Map(), ulMemo = new Map();
		const bgOf = e => {
			if (!e) return '#ffffff';
			if (!bgMemo.has(e)) { const c = color(getComputedStyle(e).backgroundColor); bgMemo.set(e, c.a > 0 ? c.hex : bgOf(e.parentElement)); }
			return bgMemo.get(e);
		};
		const ulOf = e => {
			if (!e) return false;
			if (!ulMemo.has(e)) ulMemo.set(e, getComputedStyle(e).textDecorationLine.includes('underline') || ulOf(e.parentElement));
			return ulMemo.get(e);
		};
		const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
		const range = document.createRange();
		while (w.nextNode()) {
			const n = w.currentNode, p = n.parentElement;
			if (!p || !n.textContent.trim() || p.closest('script,style,noscript,svg') || !vis(p)) continue;
			range.selectNodeContents(n);
			let area = 0;
			for (const r of range.getClientRects()) area += r.width * r.height;
			if (!(area > 0)) continue;
			const cs = getComputedStyle(p), fs = parseFloat(cs.fontSize);
			const lh = parseFloat(cs.lineHeight);
			const run = {
				family: cs.fontFamily, size: r2(fs), weight: parseInt(cs.fontWeight) || 400,
				italic: /italic|oblique/.test(cs.fontStyle), upper: cs.textTransform === 'uppercase',
				ls: cs.letterSpacing === 'normal' ? 0 : Math.round(parseFloat(cs.letterSpacing) / fs * 1000) / 1000,
				lh: cs.lineHeight === 'normal' || !(lh > 0) ? 'normal' : r2(lh / fs),
				smallcaps: /small-caps/.test(cs.fontVariantCaps), stretch: parseFloat(cs.fontStretch) || 100,
				underline: ulOf(p), align: cs.textAlign, link: !!p.closest('a'), color: color(cs.color).hex, bg: bgOf(p),
			};
			const key = JSON.stringify(run);
			if (groups.has(key)) groups.get(key).area += area; else groups.set(key, {...run, area});
		}
		return [...groups.values()].map(g => ({...g, area: r2(g.area)}));
	});

	run('boxes', () => {
		const W = window.innerWidth, docH = document.documentElement.scrollHeight;
		const b = {area: 0, radius: {}, box_shadow: 0, text_shadow: 0, gradient: 0, border: 0, fill: 0};
		const bands = [];
		for (const el of visible()) {
			const r = el.getBoundingClientRect(), area = r.width * r.height, cs = getComputedStyle(el);
			b.area += area;
			let rad = 0;
			for (const c of ['TopLeft', 'TopRight', 'BottomRight', 'BottomLeft'])
				for (const t of cs['border' + c + 'Radius'].split(' ')) rad = Math.max(rad, t.endsWith('%') ? parseFloat(t) / 100 * r.width : parseFloat(t) || 0);
			const k = String(Math.round(Math.min(rad, Math.min(r.width, r.height) / 2)));
			b.radius[k] = (b.radius[k] || 0) + area;
			if (cs.boxShadow !== 'none') b.box_shadow += area;
			if (cs.textShadow !== 'none') b.text_shadow += area;
			const grad = GRADIENT(cs), fill = fillOf(cs);
			if (grad) b.gradient += area;
			if (fill) b.fill += area;
			if (SIDES.some(([s]) => sideColor(cs, s))) b.border += area;
			if (r.width >= 0.9 * W && (grad || fill)) bands.push([Math.max(0, r.top + scrollY), Math.min(docH, r.bottom + scrollY)]);
		}
		bands.sort((x, y) => x[0] - y[0]);
		let px = 0, end = -Infinity;
		for (const [y0, y1] of bands) { if (y1 > Math.max(y0, end)) px += y1 - Math.max(y0, end); end = Math.max(end, y1); }
		return {...rnd(b), radius: rnd(b.radius), band_px: r2(px)};
	});

	run('colors', () => {
		const c = {background: {}, border: {}, gradient: {}, button: {}};
		const add = (k, hex, v) => { c[k][hex] = (c[k][hex] || 0) + v; };
		for (const el of visible()) {
			const r = el.getBoundingClientRect(), area = r.width * r.height, cs = getComputedStyle(el);
			const bg = color(cs.backgroundColor);
			if (bg.a > 0) add('background', bg.hex, area);
			for (const [s, len] of SIDES) { const sc = sideColor(cs, s); if (sc) add('border', sc.hex, sc.w * r[len]); }
			if (GRADIENT(cs)) {
				const stops = (cs.backgroundImage.match(/(?:rgba?|hsla?|hwb|lab|lch|oklab|oklch|color)\([^)]*\)/g) || []).map(color).filter(s => s.a > 0);
				for (const s of stops) add('gradient', s.hex, area / stops.length);
			}
			if (bg.a > 0 && (el.matches('button, input[type=button], input[type=submit], input[type=reset], [role=button]') || (el.localName === 'a' && fillOf(cs)))) add('button', bg.hex, area);
		}
		return Object.fromEntries(Object.entries(c).map(([k, v]) => [k, rnd(v)]));
	});

	run('interaction', () => {
		const f = {hover: false, focus: false, motion: false, media: false, vars: false, grid: false};
		const PSEUDO_EL = /(?<!\\)::[\w-]+(\([^)]*\))?|(?<!\\):(before|after|first-line|first-letter)(?![\w-])/g;
		const DYNAMIC = /(?<!\\):(focus-visible|focus-within|target-within|visited|hover|focus|active|target)(?![\w-])/g;  // longest first
		const EMPTY = /:(not|is|where|has)\((\s|,)*\)/g;
		const scan = (s, stops) => {  // split at the stop characters that are not inside quotes, brackets or escapes
			const parts = []; let cur = '', depth = 0, q = '';
			for (let i = 0; i < s.length; i++) {
				const c = s[i];
				if (c === '\\') { cur += c + (s[++i] || ''); continue; }
				if (q) { if (c === q) q = ''; }
				else if (c === '"' || c === "'") q = c;
				else if (c === '(' || c === '[') depth++;
				else if (c === ')' || c === ']') depth--;
				else if (!depth && stops.includes(c)) { parts.push([cur, c]); cur = ''; continue; }
				cur += c;
			}
			parts.push([cur, '']);
			return parts;
		};
		const repair = s => {  // an emptied compound becomes *
			const out = []; let comb = true;
			for (const [t, c] of scan(s.trim(), ' \t\n>+~')) {
				if (t) { if (!comb) out.push(' '); out.push(t); comb = false; }
				if (c.trim()) { if (comb) out.push('*'); out.push(c); comb = true; }
			}
			if (comb) out.push('*');
			return out.join(' ');
		};
		const first = part => {  // the first element a part matches, or null; one bad part counts as no match for that part only
			let s = part.replace(PSEUDO_EL, '').replace(DYNAMIC, '');
			for (let prev = ''; prev !== s;) { prev = s; s = s.replace(EMPTY, ''); }
			try { return document.querySelector(repair(s)); } catch (e) { return null; }
		};
		const nonzero = d => !!d && d.split(',').some(x => parseFloat(x) > 0);
		const named = n => !!n && n !== 'none';
		const hasVars = st => { for (let i = 0; i < st.length; i++) if (st[i].startsWith('--')) return true; return false; };
		const consider = (rule, media, reduced) => {
			const st = rule.style, parts = scan(rule.selectorText, ',').map(([p]) => p);
			const viaVar = ps => ps.some(p => st.getPropertyValue(p).includes('var('));  // longhands of a var() shorthand read ''
			const cs = () => { for (const p of parts) { const el = first(p); if (el) return getComputedStyle(el); } };
			const motion = !reduced && (nonzero(st.transitionDuration) || named(st.animationName)
				|| (viaVar(['transition', 'transition-duration']) && nonzero(cs()?.transitionDuration))
				|| (viaVar(['animation', 'animation-name']) && named(cs()?.animationName)));
			const test = {  // hover and focus need a matching part that itself has the pseudo-class; the rest are rule-level
				hover: p => /(?<!\\):hover(?![\w-])/.test(p), focus: p => /(?<!\\):focus/.test(p),
				motion: () => motion, media: () => media, vars: () => hasVars(st),
			};
			for (const k in test) if (!f[k] && parts.some(p => test[k](p) && first(p))) f[k] = true;
		};
		const visit = (rules, media, reduced) => {
			for (const rule of rules) {
				if (rule instanceof CSSKeyframesRule) continue;
				if (rule.selectorText !== undefined) consider(rule, media, reduced);
				let kids; try { kids = rule.cssRules || rule.styleSheet?.cssRules; } catch (e) {}
				if (!kids) continue;
				const m = rule instanceof CSSMediaRule;
				visit(kids, media || m, reduced || (m && /prefers-reduced-motion\s*:\s*reduce/.test(rule.media.mediaText)));
			}
		};
		for (const s of [...document.styleSheets, ...document.adoptedStyleSheets]) {
			if (s.ownerNode?.hasAttribute?.('data-probe')) continue;
			try { visit(s.cssRules, false, false); } catch (e) {}  // a sheet the page cannot read (cross-origin) is skipped
		}
		for (const el of document.querySelectorAll('*')) if (/grid/.test(getComputedStyle(el).display)) { f.grid = true; break; }
		return f;
	});
	return out;
}"""


# ---- colors: CIELAB, mask, quantiles ----

def srgb_to_lab(rgb):
	"""uint8 (n, 3) sRGB -> CIELAB D65, numpy only."""
	c = np.asarray(rgb, dtype=np.float64).reshape(-1, 3) / 255
	lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
	m = np.array([[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.0721750], [0.0193339, 0.1191920, 0.9503041]])
	xyz = (lin @ m.T) / np.array([0.95047, 1.0, 1.08883])
	f = np.where(xyz > (6 / 29) ** 3, np.cbrt(xyz), xyz / (3 * (6 / 29) ** 2) + 4 / 29)
	return np.stack([116 * f[:, 1] - 16, 500 * (f[:, 0] - f[:, 1]), 200 * (f[:, 1] - f[:, 2])], axis=1)


def directions():
	d = np.random.default_rng(SEED).normal(size=(N_DIRS, 3))
	return d / np.linalg.norm(d, axis=1, keepdims=True)


def color_quantiles(shot_a, shot_b, rick_boxes, frame_boxes):
	"""(quantiles or None if nothing is left, masked share, half-scale preview with dropped pixels magenta).
	Drop pixels where shot_a != shot_b inside any rick_boxes (x, y, w, h), and every pixel inside frame_boxes
	(iframe and video). Exact weighted quantiles over unique colors of shot_a's kept pixels."""
	a, b = np.asarray(shot_a.convert("RGB")), np.asarray(shot_b.convert("RGB"))
	assert a.shape == b.shape, f"shots differ in size: {a.shape} vs {b.shape}"
	changed = (a != b).any(axis=2)
	mask = np.zeros(a.shape[:2], bool)
	for x, y, w, h in rick_boxes:
		x, y = max(x, 0), max(y, 0)
		mask[y:y + h, x:x + w] |= changed[y:y + h, x:x + w]
	for x, y, w, h in frame_boxes:
		mask[max(y, 0):y + h, max(x, 0):x + w] = True
	shown = a.copy()
	shown[mask] = (255, 0, 255)
	preview = Image.fromarray(shown).resize((a.shape[1] // 2, a.shape[0] // 2), Image.BOX)
	share = float(mask.mean())
	kept = a[~mask].astype(np.uint32)
	if not len(kept):
		return None, share, preview
	packed, counts = np.unique((kept[:, 0] << 16) | (kept[:, 1] << 8) | kept[:, 2], return_counts=True)
	rgb = np.stack([packed >> 16, (packed >> 8) & 255, packed & 255], axis=1)
	proj = srgb_to_lab(rgb) @ directions().T                       # (unique colors, N_DIRS)
	order = np.argsort(proj, axis=0)
	cum = np.cumsum(counts[order], axis=0) / counts.sum()
	levels = (np.arange(N_LEVELS) + 0.5) / N_LEVELS
	q = [np.take(proj[:, d][order[:, d]], np.minimum(np.searchsorted(cum[:, d], levels), len(counts) - 1)) for d in range(N_DIRS)]
	return np.round(np.concatenate(q), 1).tolist(), share, preview


# ---- one page ----

@functools.cache
def inverted():
	"""The placeholder with every pixel color-inverted, same 1920 x 1080 size, so swapping moves no layout."""
	buf = io.BytesIO()
	ImageOps.invert(Image.open(PLACEHOLDER).convert("RGB")).save(buf, "PNG")
	return buf.getvalue()


def route(r):
	"""rick.jpg?inv gets the inverted placeholder; everything else is render.serve_locally (which strips the query)."""
	if r.request.url.endswith("rick.jpg?inv"):
		return r.fulfill(body=inverted(), content_type="image/png")
	return serve_locally(r)


def grab(page, height):
	png = page.screenshot(full_page=True, clip={"x": 0, "y": 0, "width": WIDTH, "height": min(height, MAX_HEIGHT)}, animations="disabled")
	return Image.open(io.BytesIO(png)).convert("RGB")


def err(e):
	return f"{type(e).__name__}: {str(e)[:200]}"


def extract(browser, html_path, mask_path=None):
	"""One page -> a style.jsonl record (without id). No wireframe is made here. Order: freeze the clock and
	Math.random, goto, height, SETTLE_JS, screenshot A, SWAP_JS, screenshot B, then the underline rule and STYLE_JS.
	Saves the half-scale mask preview to mask_path. Never raises: a load failure goes to record["error"], a failure
	inside one section to record["errors"][section]. "masked" is the share of the screenshot's pixels dropped (0 to 1)."""
	rec = {"error": None, "errors": {}, "height": 0, "masked": None, "color": None, "runs": None, "boxes": None, "colors": None, "interaction": None}
	page = browser.new_page(viewport=VIEWPORT)
	try:
		page.add_init_script(FREEZE_JS)
		page.clock.install(time=FIXED_EPOCH)
		page.clock.pause_at(FIXED_EPOCH + 1000)  # paused through the load, so no timer or frame fires at a real-time-dependent moment
		page.route(re.compile(".*"), route)
		try:
			page.goto(pathlib.Path(html_path).resolve().as_uri(), wait_until="load", timeout=TIMEOUT_MS)
			rec["height"] = page.evaluate("() => Math.ceil(document.documentElement.scrollHeight)")
			assert rec["height"] > 0, "page has no height"
		except Exception as e:
			rec["error"] = err(e)
			return rec
		try:
			page.clock.run_for(2000)  # every timer and frame up to a fixed time runs, in order, then the clock stays paused
		except Exception as e:
			rec["errors"]["freeze"] = err(e)
		try:
			page.evaluate(SETTLE_JS)
			a = grab(page, rec["height"])
			swap = page.evaluate(SWAP_JS)
			t0 = time.monotonic()
			while page.evaluate("() => window.__rk.done") < swap["total"] and time.monotonic() - t0 < SWAP_WAIT_MS / 1000:
				time.sleep(0.05)  # a wait that runs out is not an error: an image that never loaded painted nothing
			rec["color"], rec["masked"], preview = color_quantiles(a, grab(page, rec["height"]), swap["rick"], swap["frames"])
			rec["masked"] = round(rec["masked"], 6)
			if mask_path:
				preview.save(mask_path)
		except Exception as e:
			rec["errors"]["color"] = err(e)
		try:
			page.evaluate("css => { const s = document.createElement('style'); s.setAttribute('data-probe', ''); s.textContent = css; document.head.prepend(s); }", UNDERLINE_RULE)
			res = page.evaluate(STYLE_JS)
			rec.update({k: res[k] for k in ("runs", "boxes", "colors", "interaction")})
			rec["errors"].update(res["errors"])
		except Exception as e:
			rec["errors"].update({k: err(e) for k in ("runs", "boxes", "colors", "interaction")})
	finally:
		page.close()
	return rec


# ---- fonts ----

def norm_family(name):
	return re.sub(r"[\s\-\"']", "", name.lower())


def family(raw):
	"""First declared family -> key; None for an icon font (run dropped). Lowercase, quotes, hyphens and spaces removed;
	applesystem, blinkmacsystemfont -> systemui; times, monospace (or nothing) -> none."""
	m = re.match(r"""\s*(?:"([^"]*)"|'([^']*)'|([^,]*))""", raw)
	# A whole stack quoted as one name ("Arial, sans-serif") is a quoting slip; its first name is the choice.
	key = norm_family(next(g for g in m.groups() if g is not None).split(",")[0])
	if any(i in key for i in ICON_FONTS):
		return None
	if key in ("applesystem", "blinkmacsystemfont"):
		return "systemui"
	return "none" if key in ("", "times", "monospace") else key


def read_tags(path):
	"""{family: {tag path: score}} from one 4-column file (family, axis, tag path, score), kept groups only. A family's
	plain rows (empty axis) win; with no kept plain row, its axis rows are averaged per tag over its axis settings (absent = 0)."""
	plain, axis, settings = {}, {}, {}
	for n, r in enumerate(csv.reader(path.open(newline="")), 1):
		try:
			if len(r) != 4:
				raise ValueError
			fam, ax, tag, score = norm_family(r[0]), r[1], r[2], float(r[3])
		except ValueError:
			raise ValueError(f"{path}:{n}: want family, axis, tag, score; got {r}") from None
		if ax:
			settings.setdefault(fam, set()).add(ax)
		if tag.strip("/").split("/")[0] in SHAPE_GROUPS:
			d = (axis if ax else plain).setdefault(fam, {})
			d[tag] = d.get(tag, 0.0) + score if ax else score
	out = {f: {t: s / len(settings[f]) for t, s in d.items()} for f, d in axis.items()}
	out.update(plain)
	return out


def read_unknown(path):
	"""Set of family keys from a 2-column file (family, reason) with a header row; a missing file is empty."""
	if not path.exists():
		return set()
	out = set()
	for n, r in enumerate(csv.reader(path.open(newline="")), 1):
		if n == 1 and r == ["family", "reason"]:
			continue
		if len(r) != 2 or not norm_family(r[0]):
			raise ValueError(f"{path}:{n}: want family, reason; got {r}")
		out.add(norm_family(r[0]))
	return out


def clean_family(f, tags):
	"""Family key (from family()) -> the key used for tags. A key that has tags is kept. Otherwise underscores are removed and
	trailing weight/style words and vendor codes (bold, light, 55, ltstd, wf, ...; not condensed) are stripped one at a time,
	never down to nothing, and the first of these keys that has tags is used. If none has tags the original key stays, so
	stripping never merges two untagged names ('arialblack' stays 'arialblack') or invents one ('helveticatext')."""
	if f in (None, "none") or f in tags:
		return f
	g = f.replace("_", "")
	while True:
		if g in tags:
			return g
		h = WEIGHT_SUFFIX.sub("", g, count=1)
		if h == g or not h:
			return f
		g = h


def font_tags():
	"""{family: shape vector} from the tag files (read_tags); tag order is the sorted kept tags in the files. Later files
	override or add families; a file that does not exist yet adds nothing. A family with no kept tags, or only zero scores, is left out."""
	fams = {}
	for path in TAG_FILES:
		if path.exists():
			fams.update(read_tags(path))
	names = sorted({t for d in fams.values() for t in d})
	vecs = {f: np.array([d.get(t, 0.0) for t in names]) for f, d in fams.items()}
	return {f: v for f, v in vecs.items() if v.sum() > 0}


def font_moods():
	"""{family: mood vector} from MOODS_FILE (header family,<mood>,...; scores 0-100); mood order is the header's. A missing
	file is empty; a family with only zero scores is left out; a malformed row raises ValueError (file:line)."""
	if not MOODS_FILE.exists():
		return {}
	rows = list(csv.reader(MOODS_FILE.open(newline="")))
	out = {}
	for n, r in enumerate(rows[1:], 2):
		try:
			if len(r) != len(rows[0]) or not norm_family(r[0]):
				raise ValueError
			v = np.array([float(x) for x in r[1:]])
			if not ((0 <= v) & (v <= 100)).all():
				raise ValueError
		except ValueError:
			raise ValueError(f"{MOODS_FILE}:{n}: want family and {len(rows[0]) - 1} scores 0-100; got {r}") from None
		if v.sum() > 0:
			out[norm_family(r[0])] = v
	return out


# ---- vectors ----

def block(w):
	"""sqrt of shares (unit length). Requires w.sum() > 0."""
	w = np.asarray(w, dtype=np.float64)
	assert w.sum() > 0, "empty block"
	return np.sqrt(w / w.sum())


def join(*blocks):
	"""Concatenate unit blocks / sqrt(len(blocks)): equal weight, unit row."""
	return np.concatenate(blocks) / math.sqrt(len(blocks))


def hist(idx, w, n):
	return block(np.bincount(idx, weights=w, minlength=n))


def yes_no(mask, w):
	return block([w[mask].sum(), w[~mask].sum()])


def color_bins(hexes):
	"""Hex colors -> bin index in the 41-bin Lab grid."""
	rgb = np.array([[int(h[i:i + 2], 16) for i in (1, 3, 5)] for h in hexes], dtype=np.uint8)
	lab = srgb_to_lab(rgb)
	chroma, hue = np.hypot(lab[:, 1], lab[:, 2]), np.degrees(np.arctan2(lab[:, 2], lab[:, 1])) % 360
	gray = np.digitize(lab[:, 0], GRAY_L_EDGES)
	return np.where(chroma < CHROMA_MIN, gray, 5 + (hue // 30).astype(int) * 3 + np.digitize(lab[:, 0], COLOR_L_EDGES))


def role_block(d):
	"""{hex: weight} -> a COLOR_BINS block plus a trailing 'none' bin that is 1 when the role is absent."""
	w = np.zeros(COLOR_BINS + 1)
	if d and sum(d.values()) > 0:
		w[:COLOR_BINS] = np.bincount(color_bins(list(d)), weights=list(d.values()), minlength=COLOR_BINS)
	else:
		w[COLOR_BINS] = 1
	return block(w)


def luminance(hexes):
	rgb = np.array([[int(h[i:i + 2], 16) for i in (1, 3, 5)] for h in hexes]) / 255
	lin = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
	return lin @ [0.2126, 0.7152, 0.0722]


def color_vector(rec):
	"""quantiles / sqrt(N_DIRS*N_LEVELS): Euclidean distance = sliced-Wasserstein-2 in Lab units."""
	if rec["color"] is None:
		return None
	return np.asarray(rec["color"], dtype=np.float64) / math.sqrt(N_DIRS * N_LEVELS)


def color_roles_vector(rec):
	"""Blocks: text color (non-link runs, by text area), background, border, gradient stops, button, contrast (WCAG of run
	color vs run bg). Each block has a trailing 'none' bin set to 1 when the role is absent."""
	if rec["runs"] is None or rec["colors"] is None:
		return None
	runs = [r for r in rec["runs"] if not r["link"]]
	text = {}
	for r in runs:
		text[r["color"]] = text.get(r["color"], 0) + r["area"]
	contrast = np.zeros(len(CONTRAST_EDGES) + 2)
	if runs:
		lf, lb = luminance([r["color"] for r in runs]), luminance([r["bg"] for r in runs])
		ratio = (np.maximum(lf, lb) + 0.05) / (np.minimum(lf, lb) + 0.05)
		contrast[:-1] = np.bincount(np.digitize(ratio, CONTRAST_EDGES), weights=[r["area"] for r in runs], minlength=len(CONTRAST_EDGES) + 1)
	if contrast.sum() == 0:
		contrast[-1] = 1
	c = rec["colors"]
	return join(role_block(text), role_block(c["background"]), role_block(c["border"]), role_block(c["gradient"]), role_block(c["button"]), block(contrast))


def typography_vector(rec, shape, moods, unknown=frozenset()):
	"""By text area: font shape, font mood, size, weight, italic, uppercase, letter-spacing, line-height (+normal), small caps,
	stretch (<100, 100, >100), underline. None if no non-icon runs. Every family but 'none' (after clean_family) must be in
	shape and moods or unknown. The shape and mood blocks are the area-weighted share of each family's scores, plus a bin for
	'no font set'; runs of an unknown family are left out of them only (all-zero blocks if every run is unknown)."""
	if rec["runs"] is None:
		return None
	runs = [(clean_family(family(r["family"]), shape), r) for r in rec["runs"]]
	runs = [(f, r) for f, r in runs if f is not None]
	if not runs:
		return None
	area = np.array([r["area"] for _, r in runs])
	col = lambda k: np.array([r[k] for _, r in runs])
	def look(vecs):
		n = len(next(iter(vecs.values()), ()))
		out = np.zeros(n + 1)
		for f, r in runs:
			if f in unknown:
				continue
			if f == "none":
				out[n] += r["area"]
			else:
				out[:n] += r["area"] * vecs[f] / vecs[f].sum()
		return block(out) if out.sum() else out
	lh = np.array([len(LH_EDGES) + 1 if r["lh"] == "normal" else np.digitize(r["lh"], LH_EDGES) for _, r in runs])
	return join(
		look(shape), look(moods),
		hist(np.digitize(col("size"), SIZE_EDGES), area, len(SIZE_EDGES) + 1),
		hist(np.digitize(col("weight"), WEIGHT_EDGES), area, len(WEIGHT_EDGES) + 1),
		yes_no(col("italic"), area), yes_no(col("upper"), area),
		hist(np.digitize(col("ls"), LS_EDGES), area, len(LS_EDGES) + 1),
		hist(lh, area, len(LH_EDGES) + 2),
		yes_no(col("smallcaps"), area),
		hist(np.sign(col("stretch") - 100).astype(int) + 1, area, 3),
		yes_no(col("underline"), area))


def interaction_vector(rec):
	"""hover, focus, motion, media, each a [yes, no] block, so a page with none is still a unit row."""
	if rec["interaction"] is None:
		return None
	return join(*[block([1, 0] if rec["interaction"][k] else [0, 1]) for k in ("hover", "focus", "motion", "media")])


def decoration_vector(rec):
	"""By element area: radius bins; [with, without] for box shadow, text shadow, gradient, border, fill; bands
	[band_px/height, rest]. None if boxes.area == 0."""
	b = rec["boxes"]
	if b is None or b["area"] <= 0:
		return None
	a = b["area"]
	pair = lambda v: block([min(v, a), max(a - v, 0)])
	band = min(b["band_px"], rec["height"])
	radius = np.bincount(np.digitize([int(k) for k in b["radius"]], RADIUS_EDGES), weights=list(b["radius"].values()), minlength=len(RADIUS_EDGES) + 1)
	return join(block(radius), *[pair(b[k]) for k in ("box_shadow", "text_shadow", "gradient", "border", "fill")], block([band, rec["height"] - band]))


# The one track list: name -> (vector function, metric). Typography is the only one that needs the font files.
TRACKS = {
	"color": (color_vector, "euclidean"),
	"color_roles": (color_roles_vector, "cosine"),
	"typography": (typography_vector, "cosine"),
	"interaction": (interaction_vector, "cosine"),
	"decoration": (decoration_vector, "cosine"),
}


def write_vectors(folder, records):
	"""Rebuild every <track>.npz from all ok records. Pages whose fn returns None leave that track (count printed).
	Typography is not written while any identifiable font lacks shape or mood scores (families printed with page counts). Also prints the
	reported-only shares: vars, grid, each interaction flag, and text alignment by area."""
	folder = pathlib.Path(folder)
	ok = sorted((r for r in records if r["error"] is None), key=lambda r: (len(r["id"]), r["id"]))
	shape, moods, unknown = font_tags(), font_moods(), read_unknown(UNKNOWN_FILE)
	missing, out_area, text_area = {}, 0.0, 0.0
	for r in ok:
		fams = [(clean_family(family(x["family"]), shape), x["area"]) for x in r["runs"] or []]
		for f in {f for f, _ in fams} - {None, "none"} - unknown:
			lack = [k for k, d in (("shape", shape), ("mood", moods)) if f not in d]
			if lack:
				missing.setdefault(f, [0, lack])[0] += 1
		out_area += sum(a for f, a in fams if f in unknown)
		text_area += sum(a for f, a in fams if f is not None)
	print(f"{len(ok)} ok pages of {len(records)}")
	print(f"text area left out of the font shape and mood blocks (unknown font names): {out_area / text_area:.2%}" if text_area else "no text area")
	for name, (fn, metric) in TRACKS.items():
		if name == "typography" and missing:
			(folder / "typography.npz").unlink(missing_ok=True)
			print(f"typography: not written, {len(missing)} families lack shape or mood scores (family: pages, lacks)")
			print("  " + ", ".join(f"{f}: {n} ({' and '.join(l)})" for f, (n, l) in sorted(missing.items(), key=lambda kv: (-kv[1][0], kv[0]))))
			continue
		vecs = {r["id"]: fn(r, shape, moods, unknown) if name == "typography" else fn(r) for r in ok}
		vecs = {i: v for i, v in vecs.items() if v is not None}
		print(f"{name}: {len(vecs)} pages, {len(ok) - len(vecs)} left out")
		if vecs:
			np.savez(folder / f"{name}.npz", ids=np.array(list(vecs)), vecs=np.stack(list(vecs.values())).astype(np.float32), metric=np.array(metric))
	have = [r["interaction"] for r in ok if r["interaction"]]
	if have:
		print("reported share of pages: " + ", ".join(f"{k} {np.mean([i[k] for i in have]):.0%}" for k in have[0]))
	align = {}
	for r in ok:
		for x in r["runs"] or []:
			k = {"start": "left", "end": "right"}.get(x["align"], x["align"])
			align[k] = align.get(k, 0) + x["area"]
	if align:
		print("text alignment by area: " + ", ".join(f"{k} {v / sum(align.values()):.0%}" for k, v in sorted(align.items(), key=lambda kv: -kv[1])))


def main():
	ap = argparse.ArgumentParser()
	ap.add_argument("--pages", required=True, help="folder of <id>.html files")
	ap.add_argument("--renders", required=True, help="folder with render.jsonl (from src.render); style.jsonl and the npz files go here")
	a = ap.parse_args()
	rdir = pathlib.Path(a.renders)
	ok = [r["id"] for r in map(json.loads, (rdir / "render.jsonl").open()) if r["ok"]]
	log = rdir / "style.jsonl"
	done = {json.loads(l)["id"] for l in log.open()} if log.exists() else set()
	todo = [i for i in ok if i not in done]
	print(f"{len(ok)} ok pages, {len(todo)} to extract -> {rdir}")
	t0 = time.monotonic()
	with sync_playwright() as p, log.open("a") as f:
		browser = p.chromium.launch()
		for n, pid in enumerate(todo, 1):
			t = time.monotonic()
			rec = {"id": pid, **extract(browser, pathlib.Path(a.pages) / f"{pid}.html", rdir / f"{pid}_mask.png")}
			f.write(json.dumps(rec) + "\n")
			f.flush()
			if rec["error"] or rec["errors"] or n % 50 == 0:
				print(f"[{n}/{len(todo)}] {pid}: {rec['error'] or rec['errors'] or 'ok'} ({time.monotonic() - t:.1f} s)")
		browser.close()
	if todo:
		print(f"extracted {len(todo)} pages in {time.monotonic() - t0:.1f} s ({(time.monotonic() - t0) / len(todo):.1f} s per page, browser start included)")
	write_vectors(rdir, [json.loads(l) for l in log.open()])


if __name__ == "__main__":
	main()
