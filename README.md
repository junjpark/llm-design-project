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

Scores are always compared at the same number of pages and reported per dimension, as a percentage of the human score, with 95% intervals that resample briefs (half-samples for Vendi, since a brief drawn twice lowers Vendi; `quality/vendi_interval_sim.md`).

## Study 1: Is there a gap?

**Question:** Across 484 different pieces of content, are a model's pages as diverse as human pages?

- **Pages:** 484 prompts × 1 sample, default settings, for each of 3–4 models.
- **Measure:** Vendi per dimension as a percentage of the human score (*inter-prompt diversity*). Then pool all models' pages: if the pooled score is barely higher than one model's, the models share one style.
- **Result looks like:** "Model X reaches 40% of human layout diversity but 85% of color diversity; pooling models adds little."

## Study 2: Why is there a gap?

**Question:** Does the model reuse one template regardless of content, or adapt to content within a narrow range?

- **Pages:** 100 prompts × 5 samples each, default settings. The 100 are drawn at random (fixed seed) from the audited prompts, and the same 100 are used for every set in Studies 2 and 3.
- **Measure:** compare how alike same-prompt pages are (W, *intra-prompt*) with how alike different-prompt pages are (A, *inter-prompt*). Content sensitivity = (W − A) / (1 − A). W and A always come from the same set of pages; Study 1 pages are never mixed in.
  - Near 0: the design ignores content, one template plus noise.
  - Near 1: the content fully determines the design.
- **Which pages each number uses** (per model, per dimension):

  | Number | Pages |
  | --- | --- |
  | W | every same-prompt pair among the set's 500 pages (10 pairs per prompt) |
  | A | every different-prompt pair among the same 500 pages (25 pairs per pair of prompts) |
  | Vendi, % of human | 1 page per prompt (100 pages), to match the human set's 1 page per prompt |

  *Considered:* computing A on 1 page per prompt (100 pages) instead of all 500. Rejected because the 500 pages already exist for W, so it adds no generation, rendering or embedding; every pair of prompts gets equal weight; and the average is less noisy and doesn't depend on which sample is picked.
- **Broken pages:** dropped one page at a time, not by brief. W and A use the briefs with at least 2 ok pages in every model compared (87 for Study 2); Vendi uses one random ok page per brief, averaged over 200 draws, on briefs where the human page and every model's page are ok (83). Every number is reported with all pages and broken-free. Rule and counts in `quality/study23_broken_rule.md` (approved 2026-12-19).
- **Human comparison (cut 2026-12-19):** humans have one page per prompt, so W, and with it content sensitivity, cannot be computed for them. The planned stand-in, content–design coupling (do pages with similar content get similar designs?), was cut for time. Study 2 compares the models with each other, and the paper's Limitations section says there is no human level for content sensitivity.
- **Result looks like:** "Colors adapt to content, layouts don't."

## Study 3: Can the gap be closed?

**Question:** Do the settings a user controls (sampling randomness, asking for design) bring diversity closer to human levels?

| Lever | Levels | Pages |
| --- | --- | --- |
| Temperature | 0.7 · 1.0 · 1.3, top_p = 1 (values and gates in `quality/study3_sampling.md`) | the Study 2 prompts × 5 samples |
| top_p | 0.8 · 0.95 · 1.0, temperature = 1.0 | the Study 2 prompts × 5 samples |
| Design instruction | none · nudge · brainstorm (wording in `quality/study3_design_instruction.md`) | the Study 2 prompts × 5 samples |

- **Measure:** at each level, Vendi as a percentage of human (one sample per prompt vs the human pages for the same 100 prompts) and content sensitivity.
- One level of each lever is the Study 2 setup (default temperature, default top_p, no design instruction), so those pages are reused. The design instruction adds one fixed paragraph to the prompt: a request for a distinctive design (nudge), or a request to list 5 different visual directions and build direction k, where k cycles through 1 to 5 over a prompt's 5 samples (brainstorm). The paragraph is the same for every brief and names no style. It replaced a prompt-specificity lever (2026-12-14), because cutting content changes what is on the page rather than how it is designed.
- Temperature and top_p are varied separately, not crossed, since both control randomness. Models that don't allow these settings skip those rows.
- Models are compared with each other at the same level. Sonnet 5.5 rejects non-default temperature and top_p, so the design instruction is its only lever.
- **Result looks like:** "Raising temperature adds variation between samples but not between contents; asking for a distinctive design doesn't increase diversity."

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
5. Study 2, one model first, to check 100 × 5 is precise enough
6. Study 2, the other models
7. Study 3

## Repo

| Folder | What's in it |
| --- | --- |
| `src/` | the pipeline: prompts, generation, rendering, embedding, scoring |
| `briefs/` | the content-only prompts and their audits |
| `configs/`, `prompts/` | model settings and generation prompts |
| `notebooks/` | Colab runners for the open models |
| `quality/`, `handcheck/` | rating rubrics and audits |
| `tests/` | checks, run as `python -m tests.test_<name>` |

`data/` (pages, renders, vectors, ratings) is not in git. [`DATA.md`](DATA.md) says where to download it, what it holds and how to rerun the scores from it. Run everything from the repo root as `python -m src.<module>`. [`REPO_MAP.md`](REPO_MAP.md) lists every command and file. [`COST_AND_COMPUTE.md`](COST_AND_COMPUTE.md) records model revisions, hardware and API cost.
