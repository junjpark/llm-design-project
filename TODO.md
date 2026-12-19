# To-do

The plan is in [README.md](README.md). This file tracks the work. `[x]` means it already exists in the repo.

**Models (all studies):** Claude Sonnet 5.5 (API), Qwen2.5-Coder-3B-Instruct and Gemma 3 4B-it (Colab).

## How the pieces fit

Every set of pages (one model × one condition, plus the human set) goes through the same four steps:

1. **Generate** the HTML.
2. **Render once:** screenshot, wireframe, blurred screenshot, and a dump of computed styles.
3. **Embed four times:** layout, aesthetic, typography, components.
4. **Score each dimension:**
   - always: Vendi, as a % of human, with a 95% bootstrap CI. In Studies 2 and 3 this uses 1 page per prompt (100 pages), to match the human set.
   - Studies 2 and 3 (5 samples per prompt): also W (intra-prompt), A (inter-prompt) and content sensitivity (W − A) / (1 − A). W uses every same-prompt pair and A every different-prompt pair among the set's 500 pages.

So every new set costs one generation run, one render and four embedding runs.

**Two prompt sets are used:**
- **Study 1:** all N audited prompts × 1 sample.
- **Studies 2 and 3:** the same 100 prompts × 5 samples for every set, drawn at random from the audited prompts with a fixed seed.

## Page budget

N = number of prompts in Study 1 (449 if we keep the audited set; see decisions). Every Studies 2–3 set is 100 × 5 = 500 pages.

| Study | Sets | Pages | Already have | New |
| --- | --- | --- | --- | --- |
| 1 | 3 models | 3 × N = 1,347 | all (Part 0 batch 1) | 0 |
| 2 | 3 models | 3 × 500 = 1,500 | samples 1–2 (Part 0 batches 1–2) | 900 |
| 3: temperature | Qwen, Gemma (Sonnet takes no temperature) × 3 values | 2 × 3 × 500 = 3,000 | default value = Study 2 | 2,000 |
| 3: top_p | Qwen, Gemma (Sonnet rejects non-default top_p) × 3 values | 2 × 3 × 500 = 3,000 | default value = Study 2 | 2,000 |
| 3: design instruction | 3 models × 3 levels (none, nudge, brainstorm) | 3 × 3 × 500 = 4,500 | none = Study 2 | 3,000 |

About 8,000 new pages. Sonnet pages cost money.

## 0. Decide first

- [ ] **484 or 449 prompts for Study 1.** The design doc says 484; the audit dropped 33 error/status pages and 2 failed prompts, and all existing pages use 449.
- [x] **Temperature and top_p values:** temperature 0.7, 1.0, 1.3 and top_p 0.8, 0.95, 1.0; 1.0 is the Study 2 level of both (2026-12-14, `quality/study3_sampling.md`).
- [x] **Sonnet:** Sonnet 5.5 rejects non-default temperature and top_p (checked 2026-12-14), so it skips both rows.
- [ ] **Bootstrap unit:** resample prompts, not pages, so all samples of a prompt stay together.
- [ ] **Matched page counts:** how to subsample when two sets differ in size (e.g. pooled vs single model).
- [x] **Broken pages:** keep the rating and report every number with all pages and broken-free (broken-free is interpreted). Study 1 drops a broken brief from every set; Studies 2–3 drop single pages, with a common brief set and a 50-brief minimum: `quality/study23_broken_rule.md`, approved 2026-12-19.

## 1. Prompts

- [x] Download Design2Code (`src/get_design2code.py`)
- [x] Write and audit the content-only prompts (`briefs/design2code_v4.jsonl`, 449 pass)
- [x] Draw the 100 Studies 2–3 prompts at random from the audited set (fixed seed, saved to a file); check their page-type mix is close to the full set's (`briefs/study23_ids.txt`: the first 100 of the trial order, so `--sample 100` runs them; mix matches, chi-square p ≈ 0.5)

## 2. Pipeline (build once, run on every set)

**Render** (one pass per page, so a page is never rendered twice)
- [x] Screenshot and wireframe (`src/render.py`)
- [ ] Blurred above-the-fold screenshot, for aesthetic
- [ ] Computed styles of every visible element saved to JSON, for typography and components

