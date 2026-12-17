# Style diversity methods

**Status: draft, 2026-11-19.** This doc supersedes `quality/style_track.md` (draft of 2026-11-18). It becomes fixed when both partners approve it, before anyone computes a style diversity number. Every item here is decided.

Part 0 found AI pages less varied than human pages in layout. This track asks the same question for each design component on its own: color, typography, layout, interaction, and decoration. Each component gets its own Vendi score, and layout gets two. Part 0 stays the main result, and no score is merged with another.

## Pages

- **Prompt.** Every Sonnet, Qwen, and Gemma page is generated again with `prompts/instruct_v5.txt` (v5), which lets models use any font. (`prompts/instruct.txt` keeps the text Part 0 used.) The v5 rules:

	```
	Write the whole page as a single HTML file. Put all CSS in one <style> element and any JavaScript in a <script> element. Do not link to stylesheets, scripts, or images from anywhere else, except to load fonts. For every image, use src="rick.jpg". You may use any fonts you like.
	```

	The prompt names no font or font service, says nothing about how to load a font, and sets no page-height limit. Two adversarial reviews rejected stricter wordings. One could be read as permission to load a CSS framework. The other banned inline `style=""` attributes, which appear on 24% of Sonnet, 10% of Qwen, and 18% of Gemma pages today.
- **Wordings tried.** Wording 1 (2026-11-20) lacked ", except to load fonts". Its Sonnet pilot passed both gates (0 of 60 pages loading outside assets, 0 failed, blank or cut off), but only 1 of 60 pages declared a font that does not ship with an operating system, and none loaded a web font: the ban on outside stylesheets also ruled out the usual way to load one. Wording 2 (above) adds the exception. Wording 1's pages are kept in `outputs/sonnet_v5_wording1/`.
- **Pilot.** Before the full run, generate the first 60 briefs of the trial order in batch 1 per model (`--sample 60`). The pilot uses the new pages only; no old-prompt page is used anywhere in the style track. Per model, it passes if:
	- after one retry (violation check below), at most 1 of 60 pages still loads something other than a font stylesheet;
	- at most 3 of 60 pages fail to render, come out blank, or are cut off at the token cap.

	The share of pages with inline `style=""` attributes and the share that declare a non-system font are reported, not gated. Layout and color stability are judged later, from v5 batch 1 against batch 2 at full size, as in Part 0's repeat check. If a model fails, the run stops for a decision; any prompt change reruns the pilot, and every wording tried is reported.
- **Stage 150.** After the pilot passes, each model generates the first 150 briefs in batch 1 and batch 2 (the stages nest, so these pages are part of the full run). Every track is then run end to end on them as a shakedown, with no human-versus-AI comparison: extraction repeats exactly, the masks are checked by hand, a CSS-colors-only edit moves color but not the wireframe, every track scores batch 1 against batch 2, and each track's correlation with layout is reported. Problems found here are fixed before the full run; no human-versus-AI number is computed until the full run.
	- **2026-11-20, rule overridden.** Before the partner's approval of this doc, sigma (15.98 Lab, the median pair distance of the 449 human Part 0 pages) and the stage-150 batch-1-versus-batch-2 scores were computed, and then, at the user's request, the human pages' scores on the same 150 briefs, so human and AI numbers were seen side by side before the full run (point estimates only, no paired tests). Fixed at that moment: every choice in "Implementation choices" (commit f268efd). Still open: the font tags for fonts Google Fonts lacks (so typography had no score), and how to treat Gemma's batch 1 versus batch 2 layout difference (Vendi 1.69 versus 1.79, p = 0.02; the finding rule already needs both batches).
	- **2026-11-21, font shape and mood.** Google's mood tags proved too sparse (see Typography), so font look was split into shape and mood before any typography score. The two mood raters stayed blind (their tool calls touched neither Google's tag file, the repo's data, nor each other's folder). Both built their scores from class profiles plus per-font changes. Agreement between raters ranged from 0.62 (Rugged) to 0.92 (Fancy, Futuristic), median 0.83, so all 20 moods were kept. Agreement with Google on held-out fonts was lower: median 0.58 (Opus) and 0.48 (Sonnet); on the moods Google rated for many fonts in use, 0.68 and 0.62 for Loud (69 fonts), 0.63 and 0.55 for Vintage (91), 0.33 and 0.49 for Business (52), 0.46 and 0.17 for Stiff (54). The mood block therefore reflects the raters' shared reading of each font more than Google's; this is a limitation to report. Typography then got its shakedown and human score on the same 150 briefs.
