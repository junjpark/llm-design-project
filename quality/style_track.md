# Style track: are AI pages less varied in design, not only in layout?

**Superseded on 2026-11-19 by `STYLE_METHODS.md` at the repo root. Kept for history.**

**Status: draft, 2026-11-18. Not fixed.** It becomes fixed when both partners approve it, before any style diversity number is computed. After that, changes go in dated notes at the end, as in `quality/path2_criteria.md`.

## Question

Part 0 found that AI pages are less varied than human pages in **layout**: where text, images and controls sit, measured on gray wireframes. The wireframe removes everything else a designer decides: colors, type, decoration, and the named parts of a page (navigation, hero, card grid). This track asks whether AI pages are also less varied in those.

We do not favor any answer. "AI pages are less varied in style", "no difference" and "AI pages are more varied in style" are all results.

## Why a separate track, not a new main measure

- Part 0's measure was fixed before any results. It stays the main result; style is reported next to it, never mixed into one number.
- Normal screenshots are not a fair basis for one combined score. The human pages lost their CSS background images and web fonts in Design2Code's capture, and every image on both sides is the same blue box (`data/design2code/rick.jpg`, solid RGB 0, 0, 254). Each dimension below handles these gaps on its own terms.
- Separate dimensions also say *what* is homogenized ("same three fonts", "same nav plus hero template"), which one score cannot.

## Dimensions

Each page gets one feature vector per dimension. Every vector is built from proportions and made unit length (square roots of proportions, so cosine similarity is the Bhattacharyya coefficient). When a vector joins several blocks, each block is made unit length and the joined vector is divided by the square root of the number of blocks, so every block weighs the same. The vectors then go through the same Vendi and pair-distance scoring as Part 0.

### 1. Color

**Source:** the normal screenshot `<id>.png` that `src/render.py` already saved (top 1280 × 2048 px).

**Mask:** pixels that are image areas on the wireframe `<id>_wf.png` (the media gray `#8a8a8a`) are dropped, on both sides. That removes the blue boxes and every CSS background-image element: blank on human pages, possibly filled on AI pages. Any leftover pure-blue placeholder pixels are dropped too.

**Feature:** the share of the remaining pixels in each color bin, in CIELAB space, 6 L × 7 a × 7 b bins with soft (trilinear) assignment, so near colors in neighboring bins still match.

**Secondary (reported, not a finding rule):** the accent palette, the same histogram over only the colorful pixels (chroma above 15). White and gray backgrounds dominate the main histogram; the accent palette shows brand-color choices.

### 2. Typography

**Source:** computed styles of every visible text element in the top 2048 px, weighted by text area, read in a new Playwright pass with the renderer's settings.

**The font-family problem.** Our generation prompt (`prompts/instruct.txt`) tells models "do not load fonts ... from anywhere else", so AI pages can use only system fonts. Human pages are not limited this way: 298 of 484 declare `@font-face`, 155 load Google Fonts, and their most declared families include Roboto, Open Sans, Montserrat, Source Sans Pro and EB Garamond. Comparing font *names* would mostly measure our prompt, so names are reported descriptively only.

**Feature (blocks):**
- Font category of the declared family: sans, serif, mono, display or script. A lookup table maps the families seen; a family not in the table falls back on the stack's generic keyword, else sans.
- Size scale: share of text area in size bins (px): under 12, 12–13, 14–15, 16–17, 18–23, 24–31, 32–47, 48 and up.
- Weight: 300 or lighter, 400, 500–600, 700 or heavier.
- Uppercase: share of text in `text-transform: uppercase`.

**Descriptive:** the 10 most used declared families per set, and the number of distinct families per set.

### 3. Decoration

**Source:** the same computed-style pass, visible elements in the top 2048 px, weighted by element area.

**Feature (blocks):**
- Corner radius: 0, 1–4, 5–12, 13 px and up (includes pills).
- Box shadow: yes or no.
- Gradient background: yes or no.
- Visible border: yes or no.
- Filled background (not white, not transparent): yes or no.
- Section bands: share of page height covered by full-width elements (at least 90% of the window width) with a filled background. These bands are lost in the wireframe.

### 4. Structure (the named parts of a page)

**Source:** element positions and sizes after layout, from the same pass. Positions, not markup, so a `<table>` layout and a flexbox layout that look the same get the same answer. Uses the **full page**, not only the top 2048 px, so footers count.

**Feature (one-hot blocks):**
- Navigation: top bar, left column, right column, none, other. A navigation is a `<nav>` element, or a cluster of 4 or more links in one row or column.
- Hero: a block in the first 720 px, at least 90% of the window wide and 300 px tall, holding an image or text of 32 px or more. Yes or no.
- Main columns: 1, 2, 3 or more side-by-side content columns in the main area.
- Card grid: 3 or more sibling blocks of about the same size (within 10%) in a row. Yes or no.
- Sidebar that is not navigation: yes or no.
- Footer: a full-width block at the end of the page, with links or small text. Yes or no.