**Embed** (one script per dimension, all writing the same `ids, vecs` format so scoring doesn't care which dimension)
- [x] Layout: DINOv2 on the wireframe (`src/embed.py`)
- [ ] Aesthetic: DINOv2 or SigLIP on the blurred screenshot + CIELAB palette; decide how to combine the two
- [ ] Typography: font families, font count, size ratios, line height, weights
- [ ] Components: share of rounded boxes and median radius, shadows, gradients, card grids, hero block, pill buttons, emoji and inline SVG, sticky nav, plus older-style blocks (tables, floats, sidebars, borders, serif text) so human pages aren't all zeros. Z-score over all pages, cosine similarity.

**Score** (extend `src/score.py`)
- [x] Vendi and paired tests against human (layout)
- [ ] Run on any dimension; report as % of human with a 95% CI at matched page counts
- [ ] Pooled Vendi across models
- [ ] W, A and content sensitivity from one similarity matrix of a set's 500 pages: W = mean over same-prompt pairs, A = mean over different-prompt pairs
  - Considered: A on 1 page per prompt (100 pages). Rejected: no time saved (the 500 pages exist for W anyway), each prompt pair is weighted equally either way, and all 500 is less noisy with no arbitrary choice of sample. See README, Study 2.
- [ ] ~~Content–design coupling: similarity of prompt content (text embedding) vs similarity of design, per dimension~~ Cut 2026-12-19 for time: humans have one page per brief, so there is no human content sensitivity; the paper states this in Limitations and compares models with each other.
- [ ] One command that runs render → 4 embeddings → scores on a set

## 3. Validity checks (before the studies)

- [ ] Make perturbed copies of ~20 human pages: recolor, shuffle sections, swap fonts, restyle cards as plain blocks. Each should move only its own dimension.
- [ ] Prompts carry the content: Vendi of visible text, LLM pages at full detail vs human
- [ ] Content sensitivity works: high on visible text, about 0 with shuffled prompt labels
- [ ] Optional: a small set of recent human pages

## 4. Study 1: Is there a gap?

- [x] N prompts × 1 sample for each model (Part 0 batch 1)
- [ ] Render and embed human + 3 model sets on all 4 dimensions
- [ ] Vendi per dimension as % of human
- [ ] Pool the 3 models and compare with each single model
- [ ] ~~Content–design coupling for human and each model (also the human comparison for Study 2)~~ Cut 2026-12-19, see section 2.

## 5. Study 2: Why is there a gap?

- [ ] **Qwen first:** generate samples 3–5 for the 100 prompts (`--batch 3` to `5`; samples 1–2 are Part 0 batches 1–2), render, embed, score
- [ ] **Precision check:** if the content sensitivity CI is too wide to tell models or settings apart, raise the samples per prompt for every set before going on
- [ ] Sonnet and Gemma: samples 3–5, render, embed
- [ ] W, A, content sensitivity and Vendi per model per dimension
- [ ] ~~Compare with human content–design coupling~~ Cut 2026-12-19, see section 2.

## 6. Study 3: Can the gap be closed?

Every set is the 100 prompts × 5 samples. For each lever × level × model: generate → render → 4 embeddings → Vendi (% of human) and content sensitivity. The default level of each lever is the Study 2 set.

- [ ] Temperature (0.7, 1.3) and top_p (0.8, 0.95), Qwen and Gemma: check stage passed all gates (2026-12-14, `quality/study3_sampling.md`); approve the doc, run the 4,000-page full runs (notebook cell 13), then violations, retry, render and broken rating
- [ ] Design instruction: approve `quality/study3_design_instruction.md`, run its 20-brief check stage, then all 3 models at the nudge and brainstorm levels (none = Study 2)
- [ ] Results table: lever × level × model × dimension; compare models at the same level

## 7. Write-up

- [ ] Results table and plot per study
- [ ] Limitations: older Design2Code sites, small open models, LLM raters for the prompt audit, no human level for content sensitivity (humans have one page per brief; the coupling stand-in was cut 2026-12-19)