- **Violation check.** A script flags every `<link rel=stylesheet>`, `@import`, and `<script src>`. A link to a font service whose CSS holds only `@font-face` rules is allowed. A page with anything else, such as a CSS framework or an icon-font kit, is generated again once and counts as broken if it fails again.
- **Broken ratings.** The new pages get their own broken ratings, used as in Part 0.
- **Rendering.** `src/render.py` keeps its rules: no network access, and `rick.jpg` for every image.
- **Unchanged.** Part 0's results stay as computed on the old pages. Path 2 and `prompts/base.txt` stay as they are. Human links stay as Design2Code saved them, without `href`. No measure uses the browser's default link style.

## Color

- **Source.** Color comes from a full-page screenshot, cut at the smaller of the page height and 3292 px, the height of the tallest human page. The cap cuts no human page. It removes the runaway tails of AI pages, which are mostly blue placeholders and plain black text. On a long but sound page, the cap changes the histogram by at most 0.03 (L1), while two human pages differ by a median 0.43.
- **Mask.** Drop only the pixels that `rick.jpg` painted, plus the boxes of `<iframe>` and `<video>` elements, which cannot load without network access. The `rick.jpg` pixels are found in the same page load: every `rick.jpg` is swapped for a color-inverted copy of the same size and the two screenshots are compared. Inverting changes every pixel the image painted and no other pixel. Every other pixel stays, including text, buttons, or blocks in the same blue as `rick.jpg`, SVG icons, embedded images, and CSS backgrounds whose image did not load. The wireframe is not used. Padding that the page's CSS sets stays. A full-page screenshot has none of the white rows that the old 2048 px clip added.
- **Feature.** Each page is the distribution of its remaining pixels in CIELAB, stored as quantile vectors along fixed random directions, with one seed for all pages.
- **Score.** The score is Vendi on an RBF kernel of the sliced-Wasserstein distance d between every pair of pages, k = exp(−d²/(2σ²)). Close colors, such as navy and a lighter navy, count as close.
	- σ is the median human-to-human distance, computed once and used for every set.
	- Results are also reported at 0.5σ and 2σ, and a finding must hold at all three. A small σ counts differences in shade. A large σ counts only differences in broad color scheme.
	- The check measure is the mean sliced-Wasserstein distance over pairs, which does not depend on σ.
	- `src/score.py` needs a σ option for `vendi`, a mean-distance check, and a `--sigma` override.
- **Color roles.** Computed styles over the full page give text color and background color (each weighted by area), border colors, gradient stops, button colors, and the contrast of text against its background (the WCAG ratio). Link colors are left out.

## Typography

- **Source.** Playwright reads the computed styles of every visible text run on the loaded page. No screenshot is used. Each run is weighted by its painted text area, the width times the height of its letters.
- **Font.** The font is the designer's declared choice, meaning the first family in the computed `font-family` stack, whether or not the file loads. The rendered font is ignored.
	- Names are lowercased, with quotes, hyphens, and spaces removed. `-apple-system` and `BlinkMacSystemFont` become `system-ui`. Bare `Times` and `monospace` mean that no font was set. Icon fonts are dropped.
	- Fonts are compared by how they look, in two blocks of equal weight. Shape is the font's Google Fonts classification scores (0 to 100) from `tags/all/families.csv` in the `google/fonts` repo, such as Sans/Humanist, Serif/Transitional and Script/Handwritten. Mood is 20 scores such as Calm, Playful and Loud, rated for every font in use by two independent raters (see Implementation choices).
	- Why moods are not taken from Google: Google rates moods for some fonts and not others, and a missing tag means not rated, not zero. Arimo, the metric clone of Arial, carries only Vintage 20 and Loud 1, so Arial would have read as about 95% Vintage. On the stage-150 pages, 84% to 92% of Qwen and Gemma text and 35% to 46% of human and Sonnet text was in fonts with two or fewer Google tags (2026-11-21, before any typography score).
- **Other features.** Each run also records size, weight (light, regular, medium, semibold, or bold), italic, uppercase from `text-transform` only, letter-spacing and line-height in em, small caps, `font-stretch`, and underline.
- **Underline.** An underline counts only when the page's CSS sets it. Before extraction, insert `:where(a){text-decoration:none}` as the first style rule. It removes the browser's default link underline and loses to any rule the page sets. A test on 2026-11-19 confirmed this.
- **Score.** Vendi and mean pair distance run on the feature vector. The type-scale sheet image is for the demo only.

## Layout