**Template share (descriptive):** the share of pages per set with top navigation, a hero, a card grid of 3 or more, and a footer, the "standard template" that the Path 1 prompt ladder names.

**Hand check before use:** a partner labels 40 pages (20 human, 20 AI, mixed, shown without set names) for navigation position, hero, columns and card grid. Each attribute must match the hand labels on at least 34 of 40 (85%), or it is dropped. If several fail, a vision model labeller is considered, with its own two-rater check.

## Sets and briefs

- Human and all six AI sets (Sonnet, Qwen, Gemma; batches 1 and 2), on the 449 Part 0 briefs, with the same ids in every set.
- Batches are never pooled. Each finding must hold in batch 1 and batch 2 separately.
- Sonnet's refused page 2293 counts as broken, as in Part 0.

## Broken pages

Brokenness stays Part 0's layout rating; nothing is re-rated. As in Part 0, broken pages stay in the main score, and the broken-free check drops a brief from both sides when either page is broken.
- Sonnet and Gemma: the 150-brief rating, `data/renders/v4_blind/exclude_<set>.json`.
- Qwen: all 449 briefs, `data/renders/v4_blind_rest/exclude449_qwen_b<N>.json`.
- The broken-free result is the one we interpret.

## The era problem, and the quality-matched check

The human pages mix design eras, from the 2000s to 2023. A mix of eras alone makes a set more varied in style, so a style gap could mean "AI writes only modern CSS" rather than "AI converges on one look". Style claims therefore must also hold against **professional** human pages only (`quality/rater_A.csv` and `rater_B.csv`, final labels after the shared-30 agreement step).

| Overall gap | Professional-only gap | Reading |
| --- | --- | --- |
| Yes | Yes | AI pages converge in style. |
| Yes | No | The gap is at least partly the human set's mix of eras. |
| No | No | No evidence of style homogenization on this dimension. |
| No | Yes | Report as found; it needs a closer look before any claim. |

This check needs rater B's labels. Until then only the overall results exist, and the report says so.

## Measures and decision rules

- Per dimension: Vendi score (main) and mean pair distance (check), paired differences from human, 2,000-sample paired bootstrap intervals and paired permutation p, with `src/score.py` as in Part 0.
- A finding needs both measures in the same direction, p < 0.05, in both batches, on the broken-free check.
- Fewer than 100 briefs left in a comparison: "inconclusive", not "no difference".
- All results are reported, for every dimension and model, whether or not they are findings. With 4 dimensions and 3 models there are 12 comparisons; the two-batch rule guards against one-off results, and no dimension is dropped after seeing its numbers.

## Checks before any diversity number

1. **Repeatable:** extracting the same page twice gives identical features.
2. **Masks:** on 10 pages per set, the masked color screenshot is checked by eye; image areas are gone, nothing else is.
3. **Separate from layout:** change only one page's CSS colors; its color vector must move while its DINOv2 wireframe cosine stays near 1. We also report the correlation between each style dimension's pair distances and the layout pair distances; a near-perfect correlation would mean the dimension adds nothing.
4. **Structure hand check** as above.

## For the demo (descriptive, no tests)

- A palette strip per set: the most common colors, as swatches.
- Top fonts per set, and the share of each font category.
- Corner-radius and shadow use per set.
- The template share per set.

## Limitations to state

- Human CSS background images are missing; they are masked on both sides, so background imagery is not compared.
- Font names cannot be compared fairly because our prompt forbade external fonts; typography is compared by category, size, weight and case.
- Computed styles are what the CSS asks for, not exactly what a person sees, and hidden elements are left out.
- Color and decoration use the top 2048 px at desktop width only; structure uses the full page.
- Structure descriptors are rules; their accuracy is the hand check's.
- The human pages were crawled in early 2023 and include older designs; the quality-matched check is the control.

## Work and cost

- `src/style.py`: one Playwright pass per page, reusing `src/render.py`'s page loading (`serve_locally`, `VIEWPORT`, `SETTLE_JS`), writing raw features to `data/style/<set>/features.jsonl`. It builds the color feature from the existing screenshots. Vectors go to `data/style/<dimension>/<set>/embeddings.npz` in the format `src/score.py` reads, so scoring needs no new code. A test file like the others.
- Pages: 449 human plus 2,694 AI. Runs locally on the Mac; no API cost.
- Human time: the 40-page structure hand check (about an hour), the mask check, and rater B's labels for the quality-matched check.
- About two days of work, with the demo on November 24 and the final report on December 4.

## Open decisions for the partners

1. In or out, and whether it must be ready for the demo or only for the final report.
2. Which dimensions. Suggested if time is short: color, typography and structure; decoration is the first to drop.
3. Whether the quality-matched check waits for rater B, or uses rater A's 257 pages as an early look (labelled as such).
4. Whether a vision-model labeller is allowed if the structure rules fail the hand check (it adds model judgment and token cost).
