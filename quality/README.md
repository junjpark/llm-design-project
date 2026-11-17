# Quality rating of the human pages

This rating lets Part 0 compare the AI pages with only the well-made human pages. See "Quality-matched comparison" in the plan doc.

## Files

- `data/review/<order>_<id>/` holds one folder per page: the screenshot (`<id>.png`), the page itself (`<id>.html`), and the placeholder image the page needs (`rick.jpg`). `python -m src.make_quality_review` builds these from `data/design2code/`. The folders are not in git, so share them through the project's Google Drive folder.
- `quality/rater_A.csv` and `quality/rater_B.csv` are the rating sheets, 257 pages each.

The pages are in a random order (seed 4902), so neither rater sees them sorted by site. Pages 1 to 30 are on both sheets (`shared` = `yes`). We use them to measure agreement. Pages 31 to 484 alternate between the two raters.

## Labels

Write one label per page in the `label` column, exactly as shown. Add a short note when the choice was hard.

Decide in this order: first check for `broken`, then count the markers.

| Label | Use it when |
| --- | --- |
| `broken` | The screenshot does not show a deliberate layout: a whole section is missing or collapsed, a large area is empty where content should be, blocks overlap or are cut off, styles are missing, or an image placeholder is blown far past its slot (for example a logo rendered as a block taller than the screen). Also `broken` when page text promises content that is not there ("listings below" with nothing below), since the brief will ask for it and the page would fail its own brief. |
| `dated` | Not `broken`, and 2 or more of the markers below. |
| `professional` | Not `broken`, and 0 or 1 of the markers below. It can be simple. |

We judge layout, not content: the wireframe step hides all text and images, so odd or missing words only matter when they leave a hole in the layout.

AI pages only: a page the model refused to write counts as `broken` without rating. Its log line in `pages.jsonl` has `finish_reason` `refusal`, and its HTML file is empty. Like any broken page, it drops its brief from every set in the broken-free check. Decided 2026-11-17 for page 2293, a Facebook login form that Sonnet 5.5 refused in every batch.

A minimal page whose CSS loaded (a set font, colored headings or links) is not `broken`, even when it is one plain column with the menu as a bullet list. Decided 2026-11-17, after the v3 and v4 blind ratings split on such Gemma pages.

### Dated markers

1. Bevelled or gradient buttons, glossy tabs (the Web 2.0 or jQuery UI look).
2. Heavy or nested borders around every section, boxes inside boxes.
3. Saturated default colors: pure blue links, bright red bold headings, ALL CAPS or "!!" promo headings.
4. No visual hierarchy: stacked text blocks with nothing that leads the eye.
5. Cramped or uneven spacing, or very small body text in dense walls.
6. Period clutter: hit counters, "best viewed in", clip-art, a column of ads or affiliate promos.

### Do not count

- The font. Every screenshot falls back to DejaVu, so no page can be judged on its typeface.
- Blue image placeholders that fit their slot. Design2Code replaced every image with one.
- A clean blank rectangle across the top, above the title or content, of any height. It is almost always a banner, logo, or menu bar drawn with a CSS background image, which Design2Code could not keep. The element is still there at its size, so the wireframe still draws its box. A blank area in the middle of the content, where the page text says something should be, still counts as `broken`.
- Old content, such as "posted 20 years ago" or "archived topic". That is content, not design.

Before rating, both raters agree on one example screenshot for each label and write its folder name here:

- `professional` example: (to fill in)
- `dated` example: (to fill in)
- `broken` example: (to fill in)

## Steps

1. Import your sheet into Google Sheets: **File, Import, Upload**, then pick your CSV.
2. Turn the `label` column into a dropdown: select the column, then **Data, Data validation**, with the criterion "Dropdown" and the options `professional`, `dated`, and `broken`. This prevents typos.
3. Rate the 30 shared pages first. Judge the screenshot. Open the HTML only if the screenshot is unclear.
4. Don't look at the other rater's sheet, any AI page, or any Vendi result while rating.
5. Compare the 30 shared labels. If you disagree on more than about 6 of them, tighten the definitions above and relabel those 30 before rating the rest.
6. When done, download your sheet as CSV (**File, Download, Comma-separated values**) and save it over your file in `quality/`.