- **Source.** The source is the 1280 × 2048 wireframe from `src/render.py`, rendered from the new pages.
- **Score.** Part 0's method applies: Vendi and mean pair distance on the DINOv2-small class token.
- **Cross-check.** A CLIP model gets the same scoring on the same wireframes. The model is UIClip (`biglab/uiclip_jitteredwebsites-2-224-paraphrased`), which was trained on web pages.
- **Structure score.** A second, separate score detects the named parts of a page from element positions after layout, over the full page. The features are navigation position, hero, number of columns, card grid, sidebar, and footer. Each feature must match a 40-page hand check on at least 34 pages, or it is dropped. DINOv2 sees two pages with the same template but different spacing as different, and the structure score sees them as the same, so it shows whether AI pages share one template. Its score is never merged with the DINOv2 score.
- **Alignment.** Text alignment is recorded per text run and reported per set, but it is not scored, because the wireframe already shows where text sits.

## Interaction

- **Source.** Playwright reads the page's style rules from `document.styleSheets`. A feature counts only if one of its rules matches an element on the page.
- **Feature.** Each page gets one yes-or-no entry each for `:hover` rules, `:focus` rules, transitions or animations, and `@media` queries. These change what a visitor experiences, so this score counts toward the design claims.
- **Score.** Vendi and mean pair distance run on that vector.
- **Reported, not scored.** CSS variables and `display: grid` change how the code is written, not what a visitor sees.

Share of Part 0 pages whose raw HTML contains each feature (batch 1, old prompt, text search):

| Feature | Human | Sonnet | Qwen | Gemma |
| --- | --- | --- | --- | --- |
| `:hover` rules | 96% | 98% | 61% | 67% |
| `:focus` rules | 74% | 83% | 0% | 0% |
| Transitions or animations | 69% | 14% | 7% | 0% |
| `@media` queries | 81% | 86% | 5% | 0% |
| CSS variables | 22% | 82% | 0% | 0% |
| `display: grid` | 12% | 68% | 2% | 1% |

## Decoration

This component carries over from the draft, with text shadow added.

- **Source.** Computed styles of visible elements, each weighted by element area, give the features.
- **Feature.** The features are corner radius, box shadow, text shadow, gradient, border, fill, and full-width bands.

## Scoring rules for every component

- **Vectors.** Histogram-style blocks hold the square roots of shares, scaled to unit length, and each block gets equal weight.
- **Measures.** Vendi (q = 1) is the main measure and mean pair distance is the check. Both are paired differences from human pages. `src/score.py` gives 2,000-sample paired bootstrap intervals and a paired permutation p.
- **Finding rule.** A finding needs both measures in the same direction, p < 0.05, both batches, and the broken-free check. Fewer than 100 briefs is inconclusive. Every result is reported.
- **Era check.** Each claim must also hold against only the human pages rated professional.
- **Checks before any number.** Extraction repeats exactly, except for a measured browser jitter: on a second extraction of all 1,352 human and stage-150 v5 pages (2026-11-20), 1,350 records were identical, and in the other two a few pixels at a `rick.jpg` edge rasterized differently, moving one color vector by 0.002 Lab and one masked share by 0.00001. After the animation fix (2026-11-24), every page with an animation and every page whose record changed (293) was extracted a second time: 287 records were identical; in five, a `rick.jpg` edge again moved the masked share (by at most 0.0001) and two color vectors (0.0096 and 0.0022 Lab); and human page 11306 recorded a page height 15 px taller, with every vector unchanged. Color vectors must repeat within 0.01 Lab; every other field must repeat exactly. A person checks the masks on 10 pages per set. Changing only a page's CSS colors moves its color vector but not its wireframe vector. Each component reports how its pair distances correlate with layout's.

## Implementation choices

The sections above say what is measured; these choices in `src/style.py` and `src/score.py` say how, and every one of them can change a score. They were fixed on 2026-11-19 and 2026-11-20, before any style number.

