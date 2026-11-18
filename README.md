# Do LLMs Design Alike? Measuring Web Design Diversity

**Question:** Do LLMs produce less diverse web designs than humans, given the same content?

The project is one pipeline and three studies that build on each other: **is there a gap, why, and can it be closed?** Every study uses the same data, the same design measurements and the same human baseline.

```
human pages ─┐
             ├─> render ─> design vectors ─> Vendi score per set ─> Study 1 / 2 / 3
LLM pages ───┘
```

## Setup

The human pages and the LLM pages share the same content, so any difference in design diversity comes from the model.

1. **Human baseline:** 484 real pages from Design2Code.
2. **Content-only prompts:** for each page, a prompt with its content (listed unordered) and no design information. Written by one fixed model at temperature 0 and audited for design words (color, font, layout…).
3. **Generation:** each LLM gets the same system prompt ("return one self-contained HTML file").
4. **Rendering:** Playwright, fixed viewport, all images replaced by placeholder boxes on both sides.

## Measuring design

Each page becomes one vector per design dimension. For any set of pages, the **Vendi score** of those vectors says how many distinct designs the set effectively contains.

| Dimension | Captures | Representation |
| --- | --- | --- |
| Layout | where things sit, section arrangement | wireframe of element boxes, embedded with DINOv2 |
| Aesthetic | color, density, visual style | above-the-fold screenshot (text blurred), DINOv2 or SigLIP + CIELAB palette |
| Typography | fonts and type scale | font families, font count, size ratios, line height, weights |
| Components | the recurring "LLM look" | flags: card grids, gradients, rounded corners, emoji/icons, CSS framework |

Scores are always compared at the same number of pages and reported per dimension, as a percentage of the human score, with bootstrap 95% confidence intervals.

## Study 1: Is there a gap?

**Question:** Across 484 different pieces of content, are a model's pages as diverse as human pages?

- **Pages:** 484 prompts × 1 sample, default settings, for each of 3–4 models.
- **Measure:** Vendi per dimension as a percentage of the human score (*inter-prompt diversity*). Then pool all models' pages: if the pooled score is barely higher than one model's, the models share one style.
- **Result looks like:** "Model X reaches 40% of human layout diversity but 85% of color diversity; pooling models adds little."

## Study 2: Why is there a gap?

**Question:** Does the model reuse one template regardless of content, or adapt to content within a narrow range?

- **Pages:** ~75 prompts (stratified by page type) × 8 samples each, default settings.
- **Measure:** compare how alike same-prompt pages are (W, *intra-prompt*) with how alike different-prompt pages are (A, *inter-prompt*). Content sensitivity = (W − A) / (1 − A).
  - Near 0: the design ignores content, one template plus noise.
  - Near 1: the content fully determines the design.
- **Human comparison:** humans have one page per prompt, so use content–design coupling instead: do pages with similar content get similar designs? Computed on the Study 1 pages, for humans and models alike.
- **Result looks like:** "Colors adapt to content, layouts don't."

## Study 3: Can the gap be closed?

**Question:** Do the settings a user controls (sampling randomness, prompt detail) bring diversity closer to human levels?

| Lever | Levels | Pages |
| --- | --- | --- |
| Temperature | 3 values, top_p = 1 | the Study 2 prompts × 8 samples |
| top_p | 3 values, default temperature | the Study 2 prompts × 8 samples |
| Prompt specificity | 1 sentence · key content as a list · full content | all 484 prompts × 1 sample |

- **Measure:** the Study 1 and Study 2 metrics again, at each level.
- Temperature and top_p are varied separately, not crossed, since both control randomness. Models that don't allow these settings skip those rows.
- **Result looks like:** "Raising temperature adds variation between samples but not between contents; shorter prompts don't increase diversity."

## Making sure the scores are trustworthy

These checks run once, before the studies.

- **Each dimension measures what it claims:** change only a page's colors → only the aesthetic score moves; shuffle sections → only layout moves; swap fonts → only typography moves.
- **Prompts carry the content:** at full detail, generated text should be about as diverse as human text.
- **Content sensitivity works:** text should score high; shuffled prompt labels should score about 0.
- **Known limitation:** Design2Code pages are older real sites, while LLM pages look modern. Discussed in the write-up; optionally add a small set of recent human pages.

## Order of work

1. Generate and audit the 484 content-only prompts
2. Build the rendering and feature pipeline
3. Run the validity checks
4. Study 1
5. Study 2
6. Study 3

## Repo

| Folder | What's in it |
| --- | --- |
| `src/` | the pipeline: prompts, generation, rendering, embedding, scoring |
| `briefs/` | the content-only prompts and their audits |
| `configs/`, `prompts/` | model settings and generation prompts |
| `notebooks/` | Colab runners for the open models |
| `quality/`, `handcheck/` | rating rubrics and audits |
| `tests/` | checks, run as `python -m tests.test_<name>` |

`data/` (pages, renders, scores) is not in git; it lives in the shared Google Drive. Run everything from the repo root as `python -m src.<module>`. [`REPO_MAP.md`](REPO_MAP.md) lists every command and file.