- **Page load.** `src/style.py` loads each page once more, separately from `src/render.py`, with the same rules (1280 px wide, no network, `rick.jpg` for every image). Before the page's scripts run, its clock is frozen and `Math.random` gets a fixed seed, so a page that draws with random numbers or timers shows the same frame on every load. Both color screenshots disable animations, and the style read sees the same frame: one-time animations are finished and looping ones are canceled, the rule Playwright's screenshots use. (Until 2026-11-24 the style read parked every animation at its start, so text that fades in read as hidden while the screenshot showed it; every set was extracted again.) Waiting for a swapped image stops after 3 s and is not an error: an image that never loaded painted nothing.
- **Errors.** A page that cannot load drops out of every track. A failure inside one part (text runs, boxes, colors, interaction, color pixels) drops the page from that part's tracks only.
- **Color pixels.** 64 random directions in CIELAB (seed 0) and 32 quantile levels per direction, stored to one decimal, scaled so that the Euclidean distance between two pages is their sliced-Wasserstein distance in Lab units.
- **Color roles.** Each role color falls into one of 41 Lab bins: chroma below 12 goes to 5 gray bins by lightness (edges 20, 40, 60, 80); everything else goes to 12 hue sectors times 3 lightness bins (edges 40, 70). A role the page lacks fills a "none" bin. Contrast bins use the WCAG edges 3, 4.5, 7 and 12; the background behind text is the nearest ancestor with an opaque color, else white.
- **Typography bins.** Size edges 12, 14, 16, 18, 24, 32, 48 px. Weight edges 400, 500, 600, 700. Letter-spacing edges -0.005, 0.005, 0.05 em. Line-height edges 1.2, 1.4, 1.6, 1.8 em, plus its own bin for `normal` (not set). `font-stretch` below, at, or above 100%.
- **Font shape.** From `configs/font_tags.csv` (the google/fonts tag file), the shape block uses the Sans, Serif, Slab, Script and Monospace subtypes and Theme (37 tags). A family's plain rows are used; a variable font with only axis rows gets their average. Fonts Google Fonts lacks take the shape tags of a named Google twin (`configs/font_tags_extra_sources.csv` gives the twin, the method and the reason). A font in use with no shape tag from Google or its twin gets shape scores from the two mood raters, averaged. Each run's shape is its family's scores as shares, weighted by text area, with one extra bin for "no font set".
- **Font mood.** Two raters, one Opus 5.5 and one Sonnet 5.5 agent, each score every font family in use on the human and v5 pages on Google's 20 moods (0 to 100), working from the font's name (and its twin for names they do not know), blind to which pages or sets use it and to each other. They calibrate on a fixed set of Google fonts that Google rated on many moods. Rules fixed before rating (2026-11-21): a mood whose two sets of scores correlate below 0.5 across fonts (Spearman) is dropped from the block; the score of each kept mood is the mean of the two raters; agreement per mood and each rater's agreement with Google, on the fonts in use that Google rated on that mood and that were not calibration fonts, are reported. The scores live in `configs/font_moods.csv`. Each run's mood is its family's scores as shares, weighted by text area, with one extra bin for "no font set".
- **Font names.** A name with no tags has underscores removed and trailing weight or style words (bold, light, regular, 55, ...) stripped, and the stripped name is used only if it has tags. A whole stack quoted as one name (`"Arial, sans-serif"`) reads as its first font. Icon fonts are dropped. Names that are not a typeface, listed with reasons in `configs/font_unknown.csv` (scrambled Typekit subset names, names a model invented such as "Rick"), leave only the font shape and mood blocks; the text area this affects is reported per set. No typography vector is written while any identifiable font lacks shape or mood scores.
- **Interaction.** Pseudo-elements and dynamic pseudo-classes are stripped longest name first, an emptied part of a selector becomes `*`, and a part that is still invalid counts as no match. Hover and focus count only when the part of the selector that has that pseudo-class matches an element. Rules inside `@media (prefers-reduced-motion: reduce)` do not count as motion. A transition or animation set through a CSS variable is read from the element's computed value.
- **Decoration.** Radius edges 1, 5, 13 px. A full-width band is an element at least 90% of the page width with a fill or gradient. Fill means a background that is not transparent and not white.
- **Scoring.** For color, sigma is the median pair distance of the 449 human Part 0 pages, computed once, recorded here, and passed with `--sigma` in every run. The correlation with layout is Spearman over every pair of pages, tied distances sharing their average rank. With its default file, `src/score.py` gives Part 0 exactly the numbers it gave before.

## Ruled out

- **The type-scale sheet through DINOv2.** A sans-to-serif swap moved cosine by 0.005, less than swapping in another page's sheet (0.015 to 0.023).
- **Font classifiers and FontCLIP.** They read the rendered face, not the designer's choice.
- **DiDE's Voronoi palette images.** Every color gets equal area.
- **SigLIP or CLIP on the screenshot for color.** The vector mixes color with layout and text.
- **LayoutLMv3.** Its vector follows the words, and each human page shares its words with the matching AI pages.
- **HTML tag counts.** They measure markup, not layout.
- **The box-grid measure listed in `HANDOFF.md`.** It was dropped on 2026-11-19.

Scratch scripts produced the numbers in this doc on 2026-11-19. Those scripts are not in the repo.
