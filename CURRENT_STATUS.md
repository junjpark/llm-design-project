# Current status: "How Diverse Are LLM-Generated Web Designs?"

> **Snapshot from 2026-12-18, kept as a log.** The report has since been written (`paper/main.tex`), and the work it lists as uncommitted has been committed. For the final results, read the paper; for the project overview, read `README.md`.

Status on 2026-12-18. This document replaces `HANDOFF.md` (2026-11-18), which describes the older "Paths 1-3" plan. Every count names the file or command it came from. Code pointers are `path:line` at the time of writing. Nothing from the 2026-12-15 to 2026-12-18 work is committed yet: run `git status` to see the uncommitted files.

Study 2's results belong to the partner who owns Study 2. This document gives Study 2's design and data status only. Study 3 reuses the Study 2 pages as its default level, and those rows appear here only as Study 3's baseline.

## Where the project stands

| Part | Pages | Ratings | Scores | Write-up |
| --- | --- | --- | --- | --- |
| Study 1: is there a gap? | Done: 449 briefs × 3 models × 2 batches | Done (AI pages in the v5 round, human pages in the v4 round) | Layout and style tracks, see [Study 1 results](#study-1-results-vendi-scores) | Not started |
| Study 2: why is there a gap? | Done: 100 briefs × 5 samples × 3 models | Done | Partner's | Partner's |
| Study 3: can the gap be closed? | Done: 8,500 generated, 8,451 rendered ok | Done, including the 20 sampling retry pages | All six tracks with half-sample intervals; sampling scored one lever per table | Not started |
| Paper (6-page ACL style) | | | | Not started: no `.tex`, `.bib` or result figures in the repo |

The main Study 1 results, broken-free, batch 1 (batch 2 agrees), model Vendi as % of human:
- All three models are less varied than human on layout (Sonnet 90.1%, Qwen 89.1%, Gemma 85.5%), typography (85.5%, 51.3%, 47.4%) and interaction (72.1%, 60.3%, 54.6%).
- Qwen and Gemma are far less varied on color (57.6%, 48.0%) and color roles (43.5%, 44.2%). Sonnet shows no color or color-roles finding.
- Decoration shows no gap for any model.

The main Study 3 results, broken-free:
- Asking for a distinctive design raises Sonnet 5.5's variety on layout, color and color roles to or above the human level (color roles under brainstorm: 140% of human [112, 165]). It also raises color, color roles and typography variety for Gemma (typography nudge +16.8 [11.2, 22.3]), and color (brainstorm) and typography for Qwen. Where variety rises, content sensitivity mostly drops: the pages follow the brief less.
- Sonnet's interaction variety falls under the brainstorm instruction, −18.8 points of human [−28.6, −9.4]. No model reaches human typography variety at any level (highest: Sonnet brainstorm, 89.6%).
- Temperature and top_p do not raise variety on layout, color, color roles, interaction or decoration. Qwen at temperature 1.3 lowers layout variety, −10.1 [−18.2, −2.0], raises typography variety, +11.0 [2.6, 19.6], and breaks 56.8% of its pages.
- top_p 0.80 makes pages follow the brief more without changing variety: content sensitivity rises on five Gemma tracks and three Qwen tracks. Temperature 1.3 does the opposite on Qwen layout and color roles and Gemma color roles and decoration.

## Contents

- [The project asks whether LLM web pages vary less than human pages, and why](#the-project-asks-whether-llm-web-pages-vary-less-than-human-pages-and-why)
  - [Research question](#research-question)
  - [Why the question is worth asking](#why-the-question-is-worth-asking)
  - [Setup](#setup)
  - [Three studies](#three-studies)
  - [How the plan changed](#how-the-plan-changed)
  - [Where the docs and the code disagree](#where-the-docs-and-the-code-disagree)
- [Pages generated and briefs used](#pages-generated-and-briefs-used)
  - [Briefs](#briefs)
  - [Prompts and configs](#prompts-and-configs)
  - [Pages](#pages)
  - [Older page sets not used by the current studies](#older-page-sets-not-used-by-the-current-studies)
  - [Commands that produce the counts](#commands-that-produce-the-counts)
- [Study 1 in detail: is there a gap?](#study-1-in-detail-is-there-a-gap)
  - [Human set: 449 Design2Code pages](#human-set-449-design2code-pages)
  - [Content-only briefs and their audit](#content-only-briefs-and-their-audit)
  - [Generation prompt: `prompts/instruct_v5.txt`](#generation-prompt-promptsinstruct_v5txt)
  - [Models and settings](#models-and-settings)
  - [Rendering](#rendering)
  - [Broken-page rating](#broken-page-rating)
  - [Measure](#measure)
- [Study 2 in detail: why is there a gap? (design and status only)](#study-2-in-detail-why-is-there-a-gap-design-and-status-only)
  - [The question](#the-question)
  - [The pages](#the-pages)
  - [The measures](#the-measures)
  - [The broken-page rule](#the-broken-page-rule)
  - [The human comparison](#the-human-comparison)
  - [Status](#status)
  - [Decision log](#decision-log)
- [Study 3 in detail: can the gap be closed?](#study-3-in-detail-can-the-gap-be-closed)
  - [Lever 1: sampling (Qwen and Gemma only)](#lever-1-sampling-qwen-and-gemma-only)
  - [Lever 2: design instruction (all three models)](#lever-2-design-instruction-all-three-models)
  - [Check stage and its gates](#check-stage-and-its-gates)
  - [Rules check and Colab retries](#rules-check-and-colab-retries)
  - [Broken-page rating](#broken-page-rating-1)
- [How design is measured: six tracks, each scored on its own](#how-design-is-measured-six-tracks-each-scored-on-its-own)
  - [What replaced the README plan](#what-replaced-the-readme-plan)
  - [The tracks at a glance](#the-tracks-at-a-glance)
  - [Layout](#layout)
  - [Color](#color)
  - [Color roles](#color-roles)
  - [Typography](#typography)
  - [Interaction](#interaction)
  - [Decoration](#decoration)
  - [Shared vector rules](#shared-vector-rules)
  - [Validity checks the tracks were built to pass](#validity-checks-the-tracks-were-built-to-pass)
- [How every score is calculated](#how-every-score-is-calculated)
  - [The Vendi score counts distinct designs](#the-vendi-score-counts-distinct-designs)
  - [sigma is fixed once per run](#sigma-is-fixed-once-per-run)
  - [Study 1: `src.score` compares paired sets](#study-1-srcscore-compares-paired-sets)
  - [Studies 2-3: `src.score23` scores five pages per brief](#studies-2-3-srcscore23-scores-five-pages-per-brief)
  - [Why Vendi intervals use half-samples](#why-vendi-intervals-use-half-samples)
  - [Commands to reproduce a table](#commands-to-reproduce-a-table)
  - [Tests](#tests)
- [Study 1 results: Vendi scores](#study-1-results-vendi-scores)
  - [What existed before this run](#what-existed-before-this-run)
  - [Pages and briefs](#pages-and-briefs)
  - [Broken-free set](#broken-free-set)
  - [Commands](#commands)
  - [How to read the tables](#how-to-read-the-tables)
  - [Batch 1, all pages](#batch-1-all-pages)
  - [Batch 1, broken-free (interpreted)](#batch-1-broken-free-interpreted)
  - [Batch 2, all pages (repeat)](#batch-2-all-pages-repeat)
  - [Batch 2, broken-free (repeat, interpreted)](#batch-2-broken-free-repeat-interpreted)
  - [Color at 0.5 sigma and 2 sigma](#color-at-05-sigma-and-2-sigma)
  - [Finding rule applied](#finding-rule-applied)
  - [Human baseline](#human-baseline)
  - [Claude Sonnet 5.5](#claude-sonnet-55)
  - [Qwen2.5-Coder-3B-Instruct](#qwen25-coder-3b-instruct)
  - [Gemma 3 4B-it](#gemma-3-4b-it)
  - [Caveats](#caveats)
- [Study 3 results: Vendi and content sensitivity](#study-3-results-vendi-and-content-sensitivity)
  - [How the tables were made](#how-the-tables-were-made)
  - [Design instruction, broken-free (main table)](#design-instruction-broken-free-main-table)
  - [Design instruction, all pages](#design-instruction-all-pages)
  - [Sampling: Vendi, broken-free (main table)](#sampling-vendi-broken-free-main-table)
  - [Sampling: content sensitivity, broken-free (main table)](#sampling-content-sensitivity-broken-free-main-table)
  - [Sampling, all pages](#sampling-all-pages)
  - [Broken rates behind the sets](#broken-rates-behind-the-sets)
  - [What the numbers say](#what-the-numbers-say)
- [Submission requirements](#submission-requirements)
  - [Deadline status](#deadline-status)
  - [Course requirements](#course-requirements)
  - [The other two PDFs](#the-other-two-pdfs)
  - [New requirement: ACL-style research paper](#new-requirement-acl-style-research-paper)
  - [Checklist for the final submission](#checklist-for-the-final-submission)
  - [Sources and fetch notes](#sources-and-fetch-notes)
- [Open issues found while writing this document](#open-issues-found-while-writing-this-document)
  - [Results and data](#results-and-data)
  - [Code and method](#code-and-method)
  - [Docs out of date](#docs-out-of-date)
  - [Submission](#submission)

## The project asks whether LLM web pages vary less than human pages, and why

### Research question

Given the same content, do LLM-built pages vary less in design than human-built pages? If so, why, and can settings a user controls close the gap? `README.md:3` states the question.

### Why the question is worth asking

LLM coding tools let people with no design training ship a site from a one-line request. The proposal cites Shin et al. (2026), who argue that this "vibe coding" may make the web look more alike. People already recognize an "LLM look": card grids, gradients, rounded corners, emoji icons (`README.md:31`).

The question is worth asking because most users ship the first page a model returns, so the model's defaults become the deployed design. The gap is also easy to claim and hard to measure. Pages can look alike because the prompts were alike. This project holds content fixed and reports broken pages, so a gap it finds belongs to the model.

### Setup

The human baseline is the 484 real pages in Design2Code. For each page, Claude Opus 5.5 wrote a content-only brief: the page's content, unordered, with no design words (`src/api_briefs.py:21`). Two raters audited the briefs, and 449 passed (`briefs/design2code_v4_audit.csv`, column `in_part0`: 449 `y`, 35 `n`). Three models build one self-contained HTML page per brief: Claude Sonnet 5.5, Qwen2.5-Coder-3B-Instruct and Gemma 3 4B-it. Playwright renders every page, with images replaced by placeholder boxes on both sides. Each page then becomes one vector per design track: layout (DINOv2 embeddings of wireframes), color, color roles, typography, interaction and decoration. The Vendi score of a set's vectors estimates how many distinct designs the set holds. Scores are reported as a percentage of the human score on the same briefs.

### Three studies

| Study | Question | Pages |
| --- | --- | --- |
| 1 | Is there a gap between model and human diversity across contents? | 449 briefs, 2 batches per model |
| 2 | Why: does a model reuse one template, or adapt to content within a narrow range? | 100 briefs (`briefs/study23_ids.txt`) x 5 samples |
| 3 | Can sampling settings or a design instruction close the gap? | the same 100 briefs x 5 samples per level |

Study 2 is the partner's study. This document does not report its results.

### How the plan changed

1. **Proposal (Oct 9).** Do newer LLMs make less diverse sites than older ones, and does training on AI-made pages cause it? It planned a cross-generation comparison and a fine-tuning study on 0% to 100% AI pages.
2. **Revised plan (Nov 16).** The instructor objected that model generations differ in more than training data, and that broken pages look "different". The plan narrowed to human versus AI on the 484 Design2Code pages (Part 0), then three paths: sampling and prompting levers (Path 1), base versus instruct models (Path 2), and fine-tuning on narrow data (Path 3, stretch).
3. **Paths 1 to 3 (Nov 17-18).** Part 0 ran and Path 2 began (`HANDOFF.md`, 2026-11-18). That plan is now history.
4. **Studies 1 to 3 (from Nov 19).** The README replaced the paths with the current three studies (commit `026ea25`, 2026-11-19). On 2026-12-14, Study 3 swapped a prompt-detail lever for the design instruction (commit `7895f0e`). Cutting content changes what is on the page, not how it is designed.

### Where the docs and the code disagree

- `README.md:18` says a fixed model wrote the briefs at temperature 0. `src/api_briefs.py:12-13` says the model runs with the API defaults.
- `README.md:39` says Study 1 uses 484 prompts and 3 to 4 models. Study 1 now uses the 449 audited briefs and 3 models.
- The README's dimension table (layout, aesthetic, typography, components) predates the style tracks in `src/style.py` and `STYLE_METHODS.md`. The track list above follows the code.

[Back to contents](#contents)

## Pages generated and briefs used

All counts come from files on disk on 2026-12-18. The commands that produce them are in the last subsection. None of these numbers is a score or a result.

### Briefs

The current brief set is `briefs/design2code_v4.jsonl`. Opus 5.5 wrote it through the Message Batches API (`src/api_briefs.py`). Its audit, `briefs/design2code_v4_audit.csv`, marks 449 of 484 briefs `in_part0 = y`. The other 35 are 33 status pages and 2 failed briefs (ids 9656 and 9948).

| File | Lines | Contents | Status |
|---|---|---|---|
| `briefs/design2code.jsonl` | 484 | v1, written by Llama 3.1 8B | Failed the audit (98 failures, `handcheck/README.md`). Record |
| `briefs/design2code_audit.csv` | 485 | v1 audit: header plus 484 rows | Record |
| `briefs/design2code_v2.jsonl` | 484 | v2, Llama 3.1 8B with a revised prompt | Failed. No audit CSV. Record |
| `briefs/design2code_v3.jsonl` | 484 | v3, Opus 5.5 in Claude Code agent sessions | Passed with 0 failures and is frozen (`handcheck/README.md`). Record |
| `briefs/design2code_v3_audit.csv` | 485 | v3 audit: 453 `in_part0 = y`, 31 status pages, 0 fails | Record |
| `briefs/design2code_v4.jsonl` | 484 | v4, Opus 5.5 through the Batch API | **Current** |
| `briefs/design2code_v4_audit.csv` | 485 | v4 audit: 449 `in_part0 = y`, 33 status pages, 2 fails | **Current** |
| `briefs/study23_ids.txt` | 100 | Ids of the 100 briefs used in Studies 2 and 3 | **Current** |

Line counts come from `wc -l`. The `in_part0`, `status_page` and `fails` counts come from the Python check in the last subsection.

How the 100 briefs were drawn. `trial_order` in `src/generate.py:43` sets one fixed order for the 449 Part 0 briefs. It takes 20 pilot briefs with `random.Random(0)`, then shuffles the other 429 with `random.Random(1)`. `briefs/study23_ids.txt` holds the first 100 ids of that order. `--sample 100` (`src/generate.py:105`) runs the same 100 briefs. On the current files, `trial_order` gives the same 100 ids in the same order as the file. The file was drawn on 2026-12-14 (`REPO_MAP.md`, section 5).

### Prompts and configs

Prompts in `prompts/`:

- `instruct.txt`: the v4 Part 0 prompt. Used by `configs/sonnet.yaml`, `configs/qwen_inst.yaml` and `configs/gemma_it.yaml`.
- `instruct_v5.txt`: the v5 base prompt. It changes the outside-files rule so that fonts may load. It also adds one sentence: "You may use any fonts you like." Used by every base v5 config and every sampling config.
- `instruct_v5_nudge.txt`: `instruct_v5.txt` plus one sentence asking for a distinctive design.
- `instruct_v5_brainstorm.txt`: `instruct_v5.txt` plus a request to list five directions and then build direction `{k}`. The reply rule changes to match. `src/generate.py` (`direction_for`) fills `{k}`.

Configs in `configs/`. Every v5 config reads `briefs/design2code_v4.jsonl` and keeps the rows of `briefs/design2code_v4_audit.csv` marked `in_part0 = y`.

| Level | Config files (Sonnet, Qwen, Gemma) | Prompt | Sampling |
|---|---|---|---|
| Base | `sonnet_v5.yaml`, `qwen_inst_v5.yaml`, `gemma_it_v5.yaml` | `instruct_v5.txt` | Qwen and Gemma: temperature 1.0, min_p 0.0, max_tokens 6000. Sonnet: max_tokens 32000, no sampling keys |
| Nudge | `sonnet_v5_nudge.yaml`, `qwen_inst_v5_nudge.yaml`, `gemma_it_v5_nudge.yaml` | `instruct_v5_nudge.txt` | As base |
| Brainstorm | `sonnet_v5_brainstorm.yaml`, `qwen_inst_v5_brainstorm.yaml`, `gemma_it_v5_brainstorm.yaml` | `instruct_v5_brainstorm.txt` | As base |
| Temperature 0.7 | `qwen_inst_v5_temp07.yaml`, `gemma_it_v5_temp07.yaml` | `instruct_v5.txt` | temperature 0.7 |
| Temperature 1.3 | `qwen_inst_v5_temp13.yaml`, `gemma_it_v5_temp13.yaml` | `instruct_v5.txt` | temperature 1.3 |
| Top p 0.80 | `qwen_inst_v5_topp080.yaml`, `gemma_it_v5_topp080.yaml` | `instruct_v5.txt` | temperature 1.0, top_p 0.8 |
| Top p 0.95 | `qwen_inst_v5_topp095.yaml`, `gemma_it_v5_topp095.yaml` | `instruct_v5.txt` | temperature 1.0, top_p 0.95 |

Models: Sonnet is `claude-sonnet-5-5`. Qwen is `Qwen/Qwen2.5-Coder-3B-Instruct`. Gemma is `google/gemma-3-4b-it`. The sampling sets exist for Qwen and Gemma only.

### Pages

Study 1 uses batches 1 and 2 of the base v5 sets, on all 449 briefs. Studies 2 and 3 use the 100 briefs in batches 1 to 5. Batches 1 and 2 hold 449 files each, and the 100 Studies 2 and 3 briefs are part of those 449. Batches 3 to 5 hold 100 files each.

Definitions used in the table:

- Generated: `.html` files in `data/outputs/<stem>/batchN/`.
- Rendered ok: lines with `"ok": true` in `data/renders/<stem>_batchN/render.jsonl`. Every render file holds one row per page, with no repeated ids.
- final.jsonl: the `source` values in `data/outputs/<stem>/batchN/final.jsonl`. `src/violations.py` writes them (`merge`, line 149). `original` means the first page passed the rules check (no outside stylesheets, imports or scripts). `retry` means the first page failed and the retry page passed. `broken` means both failed.
- Retry folder: `data/outputs/<stem>_retry/batchNN`, with NN equal to 10 plus N. Its renders sit in `data/renders/<stem>_retry_batchNN`.

Table of page sets used by the current studies. The Studies 2 and 3 rows count the 100-brief subset. Their retry folder counts cover the full folder.

| Study | Set stem | Batches | Generated | Rendered ok | final.jsonl: original, retry, broken | Retry folders: pages in folder (rendered) |
|---|---|---|---|---|---|---|
| Study 1 | `human` (`data/renders/human`) | 452 ids | n/a (484 source pages in `data/design2code/`) | 452 of 452 | n/a | n/a |
| Study 1 | `sonnet_v5` | 1, 2 | 898 (449 each) | 896 | none | none |
| Study 1 | `qwen_inst_v5` | 1, 2 | 898 | 898 | b1: 441, 8, 0. b2: 446, 3, 0 | `qwen_inst_v5_retry`: batch11 (8), batch12 (3). Not rendered |
| Study 1 | `gemma_it_v5` | 1, 2 | 898 | 898 | b2 only: 448, 1, 0 | `gemma_it_v5_retry`: batch12 (1). Not rendered |
| Study 3 baseline (Study 2 pages, `none` level) | `sonnet_v5` | 1 to 5 (100 briefs) | 500 | 500 | none | none |
| Study 3 baseline | `qwen_inst_v5` | 1 to 5 (100 briefs) | 500 | 500 | 491, 9, 0 | `qwen_inst_v5_retry`: batch11 (8), batch12 (3), batch13 (1), batch14 (2), batch15 (2). Not rendered |
| Study 3 baseline | `gemma_it_v5` | 1 to 5 (100 briefs) | 500 | 500 | b2 and b3 only, on the 100 briefs: 199, 1, 0 | `gemma_it_v5_retry`: batch12 (1), batch13 (1). Not rendered |
| Study 3 nudge | `sonnet_v5_nudge` | 1 to 5 | 500 | 500 | 500, 0, 0 | none |
| Study 3 nudge | `qwen_inst_v5_nudge` | 1 to 5 | 500 | 500 | 494, 4, 2 | batch11 (1), batch12 (2), batch13 (1), batch15 (2). Rendered |
| Study 3 nudge | `gemma_it_v5_nudge` | 1 to 5 | 500 | 500 | 499, 1, 0 | batch14 (1). Rendered |
| Study 3 brainstorm | `sonnet_v5_brainstorm` | 1 to 5 | 500 | 500 | 500, 0, 0 | none |
| Study 3 brainstorm | `qwen_inst_v5_brainstorm` | 1 to 5 | 500 | 500 | 493, 6, 1 | batch11 (2), batch12 (2), batch14 (2), batch15 (1). Rendered |
| Study 3 brainstorm | `gemma_it_v5_brainstorm` | 1 to 5 | 500 | 500 | 499, 1, 0 | batch12 (1). Rendered |
| Study 3 temperature 0.7 | `qwen_inst_v5_temp07` | 1 to 5 | 500 | 500 | 496, 2, 2 | batch11 (1), batch13 (1), batch14 (1), batch15 (1). Rendered |
| Study 3 temperature 0.7 | `gemma_it_v5_temp07` | 1 to 5 | 500 | 500 | 500, 0, 0 | none |
| Study 3 temperature 1.3 | `qwen_inst_v5_temp13` | 1 to 5 | 500 | 451 (49 blank) | 492, 8, 0 | batch11 (2), batch13 (1), batch14 (3, one blank), batch15 (2). Rendered |
| Study 3 temperature 1.3 | `gemma_it_v5_temp13` | 1 to 5 | 500 | 500 | 498, 2, 0 | batch11 (1), batch13 (1). Rendered |
| Study 3 top p 0.80 | `qwen_inst_v5_topp080` | 1 to 5 | 500 | 500 | 496, 3, 1 | batch11 (1), batch12 (1), batch13 (1), batch15 (1). Rendered |
| Study 3 top p 0.80 | `gemma_it_v5_topp080` | 1 to 5 | 500 | 500 | 499, 1, 0 | batch15 (1). Rendered |
| Study 3 top p 0.95 | `qwen_inst_v5_topp095` | 1 to 5 | 500 | 500 | 496, 3, 1 | batch11 (1), batch12 (1), batch13 (1), batch14 (1). Rendered |
| Study 3 top p 0.95 | `gemma_it_v5_topp095` | 1 to 5 | 500 | 500 | 499, 1, 0 | batch13 (1). Rendered |

Notes on the table:

- Sonnet has no final.jsonl in any batch. Gemma has final.jsonl only in batches 2 and 3 of the base set. The lever sets have final.jsonl in all five batches.
- Sonnet page 2293 is the one page that does not render in batch 1 and batch 2. Its render row is blank. `REPO_MAP.md` (section 6) calls it a refusal with empty HTML.
- The 49 blank Qwen temperature 1.3 pages (`"blank": true`, `text_chars` 0) are all in the 100 briefs. `src/violations.py` checks outside loads, not rendering, so final.jsonl does not reflect these blanks.

Totals per study:

- Study 1: 452 human renders, all ok. Of these, 449 are Part 0 ids. The other three are 10578, 1800 and 9656. AI pages: 2,694 generated (3 sets, 2 batches, 449 each), 2,692 rendered ok. final.jsonl covers 887 original and 11 retry Qwen pages, and 448 original and 1 retry Gemma pages (batch 2 only). Sonnet has none.
- Study 3 baseline (Study 2 pages used as the `none` level): 1,500 generated (3 sets, 5 batches, 100 each), 1,500 rendered ok. final.jsonl covers 690 original and 10 retry pages on the 100 briefs, with 0 broken. Sonnet has none.
- Study 3 design levers: nudge 1,500 generated, 1,500 ok, final.jsonl 1,493 original, 5 retry, 2 broken. Brainstorm 1,500 generated, 1,500 ok, final.jsonl 1,492 original, 7 retry, 1 broken.
- Study 3 sampling levers: 4,000 generated, 3,951 ok (49 blank). final.jsonl 3,976 original, 20 retry, 4 broken.
- Study 3 total: 8,500 generated (1,500 baseline plus 7,000 levers), 8,451 rendered ok.

Points the reader should know:

- The 18 default-level retry pages (16 Qwen, 2 Gemma) were rendered on 2026-12-18 into `data/renders/{qwen_inst_v5,gemma_it_v5}_retry_batch{11-15}`, with layout and all style vectors. Ten of them belong to the 100-brief set. Their old ratings were of the pre-retry page, so they were rated again blind (`data/renders/study2_retry_blind`, both raters agree on 10 of 10, 4 broken). `scripts/combine_default_ratings.py` writes `data/renders/study2_default_broken.json`: the v5 and batch 3-5 ratings minus the 10 stale pairs plus the new flags (709 to 708 entries). Study 3 scores pass it in place of the two older files. The other 8 retry pages are outside the 100 briefs and keep their old ratings, which only Study 1 batch 1-2 reads.
- All lever retry pages are rendered. The only blank retry page is in `qwen_inst_v5_temp13_retry`, batch14.
- `src/score.py` does not read final.jsonl. Only `src/score23.py` reads it (line 75).

### Older page sets not used by the current studies

These sets exist in `data/outputs/` and `data/renders/`. The current studies do not use them. Batch counts are `.html` files. Rendered ok is from each set's `render.jsonl`.

| Set stem | Batches (generated) | Rendered ok | What it was |
|---|---|---|---|
| `sonnet` | 1 and 2: 449 each. Also `v3briefs_batch1` 150 and `v3briefs_batch2` 150 | 448 and 448 | v4 Part 0 round, Sonnet, `prompts/instruct.txt`, `configs/sonnet.yaml`. The `v3briefs_*` folders are a side run on the v3 briefs |
| `qwen_inst` | 1 and 2: 449 each. Also `v3briefs_batch1` 50, `v3briefs_batch2` 150, `v4briefs_batch1_50` 50, `v4briefs_batch1_150` 150, `v4briefs_batch2_150` 150 | 449 and 449 | v4 Part 0 round, Qwen 3B instruct, `configs/qwen_inst.yaml`. The `v4briefs_*` folders are trial stages |
| `gemma_it` | 1 and 2: 449 each. Also `v3briefs_batch1` 50, `v3briefs_batch2` 150, `v3briefs_pilot20` 20, `v4briefs_batch1_50` 50, `v4briefs_batch1_150` 150, `v4briefs_batch2_150` 150 | 449 and 449 | v4 Part 0 round, Gemma 3 4B-it, `configs/gemma_it.yaml` |
| `gemma_it_baseprompt` | 1 and 2: 449 each | 449 and 449 | Path 2 format control: instruct model with the base prompt, `prompts/base.txt`, `chat: false` (`configs/gemma_it_baseprompt.yaml`) |
| `qwen_inst_baseprompt` | 1 and 2: 449 each | 449 and 449 | Same format control with Qwen (`configs/qwen_inst_baseprompt.yaml`) |
| `gemma_pt` | 1 and 2: 449 each | 419 and 429 | Path 2 base arm: `google/gemma-3-4b-pt`, `prompts/base.txt`, `chat: false` (`configs/gemma_pt.yaml`) |
| `qwen_base` | 1 and 2: 449 each | 434 and 431 | Path 2 base arm: Qwen2.5-Coder-3B base model, `prompts/base.txt`, `chat: false` (`configs/qwen_base.yaml`) |
| `qwen_inst7b_v5` | 1: 50 | 50 | Pilot of Qwen2.5-Coder-7B-Instruct on 50 briefs (`configs/qwen_inst7b_v5.yaml`). It failed its switching rule, so Qwen 3B stays (`quality/qwen7b_pilot.md`) |
| `sonnet_v5_wording1` | 1: 60 | 60 | Sonnet pilot of an earlier v5 wording that lacked ", except to load fonts". It passed its gates (`STYLE_METHODS.md`, "Wordings tried"). Its prompt is not in `prompts/` |

### Commands that produce the counts

Run from the repo root. The first block gives per-batch counts and retry counts for every set in the table above. The second block gives the Studies 2 and 3 subset counts. The human and older-set counts use the same commands with other stems. For the human set, run `grep -c '"ok": true' data/renders/human/render.jsonl`.

```bash
#!/usr/bin/env bash
# Page counts for every current set. Run from the repo root.
set -u
SETS="sonnet_v5 qwen_inst_v5 gemma_it_v5"
for m in sonnet_v5 qwen_inst_v5 gemma_it_v5; do
  for d in _nudge _brainstorm; do SETS="$SETS $m$d"; done
done
for m in qwen_inst_v5 gemma_it_v5; do
  for l in temp07 temp13 topp080 topp095; do SETS="$SETS ${m}_$l"; done
done
for s in $SETS; do
  for b in 1 2 3 4 5; do
    html=$(ls data/outputs/$s/batch$b/*.html 2>/dev/null | wc -l | tr -d ' ')
    ok=0; f=data/renders/${s}_batch$b/render.jsonl
    [ -f "$f" ] && ok=$(grep -c '"ok": true' "$f")
    fin=-; fj=data/outputs/$s/batch$b/final.jsonl
    [ -f "$fj" ] && fin=$(grep -o '"source": "[a-z]*"' "$fj" | sort | uniq -c | awk '{printf "%s=%s ", $3, $1}' | tr -d '",')
    echo "$s b$b html=$html ok=$ok final=[${fin% }]"
  done
  for r in data/outputs/${s}_retry/batch*; do
    [ -d "$r" ] || continue
    n=$(basename "$r")
    html=$(ls "$r"/*.html 2>/dev/null | wc -l | tr -d ' ')
    ok=0; f=data/renders/${s}_retry_$n/render.jsonl
    [ -f "$f" ] && ok=$(grep -c '"ok": true' "$f")
    echo "$s RETRY $n html=$html ok=$ok rendered=$([ -f "$f" ] && echo yes || echo no)"
  done
done
```

```bash
#!/usr/bin/env bash
# Studies 2 and 3 subset (briefs/study23_ids.txt): generated, rendered ok, final.jsonl sources on those 100 ids.
set -u
SETS="sonnet_v5 qwen_inst_v5 gemma_it_v5 sonnet_v5_nudge qwen_inst_v5_nudge gemma_it_v5_nudge sonnet_v5_brainstorm qwen_inst_v5_brainstorm gemma_it_v5_brainstorm qwen_inst_v5_temp07 qwen_inst_v5_temp13 qwen_inst_v5_topp080 qwen_inst_v5_topp095 gemma_it_v5_temp07 gemma_it_v5_temp13 gemma_it_v5_topp080 gemma_it_v5_topp095"
IDS=briefs/study23_ids.txt
echo "set html_subset ok_subset final_orig final_retry final_broken"
for s in $SETS; do
  html=0; ok=0
  for b in 1 2 3 4 5; do
    html=$((html + $(while read -r id; do [ -f data/outputs/$s/batch$b/$id.html ] && echo 1; done < $IDS | wc -l)))
    ok=$((ok + $(grep -F -f <(sed 's/.*/"id": "&", "ok": true/' $IDS) data/renders/${s}_batch$b/render.jsonl 2>/dev/null | wc -l)))
  done
  src=$(cat data/outputs/$s/batch*/final.jsonl 2>/dev/null | grep -F -f <(sed 's/.*/"id": "&",/' $IDS) | grep -o '"source": "[a-z]*"' | sort | uniq -c)
  o=$(echo "$src" | awk '$3=="\"original\""{print $1}'); r=$(echo "$src" | awk '$3=="\"retry\""{print $1}'); x=$(echo "$src" | awk '$3=="\"broken\""{print $1}')
  echo "$s $html $ok ${o:-0} ${r:-0} ${x:-0}"
done
```

The audit counts come from the Python `csv` module:

```bash
.venv/bin/python -c "
import csv
from collections import Counter
for f in ['briefs/design2code_v3_audit.csv', 'briefs/design2code_v4_audit.csv']:
    rows = list(csv.DictReader(open(f)))
    print(f, len(rows), Counter(r['in_part0'] for r in rows), Counter(r['status_page'] for r in rows), Counter(r['fails'] for r in rows))
"
```

[Back to contents](#contents)

## Study 1 in detail: is there a gap?

**Question.** Given the same content, are one model's pages as varied in design as the human pages the content came from? Study 1 compares one page per brief, once per design track. Scores are in the results section.

### Human set: 449 Design2Code pages

`src/get_design2code.py:129` downloads Design2Code (Si et al., 2024) and asserts 484 pages (`:131`). The plan chose it because its pages are real, already cleaned, and share one image placeholder (`rick.jpg`). WebSight was ruled out because its pages are AI-made.

The script loads each page in Chromium at 1280 × 720 (`:20`), drops clipped, transparent and off-page text, and reads `innerText`. Raw HTML was rejected as writer input because class names and CSS leak layout (`HANDOFF.md`, decision table). The 12,000-character cap (`:22`) cuts no page (0 of 484 `truncated` in `data/pages.jsonl`).

The audit removes 35 pages: 33 status or error pages, which have no design, and 2 failed briefs (page 259, which the API refused, and page 268, whose brief never names its game). The source of truth is `in_part0` in `briefs/design2code_v4_audit.csv` (449 `y`, counted with `csv.DictReader`). `TODO.md` still lists "484 or 449" as open and `README.md` says 484, but every Study 1 set uses 449.

### Content-only briefs and their audit

`prompts/brief_from_page.txt` asks for a page type, purpose, main item, content list, link list and a 4-6 sentence brief. It bans positions, colors, fonts, emphasis and mood words unless the page text uses them.

| Version | Writer | Failures (of 484) | Outcome |
| --- | --- | --- | --- |
| v1 | Llama 3.1 8B, Ollama, temperature 0 | 98 | over the 48 limit |
| v2 | Llama, revised prompt (about 120 banned words) | at least 85 | over the limit |
| v3 | Opus 5.5, Claude Code agent sessions | 0 (453 in) | replaced: house style |
| v4 | Opus 5.5, Batch API, one request per page (`src/api_briefs.py`) | 2 (449 in) | current |

Before v3, a blind trial on 30 hard pages failed Opus on 0, Qwen2.5 14B and Gemma 3 12B on 5 each, and Llama on 18 (commit `46be6ba`). The plan had wanted a writer from a family no tested model shares. The trial overrode that, and `quality/rater_calibration.md` lists the shared family as a limitation.

**House style.** Each v3 agent wrote about 24 briefs per session in its own phrasing (commit `291674c`). v4 sends each page as its own request, with structured outputs and up to 4 tries when the word filter fires (`src/api_briefs.py:21`). A side run on v3-brief pages found the house style did not show in layouts (`HANDOFF.md:49`). `handcheck/README.md` still stops at v3.

**Audit.** Two raters rate all 484 briefs for `made_up`, `missing`, `leak` and `wrong_purpose`. Every flag quotes the text, and `handcheck/audit/check.py` rejects quotes that are not there. Two-rater flags stand. One-rater flags need a verdict (`handcheck/audit/v4_verdicts.txt`: 2 lines, both `keep`). A brief fails on `made_up` or `missing`, and a set passes at 48 failures or fewer. This replaced a 50-brief partner hand check on 2026-11-16 because it covers every brief. The repo does not record which models rated v4. `README.md:18` says the writer ran at temperature 0, but `src/api_briefs.py` uses API defaults. Only v1 and v2 used temperature 0.

### Generation prompt: `prompts/instruct_v5.txt`

The prompt holds the brief plus format rules: one HTML file, CSS in one `<style>`, no outside stylesheets, scripts or images "except to load fonts", `rick.jpg` for every image, and "You may use any fonts you like". It names no style, font or framework, so every design choice is the model's.

v5 replaced the Part 0 prompt (`prompts/instruct.txt`), which banned loading fonts. The style tracks added on 2026-11-19 (commits `4a17e82`, `1eff9fe`) needed font choice to be free. Wording 1 still banned outside stylesheets, and 1 of 60 Sonnet pilot pages declared a non-system font. Wording 2 (commit `c09ec3b`, 2026-11-20) added the font exception, and 54 of 60 linked Google Fonts. Reviews rejected two stricter wordings: one read as permission to load a CSS framework, the other banned inline `style=""` (`STYLE_METHODS.md`, "Pages").

`src/violations.py` flags outside loads other than font CSS. A flagged page is generated once more and counts as broken if it fails again. Only Qwen batches 1 and 2 and Gemma batch 2 had flags, so only they have `final.jsonl`.

### Models and settings

| Set stem | Model | Settings (`configs/*_v5.yaml`) |
| --- | --- | --- |
| `sonnet_v5` | Claude Sonnet 5.5, Batch API | API defaults (adaptive thinking, effort high), `max_tokens` 32000 |
| `qwen_inst_v5` | Qwen2.5-Coder-3B-Instruct, vLLM, T4 fp16 | temperature 1.0, `min_p` 0, `max_tokens` 6000 |
| `gemma_it_v5` | Gemma 3 4B-it, vLLM, L4 bf16 | as Qwen; vLLM refuses fp16 for Gemma 3 |

Open-model seeds come from batch and id (`src/generate.py:58`). Study 1 uses batches 1 and 2 because a finding must hold in both (`STYLE_METHODS.md`, "Finding rule"). The plan's reasons: Sonnet is "what vibe-coders use", Qwen2.5-Coder is code-focused with a matched base model, and Gemma is a second open family. The models are small because the old Path 2 plan needed base and instruct pairs on Colab.

**Qwen 7B pilot** (`quality/qwen7b_pilot.md`, 2026-12-13). The 3B breaks about 40% of v5 pages. A rule fixed before any 7B page allowed a switch only at 10 or fewer broken of 50. The 7B broke 12, so Qwen stays 3B. No 7B diversity score was computed.

### Rendering

`src/render.py` treats human and AI pages alike: a 1280 × 720 viewport (`:20`), so `100vh` sections keep laptop height, no network (`:112`), and `rick.jpg` for every image. It takes a full-page screenshot clipped to the top 2048 px, padded with white. Bars fixed to the window bottom move to the page bottom (`SETTLE_JS`, `:94`). A page under 20 px tall or almost one flat color is `blank` (`:142`). `WIREFRAME_JS` (`:27`) paints text as light bars, media dark, controls mid-gray and other boxes as outlines, without moving anything. DINOv2-small embeds the wireframe. A 4096 px canvas was proposed (`HANDOFF.md`, open question 5). I found no decision, and the code still uses 2048. The color track uses its own screenshot capped at 3292 px.

### Broken-page rating

`src/blind_rating.py` shuffles screenshots from all sets under numbers (seed 4903, `:23`) and writes the rubric (`:25`): six criteria (`:21`), and a plain page is not broken. Rater 1 is Opus 5.5 and rater 2 Sonnet 5.5, both at effort high (`data/renders/v5_blind/raters.txt`). Sonnet-only raters were dropped: they caught 5 of 7 Opus-broken Sonnet pages against 22 of 23 others, over the preset 20-point gap (`quality/rater_calibration.md`).

Pages both raters flag are broken. The user decided each one-rater flag from the screenshot alone: `data/renders/v5_blind/verdicts.txt` has 94 `keep` and 62 `drop` (counted with `awk '{print $2}' | sort | uniq -c`). A refused page counts as broken unrated. The v5 rating covers 6 AI sets × 449 pages (2,694 in `key.json`). Human pages reuse the same pair's v4-round rating (`data/renders/v4_blind_rest/broken_449_human_qwen.json`).

### Measure

- **Main:** Vendi per track (`src/score.py:49`). Layout uses a cosine kernel. Color uses RBF with σ = the human median pair distance, also shown at 0.5σ and 2σ.
- **Check:** mean pair distance (`:58`), which ignores clusters, so agreement with Vendi means something. Centering was tried and dropped.
- **Pairing:** all sets use the same brief ids. Intervals use half-samples since 2026-12-18 (`:78`), because bootstrap copies lower Vendi (`quality/vendi_interval_sim.md`). p values come from paired permutation.
- **Broken-free:** `--exclude` (`:122`) drops a brief from both sides when the human or that batch's page is broken. Every number is reported both ways. Dropping broken pages from the main score was rejected because Vendi depends on set size.

The plan reports Vendi as % of human, but `src/score.py` prints the scores and their difference, not the ratio. The current Study 1 table (`data/renders/v5_scores/SUMMARY.md`, 2026-12-13) predates the half-sample switch. The era check (professional human pages only) cannot run: `quality/rater_B.csv` has 0 of 257 labels.

[Back to contents](#contents)

## Study 2 in detail: why is there a gap? (design and status only)

Study 2's scores, findings and write-up belong to the user's partner. This section covers only the design and which inputs exist.

### The question

Does a model reuse one template whatever the content, or does it adapt to content within a narrow range? (`README.md`, "Study 2: Why is there a gap?")

### The pages

- **Briefs.** 100 briefs, listed in `briefs/study23_ids.txt` (100 lines, `wc -l`). They are the first 100 of `trial_order()` (`src/generate.py:43`). That order puts the 20 pilot briefs first (`random.Random(0).sample`), then shuffles the rest with `random.Random(1)`. The pool is the 449 audited briefs, the rows with `in_part0 = y` in `briefs/design2code_v4_audit.csv` (`load_briefs`, `src/generate.py:28`). Commit `237ca9b` (2026-12-14) drew the set. `tests/test_generate.py:67` checks the file against `trial_order[:100]`. Its page-type mix matches the full 449 (chi-square p ≈ 0.5, `REPO_MAP.md`).
- **Samples.** 5 samples per brief at default settings, batches 1 to 5. Qwen and Gemma run at temperature 1.0 and min_p 0.0 (`configs/qwen_inst_v5.yaml`, `configs/gemma_it_v5.yaml`). Sonnet runs at API defaults. Batches 1 and 2 come from the Study 1 run, and batches 3 to 5 were generated for Study 2.
- The same 100 briefs serve every set in Studies 2 and 3. Study 3's default level reuses these pages.

### The measures

| Number | What it is | Pages |
| --- | --- | --- |
| W (within-brief) | mean similarity of a brief's same-brief pairs, then the mean over briefs | every same-brief pair among a set's 500 pages (10 per brief) |
| A (across-brief) | mean similarity between two briefs' pages, then the mean over pairs of briefs | every different-brief pair among the same 500 pages (25 per pair of briefs) |
| Content sensitivity | (W − A) / (1 − A). Near 0 means one template plus noise. Near 1 means the content fixes the design. | as W and A |
| Vendi, % of human | one page per brief, to match the human set | 100 pages per draw |

`wa()` at `src/score23.py:64` computes W, A and content sensitivity. W and A always come from the same set of pages, and Study 1 pages are never mixed in. The README considered computing A on 1 page per brief and rejected it. The 500 pages already exist for W, every pair of briefs gets equal weight either way, and all 500 is less noisy with no arbitrary pick.

### The broken-page rule

`quality/study23_broken_rule.md` sets the rule. Both partners approved it on 2026-12-19 (drafted 2026-12-14).

1. Drop broken pages one at a time, not whole briefs.
2. W and A use the briefs with at least 2 ok pages in every set compared (`src/score23.py:144`). That gives 87 briefs for Study 2.
3. Vendi takes one random ok page per brief and averages over 200 draws (`src/score23.py:155`). It uses the briefs where the human page and every model's page are ok (`:145`). That gives 83 briefs.
4. A result whose brief set has fewer than 50 briefs is reported as too few briefs and not interpreted (`MIN_BRIEFS`, `:41`, and `:139`).
5. Every number is reported twice, with all pages and broken-free. The broken-free number is the one interpreted.

The rejected options are in the decision log below.

### The human comparison

Humans have one page per brief, so W cannot be computed for them. The plan is content-design coupling on the Study 1 pages: do briefs with similar content get similar designs? It would compare text-embedding similarity of the briefs with design similarity, per dimension, for humans and each model (`README.md`, `TODO.md` sections 2 and 4). No code for it exists yet. `grep -rni coupling src scripts tests notebooks` finds nothing.

**Decision 2026-12-19: cut.** The Study 2 owner dropped the coupling comparison for time. The paper's Limitations section states that content sensitivity has no human level, because humans have one page per brief, and Study 2 compares the models with each other.

### Status

Counts come from `ls`, `key.json` lengths, and `np.load` of each `.npz` file's ids against `study23_ids.txt`.

| Step | State |
| --- | --- |
| Generated | 3 models × 5 batches in `data/outputs/<stem>/batch1..5` |
| Rated for broken | Batches 1-2: `data/renders/v5_blind` (2,694 keys = 449 × 3 × 2). Batches 3-5: `data/renders/study2_b345_blind` (900 keys = 100 × 3 × 3). |
| Rendered, layout embedded | 100 of 100 briefs in all 15 folders `data/renders/{sonnet_v5,qwen_inst_v5,gemma_it_v5}_batch1..5` |
| Style tracks | `color`, `color_roles` and `interaction` cover 100 everywhere. `decoration` covers 99 in `qwen_inst_v5_batch2` and `_batch5`. `typography.npz` covers every folder since 2026-12-18, when the missing fonts were scored (see [Typography](#typography)). |
| Scoring code | `src/score23.py`, uncommitted. `python -m tests.test_score23` passes today. Vendi intervals use half-samples (`src/score.py:78`). Content sensitivity uses the bootstrap. |
| Results, write-up | the partner's |

### Decision log

| Choice | Alternatives | Why |
| --- | --- | --- |
| 100 briefs, first 100 of `trial_order` | a separate draw | `--sample 100` runs exactly these, so no new id list is needed. The page-type mix matches the full set. |
| 5 samples per brief | not recorded | 5 samples give 10 same-brief pairs per brief for W. `TODO.md` §5 plans a precision check on Qwen, raising the count if intervals are too wide. |
| Drop pages, common brief sets | drop briefs. Per-model brief sets. Exactly 2 ok pages per brief. | Dropping briefs keeps 15 for Qwen. Per-model sets let content explain a model gap. 2 pages leave W one pair. |
| Vendi averaged over 200 random draws | first ok sample. Batch 1 only. Pooled pages. | Uses all ok pages and matches human's one page per brief. |
| Coupling for the human comparison, then cut (2026-12-19) | not recorded | Humans have one page per brief, so no same-brief pairs. Cut for time before the deadline; stated as a limitation. |

[Back to contents](#contents)

## Study 3 in detail: can the gap be closed?

Study 3 asks whether settings a user controls bring LLM page diversity closer to human levels. It moves two families of levers on the 100 Studies 2-3 briefs (`briefs/study23_ids.txt`) x 5 samples (batches 1 to 5). The default level of every lever is the Study 2 page set, reused as Study 3's baseline: `qwen_inst_v5`, `gemma_it_v5` and `sonnet_v5`, batches 1 to 5, rated in `data/renders/v5_blind/` and `data/renders/study2_b345_blind/`.

### Lever 1: sampling (Qwen and Gemma only)

| Lever | Levels (bold = default) | Held fixed | Configs |
| --- | --- | --- | --- |
| Temperature | 0.7 · **1.0** · 1.3 | top_p 1.0 | `configs/<model>_v5_temp07.yaml`, `_temp13.yaml` |
| top_p | 0.8 · 0.95 · **1.0** | temperature 1.0 | `configs/<model>_v5_topp080.yaml`, `_topp095.yaml` |

Each config differs from `<model>_v5.yaml` only in `name` and the one setting. `src/generate.py:53` (`sampling`) passes top_p to vLLM with a default of 1.0, so older configs run unchanged. The values come from `quality/study3_sampling.md`:

- Temperature 0.7 is Qwen2.5-Coder's recommended setting, so it stands for what a user gets by default.
- Temperature 1.3 is the only level that asks whether more randomness closes the gap.
- top_p 0.8 and 0.95 are Qwen's and Gemma's recommended values. top_p cannot exceed 1.0, so this lever can only cut randomness.
- The recommended top_k and Qwen's repetition penalty are left out, so each lever moves one setting.

**Separate, not crossed.** Temperature and top_p both control randomness, so a cross would mostly measure the same thing twice and cost 4 more sets per model. The README has said this since its first version (`026ea25`, 2026-11-19).

**Why Sonnet skips this lever.** Sonnet 5.5 rejects non-default temperature and top_p (checked 2026-12-14). `src.generate_claude` runs with the API defaults. The design instruction is Sonnet's only Study 3 lever.

### Lever 2: design instruction (all three models)

Each level adds one fixed paragraph after the brief in `prompts/instruct_v5.txt`. The paragraph is the same for every brief and names no style, so any added variety comes from the model.

| Level | Prompt | Added paragraph |
| --- | --- | --- |
| none | `instruct_v5.txt` | (nothing) |
| nudge | `instruct_v5_nudge.txt` | "Give the page a distinctive visual design of its own; avoid a generic template look." |
| brainstorm | `instruct_v5_brainstorm.txt` | "Before writing any code, list 5 very different visual directions for this page, numbered 1 to 5, one line each. Then build the page in direction {k}." |

At brainstorm, the last line also changes to "Reply with the 5 numbered directions, then the HTML, starting with <!DOCTYPE html>." `extract_html` keeps only the HTML. The configs (`configs/<model>_v5_nudge.yaml`, `_brainstorm.yaml`) differ from v5 only in `name` and `prompt_template`.

**Why it replaced prompt specificity (`7895f0e`, 2026-12-14).** The earlier lever cut the brief to 1 sentence or a key-content list. The audited briefs contain no design words, so even the full brief gives no design direction. Cutting content changes what is on the page, not how it is designed, and it muddles content sensitivity. The design instruction asks the user's real question: if I ask for design, do I get more variety? It also gives Sonnet a lever.

**Direction rule.** `direction_for(batch, pid)` (`src/generate.py:65`) shuffles 1 to 5 with a seed from the page id and returns `order[(batch - 1) % 5]`. A brief's 5 samples build each direction once. `fill_prompt` (`src/generate.py:72`) fills `{k}`, and both generators call it (`src/generate.py:123`, `src/generate_claude.py:35`). Retries run as batch 10+N, and (10+N-1) mod 5 = (N-1) mod 5, so a retry page keeps its original direction. The design doc cites "verbalized sampling" as the idea and flags the citation as unchecked.

### Check stage and its gates

Both levers ran a check stage first: the first 20 briefs, batch 1, per model and level. Gates: at most 2 of 20 cut off at max_tokens, at most 1 of 20 with no HTML.

- **Design** adds gate 3 for brainstorm: at least 18 of 20 replies list 5 numbered directions. `src/design_gates.py:18` (`gates`) checks all three. Recomputing on the first 20 ids of batch 1 from `pages.jsonl` (scratch script reusing `has_html` and `lists_directions`): every gate passes. No cut-offs, no missing HTML, directions listed 19 of 20 (Qwen) and 20 of 20 (Gemma, Sonnet). The results are recorded in `quality/study3_design_instruction.md`, "Check-stage results (2026-12-18)", which also runs the gates on all of batch 1 (all pass).
- **Sampling** adds gate 3: the projected common brief set must reach 50 (the formula is in `quality/study3_sampling.md`). The recorded results (2026-12-14): all gates passed. One Qwen temperature 1.3 reply had no HTML. Projected sets: temperature 64.6, top_p 82.8. Temperature 1.3 stayed, so the fallback of 1.2 never ran (`3c8b218`).

Over all 500 pages, the worst counts were 12 replies with no HTML (Qwen temperature 1.3) and 5 cut-offs (Qwen temperature 0.7). Gemma had none of either.

### Rules check and Colab retries

`src.violations` enforces the self-contained rule. `check` (`src/violations.py:92`) flags any page that loads a stylesheet, `@import` or script other than a font-only CSS host. `retry` (`:106`) writes an audit and config for the flagged ids at batch 10+N (`:134`), so each gets a new seed. Retries ran on Colab and render as `<stem>_retry_batch1N`. `merge` (`:146`) writes `final.jsonl` with source `original`, `retry` or `broken`.

Counts from `final.jsonl` across batches 1 to 5: Sonnet needed no retries. Qwen needed 4 to 8 retries per set, with 0 to 2 left `broken`. Gemma needed 0 to 2, all fixed. `src/score23.py:87` reads a retry page from its retry folder, and a `broken` source counts as broken. The broken-page rule (`quality/study23_broken_rule.md`, point 7) applies per lever table: one common brief set across all its sets, with a 50-brief minimum.

### Broken-page rating

Two blind raters (Opus 5.5, Sonnet 5.5) rated every page with `src.blind_rating`. The user decided one-rater flags in `verdicts.txt`.

- **Design sets** (`data/renders/study3_design_{qwen,gemma,sonnet}_blind/`, 1,000 pages each). These folders hold the final pages. I checked one retry page (Qwen nudge batch 1, id 16692): the blind screenshot matches the retry render, not the original.
- **Sampling sets** rated the original pages in three folders: `study3_sampling_check_blind` (the 160 check pages), `_b1_blind` (the other 80 per set) and `_b2345_blind`. The 20 rendered retry pages were rated on their own in `study3_sampling_retry_blind` (8 broken, 1 keep and 1 drop verdict). `data/renders/study3_sampling_final_broken.json` (1,086 entries) merges `_b1` and `_b2345` with the retry verdicts.

Rated broken pages of 500. Counts come from each `broken.json`, matched to sets through `key.json`.

| Set | Qwen | Gemma | Sonnet |
| --- | --- | --- | --- |
| nudge | 230 (46.0%) | 90 (18.0%) | 23 (4.6%) |
| brainstorm | 210 (42.0%) | 76 (15.2%) | 41 (8.2%) |
| temperature 0.7 | 173 (34.6%) | 74 (14.8%) | - |
| temperature 1.3 | 284 (56.8%) | 99 (19.8%) | - |
| top_p 0.8 | 171 (34.2%) | 68 (13.6%) | - |
| top_p 0.95 | 180 (36.0%) | 80 (16.0%) | - |

For reference, the baseline breaks 37.8% (Qwen) and 15.4% (Gemma), per `quality/study3_sampling.md`. One rules-broken page per set adds to Qwen nudge, brainstorm, temperature 0.7 and top_p 0.8 on top of the table.

**Check-stage ratings (fixed 2026-12-18).** The check folder labels sets `qwen_temp07`, not `qwen_inst_v5_temp07_b1`, so `src.score23 --broken` could not match its 43 broken pages. `scripts/combine_sampling_ratings.py` renames them and rebuilds `study3_sampling_final_broken.json` from the check, b1, b2345 and retry ratings, so the scores now count those pages as broken.

[Back to contents](#contents)

## How design is measured: six tracks, each scored on its own

Each page becomes one vector per track, and Vendi says how many distinct designs a set holds on that track. Tracks are never merged. One number would hide what converges ("same fonts" or "same template"). Also, the human pages lost their web fonts and background images in Design2Code's capture, and each track handles that on its own terms.

### What replaced the README plan

README.md's "Measuring design" table still lists four dimensions: Layout, Aesthetic, Typography, Components. Two of them changed:

- **Aesthetic** (a DINOv2 or SigLIP embedding of a blurred screenshot plus a CIELAB palette) became **color** and **color roles**. A vision model on a screenshot mixes color with layout and text, so the method doc rules it out.
- **Components** (flags for card grids, gradients, rounded corners, frameworks) split into **decoration** (radius, shadows, gradients, borders, fills, bands) and **interaction** (hover, focus, motion, media queries).

`STYLE_METHODS.md` (2026-11-19) superseded the draft `quality/style_track.md`. Commits 4a17e82, 1eff9fe, 472a084 and f268efd (2026-11-19 to 11-20) added the method, the code and the fixed implementation choices. The font shape and mood files are not committed yet (`git status`).

### The tracks at a glance

| Track | Captures | Source | Metric |
| --- | --- | --- | --- |
| Layout | where boxes sit | DINOv2 class token of the wireframe | cosine |
| Color | the page's pixel colors | masked full-page screenshot | Euclidean, RBF kernel |
| Color roles | which colors play which part | computed styles | cosine |
| Typography | font look and type settings | computed styles of text runs | cosine |
| Interaction | hover, focus, motion, responsiveness | `document.styleSheets` | cosine |
| Decoration | corners, shadows, gradients, borders, fills, bands | computed styles of boxes | cosine |

The metric list is `TRACKS` at `src/style.py:659`. Each `<track>.npz` stores its own `metric` key (`src/style.py:696`), and `src/score.py:114-117` reads it and refuses to mix metrics. So nobody can score color with cosine by mistake. `embeddings.npz` has no key and reads as cosine, which keeps the layout numbers unchanged.

### Layout

`src/render.py` loads each page at 1280 px wide with no network. Every image is served as `rick.jpg` (`src/render.py:112-116`). `WIREFRAME_JS` (`src/render.py:27`) repaints the top 1280 x 2048 px as flat gray. Text lines become bars, images and CSS background images become media gray, controls a third gray, and boxes get a thin outline (`src/render.py:28`). `src/embed.py:17-18` resizes the wireframe to 224 x 364, which keeps its shape in 14 px patches. It takes DINOv2-small's pooled class token and normalizes it to unit length (`src/embed.py:36-42`).

The wireframe removes color, fonts and words, which come from the brief. LayoutLMv3 was ruled out because its vector follows the words, and HTML tag counts because they measure markup. The UIClip cross-check and rule-based structure score in `STYLE_METHODS.md` are not in the code (`grep -ril uiclip src tests scripts` finds nothing).

### Color

`extract` (`src/style.py:375`) loads the page again, with `Math.random` and the page clock frozen (`src/style.py:383-395`) so every load gives the same record. It takes a full-page screenshot cut at 3292 px, the tallest human page (`src/style.py:30`). Then it swaps every `rick.jpg` for a color-inverted copy and takes a second shot. `color_quantiles` (`src/style.py:319`) drops only pixels that differ between the two shots inside a swapped element's box, plus `<iframe>` and `<video>` boxes. A same-blue button or an SVG icon stays.

The kept pixels go to CIELAB and are projected on 64 random directions (seed 0). The code stores 32 quantiles per direction. `color_vector` (`src/style.py:574`) scales them so that Euclidean distance equals the sliced-Wasserstein distance in Lab units. Close shades then count as close.

Why Euclidean with an RBF kernel: cosine would throw away how far apart two palettes are (`src/score.py:27-33`). The kernel is exp(-d²/(2σ²)) (`src/score.py:52`). σ is the median human pair distance, 15.98 Lab on the 449 human pages (`STYLE_METHODS.md`). It is pinned with `--sigma` and never re-estimated inside a resampling draw. Vendi is also reported at 0.5σ and 2σ (`src/score.py:135`), and a finding must hold at all three. The 2026-11-18 draft masked by the wireframe's media gray and any pure blue, which also dropped real page elements in `rick.jpg`'s blue.

### Color roles

`color_roles_vector` (`src/style.py:581`) builds six blocks: text color (non-link runs, weighted by text area), background (by area), border, gradient stops, button colors, and WCAG contrast of text against its nearest opaque background. Contrast bins use the edges 3, 4.5, 7 and 12 (`src/style.py:40`). Each role color falls into one of 41 Lab bins (`src/style.py:41`): 5 gray bins by lightness when chroma is below 12, else 12 hue sectors x 3 lightness bins. A missing role fills a "none" bin.

### Typography

The text runs come from computed styles, weighted by painted text area. The font is the designer's declared choice, the first family in the stack, whether or not the file loads (`family`, `src/style.py:429`). The rendered face is ignored because the human captures lost their web fonts. `typography_vector` (`src/style.py:601`) joins a font shape block, a font mood block, size, weight, italic, uppercase, letter-spacing, line-height (with its own bin for `normal`), small caps, stretch and underline. The bin edges are at `src/style.py:35-38`.

- **Shape** comes from Google Fonts' classification tags (`configs/font_tags.csv`, the `tags/all/families.csv` file of `google/fonts`). Only the Sans, Serif, Slab, Script, Monospace and Theme groups are used (`src/style.py:48`). Fonts Google lacks take a named Google twin's tags (`configs/font_tags_extra.csv`, reasons in `configs/font_tags_extra_sources.csv`). Fonts with neither get the two raters' averaged shape scores (`configs/font_shape_extra.csv`).
- **Mood** comes from 20 Google mood names scored 0 to 100 by two blind raters, an Opus 5.5 agent and a Sonnet 5.5 agent, merged by `src/font_moods.py` into `configs/font_moods.csv`. Google's own mood tags were too sparse: Arimo, Arial's metric twin, carries only Vintage and Loud, so Arial would have read as about 95% Vintage. The raters agreed at 0.62 to 0.92 (median 0.83), so all 20 moods were kept. Agreement with Google was lower (medians 0.58 and 0.48, `STYLE_METHODS.md`), a stated limitation.
- **`configs/font_unknown.csv`** lists 88 names that are not a typeface (`wc -l` minus the header; 28 from Study 1, 60 added 2026-12-18), such as scrambled Typekit subset names and names a model invented (`ricksanchez`). Their runs leave only the shape and mood blocks.
- **The withholding rule.** `write_vectors` deletes and skips `typography.npz` while any identifiable font lacks a shape or mood score, and prints the missing families (`src/style.py:686-690`). A partial vector would silently treat an unscored font as "no font".

**Second rating round (2026-12-18).** The Study 3 pages and the default-level batches 3-5 used 164 font families that had no scores, so 49 folders had no `typography.npz`. They were sorted with the Study 1 rules:

- 60 names identify no typeface and were added to `configs/font_unknown.csv` (63 page uses, mostly invented Qwen names, garbled temperature 1.3 text and misspelled names, which are not corrected).
- 30 real fonts that Google lacks got a twin or a judgment row in `configs/font_tags_extra_sources.csv` (21 closest, 1 clone, 4 renamed, 4 judgment), with the twins' rows copied into `configs/font_tags_extra.csv`. Example: Comic Sans MS takes Comic Relief, its metric clone.
- 104 families then needed mood scores, 8 of them shape scores too. Two new blind raters, Opus 5.5 and Sonnet 5.5 at effort high, scored them with the Study 1 prompt, the same 12-font calibration set and the same scale. `src.font_moods merge` wrote to the scratchpad, and the 104 rows were appended to `configs/font_moods.csv` (315 to 419 rows) and the 8 families' shape rows to `configs/font_shape_extra.csv`. The Study 1 rows are unchanged.
- The raters agreed at 0.83 to 0.96 per mood (median 0.90), so all 20 moods were kept. Agreement with Google on the fonts Google tags has medians 0.60 (Opus) and 0.54 (Sonnet), close to Study 1. Calm, Fancy and Sophisticated have 8 or fewer Google-tagged fonts in this round, so their rho against Google says little.

After the rebuild every Study 3 and default-level folder has `typography.npz`. Qwen temperature 1.3 leaves 13 to 16 pages per batch out (the blank renders and pages with no text).

### Interaction

`interaction_vector` (`src/style.py:638`) has four yes-or-no blocks: `:hover`, `:focus`, transitions or animations, and `@media`. A rule counts only if its selector, with the pseudo-classes stripped, matches an element on the page. Rules inside `prefers-reduced-motion: reduce` do not count as motion. CSS variables and `display: grid` are printed, not scored, because a visitor cannot see them.

### Decoration

`decoration_vector` (`src/style.py:645`) weights visible elements by area. It joins corner-radius bins (edges 1, 5, 13 px, `src/style.py:39`), with-or-without pairs for box shadow, text shadow, gradient, border and fill, and the share of page height covered by full-width bands. A band is an element at least 90% of the page width with a fill or gradient.

### Shared vector rules

Blocks hold square roots of shares at unit length (`block`, `src/style.py:529`), so cosine per block is the Bhattacharyya coefficient. `join` (`src/style.py:536`) gives every block equal weight. Accepted cost: near-constant blocks such as small caps weigh as much as font look.

### Validity checks the tracks were built to pass

README's "Making sure the scores are trustworthy" asks that each track move only for its own change (colors, sections, fonts), and that shuffled prompt labels give content sensitivity near 0. What exists in code:

- **Color edit moves color, not layout.** `tests/test_style.py:265-276` changes only CSS colors and asserts that the color vector moves by more than 1 Lab while the wireframe stays pixel-identical.
- **Exact repeat.** `tests/test_style.py:257-263` asserts identical records for a page that uses `Math.random`, timers and a looping animation. On real pages, 1,350 of 1,352 records repeated exactly. The other two moved by at most 0.002 Lab at a `rick.jpg` edge (`STYLE_METHODS.md`).
- **Layout correlation.** For any vector file other than `embeddings.npz`, `src/score.py:143-149` prints the Spearman correlation of each set's pair distances with layout's (`layout_correlation`, `src/score.py:63`). A value near 1 would mean the track adds nothing beyond layout.
- I found no test for the section-shuffle or font-swap checks, and no saved run of the content-sensitivity check (`grep -rn -i "shuffle" tests`).

[Back to contents](#contents)

## How every score is calculated

Two scripts produce every number. `src/score.py` scores Study 1 (one page per brief, sets paired on the same briefs). `src/score23.py` scores Studies 2-3 (five pages per brief) and reuses the Vendi code from `src/score.py` (`src/score23.py:41`). Line numbers below were checked with `cat -n` on 2026-12-18.

### The Vendi score counts distinct designs

For a set of n pages with vectors x_1 .. x_n, build an n by n kernel matrix K, where K_ij is the similarity of pages i and j and K_ii = 1. Then

```
lambda_1 .. lambda_n = eigenvalues of K / n
Vendi = exp( - sum_i lambda_i * log(lambda_i) )      (terms with lambda_i = 0 are dropped)
```

The kernel depends on the track (`src/score.py:52`):

| Track type | Rows | Kernel |
| --- | --- | --- |
| Layout (DINOv2 wireframes), `color_roles`, `typography`, `interaction`, `decoration` | unit vectors | cosine, K = x x^T |
| `color` | points | RBF, K_ij = exp(-d_ij^2 / (2 sigma^2)), d = Euclidean distance |

The code clips small negative eigenvalues to 0, drops those under 1e-12, and divides by their sum (`src/score.py:53-55`). The sum equals the trace of K, which is n, so this is the same as dividing K by n.

Vendi reads as the effective number of distinct designs. It runs from 1 (every page the same) to n (every page unrelated). `tests/test_score.py:8-12` checks three cases:

- **10 identical pages.** K is all ones. K/n has one eigenvalue 1 and nine 0s. Entropy 0, Vendi exp(0) = 1.
- **10 orthogonal pages.** K is the identity. K/n has ten eigenvalues of 1/10. Entropy log 10, Vendi 10.
- **Two equal groups of 5.** K is two blocks of ones. K/n has eigenvalues 0.5 and 0.5. Entropy log 2, Vendi 2.

Wireframes look alike to DINOv2 (pairwise cosine 0.75 to 0.98, `src/score.py:15-16`), so layout Vendi sits near 1. Only differences and ratios are read.

### sigma is fixed once per run

The RBF kernel needs a width, sigma. It is set once, before any resampling, and every set and every draw uses it.

- `src.score`: sigma is the median pair distance of the reference set (the first `--set`) on the scored ids, after `--exclude` (`src/score.py:132-133`). `--sigma S` overrides it. The script also prints Vendi at 0.5 sigma and 2 sigma to show whether a finding depends on the width (`src/score.py:135`). `--sigma` on a cosine file is an error (`src/score.py:118-119`).
- `src.score23`: sigma is the median pair distance of the human pages on the `--ids` briefs (`src/score23.py:130-133`). Only the main sigma is reported.

`tests/test_score.py:72-80` checks that a run calls `vendi` with exactly three sigma values, so the median is never recomputed inside a draw.

### Study 1: `src.score` compares paired sets

1. **Pairing.** Every set is scored on the ids that all sets have, intersected with `--ids` when given (`src/score.py:120-121`). Each set then holds one page for each of the same briefs.
2. **Broken briefs.** `--exclude broken.json` drops every listed id from every set at once, so the sets stay paired (`src/score.py:122-124`).
3. **Reference.** The first `--set` is the reference, normally `human` (`src/score.py:104`, `:137-142`).
4. **Comparison.** `compare()` (`src/score.py:88-99`) returns three things for each other set:
   - the difference, score(other) - score(ref) (`:90`);
   - a 95% half-sample interval: `--boot` draws (default 2000), each scoring the same random half of the briefs (n // 2, no repeats) in both sets (`:92`), passed to `half_interval()`;
   - a permutation p-value: each draw swaps each brief's two pages between the sets with probability 0.5 (`:94-97`), and p = (1 + number of draws with |swap difference| >= |difference|) / (1 + boot) (`:98`).
5. **Check measure.** Mean pair distance (`src/score.py:58-60`) is the mean of 1 - cosine (or Euclidean distance) over all pairs of different pages. It ignores grouping, so a finding counts as robust when Vendi and this check agree (`src/score.py:18-20`).
6. **Layout correlation.** For a style track (`--vectors` other than `embeddings.npz`), the script prints the Spearman correlation of each set's pair distances with its layout pair distances (`src/score.py:63-69`, `:143-149`). Ties share their average rank. A high value means the track repeats layout.

`half_interval(est, draws)` (`src/score.py:78-85`) centres the interval on the estimate:

```
dev = draws - mean(draws)
interval = [ est - percentile(dev, 97.5),  est - percentile(dev, 2.5) ]
```

### Studies 2-3: `src.score23` scores five pages per brief

**Which pages are ok.** `pages()` (`src/score23.py:73-102`) reads `data/renders/STEM_batch1` .. `_batch5` and, when it exists, the rules check `data/outputs/STEM/batchB/final.jsonl` (`:77-78`). For each brief and batch:

- **Retry folder swap.** If the rules check says `retry` and the retry page was rendered, the page comes from `STEM_retry_batch{10+B}` instead (`:87`).
- **Render failed.** A page whose `render.jsonl` row is not ok or is blank is skipped in both modes (`:82-83`, `:88-90`). A blank render can still have layout vectors, so without this rule the layout track would score pages the style tracks lack. Added 2026-12-18 for the 49 blank Qwen temperature 1.3 pages.
- **No vectors.** A page with no row in the vectors file is skipped in both modes (`:91-93`).
- **Rated broken.** The pair (`RATING_bB`, id) is in a `--broken` file (`:96`).
- **Rules broken.** The rules check says `broken` (`:96`).
- **Retry not rendered.** The rules check says `retry` but no retry render exists, so the original is used (`:97`).

A page with any of the last three reasons stays in "All pages" but leaves "Broken-free" (`:98-101`). Human pages are broken only through `--human-broken`, and only entries named `human` are read (`:121`). The script prints every table twice, all pages and broken-free (`:141`). The rule is `quality/study23_broken_rule.md`.

**W, A and content sensitivity.** `brief_blocks()` (`src/score23.py:50-61`) uses the same kernel as Vendi (`kernel()`, `:46-47`). For brief i with c_i pages it computes

```
W_i  = (sum of k over ordered same-brief pairs, self-pairs removed) / (c_i (c_i - 1))
B_ij = mean of k over all pages of brief i x all pages of brief j      (B_ii = 0)
```

`wa()` (`src/score23.py:64-70`) then takes brief weights q (all 1 for the estimate, draw counts in a bootstrap replicate):

```
W  = sum_i q_i W_i / sum_i q_i
A  = sum_ij q_i q_j B_ij / ( (sum q)^2 - sum q^2 )
content sensitivity = (W - A) / (1 - A)
```

The denominator of A drops the pairs between two copies of one brief. Content sensitivity is 1 when each brief's pages are identical and briefs are unrelated, and about 0 when pages ignore the brief (`tests/test_score23.py:35-40`).

**Brief sets.** Both are computed over every set in the run, so all sets share them:

| Measure | Briefs used | Line |
| --- | --- | --- |
| W, A, content sensitivity | at least 2 pages in every set | `src/score23.py:144` |
| Vendi % of human | the human page is ok and every set has at least 1 page | `src/score23.py:143`, `:145` |

In "All pages" mode every human page counts as ok (`:143`).

**Vendi % of human.** Each draw takes one random page per brief from a set, to match the human set's one page per brief (`src/score23.py:154`). The score is the mean Vendi over `--draws` draws (default 200), divided by the human Vendi on the same briefs, times 100 (`:153`, `:155`).

**Intervals.** Each of `--boot` replicates (default 2000) draws two things at once (`src/score23.py:157`):

- a bootstrap weight vector over the W, A briefs (briefs drawn with replacement, as counts). Content sensitivity is recomputed with `wa(..., q)` and the interval is the 2.5th and 97.5th percentiles (`:163`, `:165`);
- a half-sample of the Vendi briefs (half, no repeats). Human Vendi is recomputed on that half (`:160`). Each set gets one random page draw on it (`:163`). The interval comes from `half_interval()` (`:166`).

One draw per replicate means the Vendi interval also carries the draw-to-draw spread, so it is a little wide (`src/score23.py:35-37`).

**`--compare A,B`** prints B - A for both measures, using the same replicates for both sets, so the briefs stay paired (`src/score23.py:172-176`).

**Minimum.** A brief set under 50 briefs (`MIN_BRIEFS`, `src/score23.py:43`) is printed with "too few briefs: reported, not interpreted" (`:146-147`). This is rule 4 of `quality/study23_broken_rule.md`.

### Why Vendi intervals use half-samples

The bootstrap draws briefs with replacement, so about a third of each replicate is copies. A copy adds a page identical to one already present, which lowers Vendi, and lowers it more the more diverse the set. In Vendi % of human the human denominator falls most, so replicates sit above the estimate and the interval shifts up. A simulation (`scripts/vendi_interval_sim.py`, results in `quality/vendi_interval_sim.md`) drew 500 studies of 76 briefs from the 448 Study 1 briefs, where the true value is known. On color roles the old percentile interval covered only 81.8% to 82.6% for Qwen and Gemma % of human, all misses above. Half-samples covered 92.6% to 98.0% on every tested row, with a mild lean to misses below on color. Content sensitivity keeps the bootstrap, because `wa()` already leaves out the pairs between copies of one brief. The simulation did not cover the 200 page draws, nor the interaction and decoration tracks.

### Commands to reproduce a table

Study 1 (REPO_MAP.md "Score sets against human" row; first `--set` is the reference; always pass `--ids` because `human` holds extra pages):

```
.venv/bin/python -m src.score --set human=data/renders/human --set sonnet_b1=data/renders/sonnet_batch1 --ids <ids>
```

Add `--exclude <file>.json` to drop broken briefs (REPO_MAP.md "Score without broken pages" row) and `--vectors color.npz [--sigma S]` for a style track. The v5 folders are `data/renders/sonnet_v5_batch1`, `qwen_inst_v5_batch1`, `gemma_it_v5_batch1` (and `_batch2`), with exclude files in `data/renders/v5_blind/exclude_<set>_b{1,2}.json`. I did not find the exact ids file and flags that produced the reported Study 1 tables written down in the repo.

Studies 2-3 (REPO_MAP.md "Score a Studies 2-3 table" row):

```
.venv/bin/python -m src.score23 --ids briefs/study23_ids.txt --human data/renders/human \
  --human-broken data/renders/v4_blind_rest/broken_449_human_qwen.json \
  --set qwen_none=qwen_inst_v5:qwen --set qwen_nudge=qwen_inst_v5_nudge:qwen_nudge \
  --broken data/renders/v5_blind/broken.json --broken data/renders/study2_b345_blind/broken.json \
  --broken data/renders/study3_design_qwen_blind/broken.json \
  --compare qwen_none,qwen_nudge [--vectors color.npz]
```

Sampling sets (for example `--set qwen_temp07=qwen_inst_v5_temp07:qwen_inst_v5_temp07`) take `--broken data/renders/study3_sampling_final_broken.json`. Defaults: `--draws 200 --boot 2000 --seed 0`.

### Tests

`.venv/bin/python -m tests.test_score` and `.venv/bin/python -m tests.test_score23` both print "all checks passed" (exit 0, run 2026-12-18). `test_score` covers the Vendi cases, `compare()`, `half_interval()`, the RBF kernel, fixed sigma and the argument errors. `test_score23` checks W and A against a brute-force pair loop (with bootstrap weights) and the `pages()` rules.

[Back to contents](#contents)

## Study 1 results: Vendi scores

Study 1 asks whether one page per brief from each model is as varied as the human pages for the same briefs. The pages are the v5 round (`prompts/instruct_v5.txt`), batches 1 and 2, on the 449 audited v4 briefs. Each track gets its own Vendi score. Batch 1 is the main run and batch 2 is the repeat. All numbers below were computed on 2026-12-18 with the current `src/score.py`, which uses half-sample intervals.

### What existed before this run

| File | What it holds | Status |
| --- | --- | --- |
| `data/renders/v4_full_scores.txt`, `v4_*_scores.txt`, `v4_*_brokenfree.txt` | Part 0 layout scores of the old v4 pages (`prompts/instruct.txt`, sets `sonnet`, `qwen_inst`, `gemma_it`) | Old pages. Not Study 1. |
| `data/renders/v5_scores/*.txt`, `SUMMARY.md` (2026-12-13) | All six tracks, v5 batches 1 and 2, each model scored alone against human | Bootstrap intervals, from before the 2026-12-18 switch to half-samples. The broken-free runs dropped only that model's and the human broken briefs (386 Sonnet, 241 Qwen, 328 Gemma briefs in batch 1). |
| `quality/style_track.md` | The 2026-11-18 style plan | Superseded by `STYLE_METHODS.md`. Holds no scores. |

The all-pages point estimates below match `data/renders/v5_scores` exactly. Only the intervals and permutation p values differ, because the seed draws differ and the interval method changed. No git commit records Study 1 scores: `git log --oneline` shows none, and `data/` is not in git.

### Pages and briefs

- **Briefs.** The 449 ids with `in_part0 = y` in `briefs/design2code_v4_audit.csv`. They are the same 449 as `data/renders/v5_blind/ids.txt` (checked with a set comparison). Stored one per line in `briefs/study1_ids.txt` and passed with `--ids`, because `data/renders/human` holds extra pages.
- **Rules check and retries.** Study 1 retry pages replaced their originals inside the batch folders, and the originals sit in `flagged/`. `final.jsonl` lists no page as `broken` for any of the six folders: Qwen batch 1 has 8 retries, Qwen batch 2 has 3, Gemma batch 2 has 1. Sonnet batches 1 and 2 and Gemma batch 1 flagged no page, so they have no `final.jsonl`. No page is dropped for the rules.
- **Pages missing from a track.** Sonnet page 2293 is a refusal and has no style vectors, so every style track scores 448 briefs. `src.style` writes no decoration vector when a page's element area is 0 (`src/style.py:649`). That drops Qwen 10297 and 11825 in batch 1 and Qwen 12634, 1405, 7331, 7864 in batch 2. Qwen 11825 also lacks typography in batch 1. `src.score` scores only the ids every set has (`src/score.py:121`), so a missing page drops the brief from all four sets.
- **Typography.** `typography.npz` exists in `human` and all six v5 folders. The 2026-12-18 font round added scores only for families that had none, and `src/style.py` withholds `typography.npz` from any folder that uses an unscored family, so these files were already complete and did not change.
- **Color sigma.** 15.9799 Lab, the median pair distance of the 449 human pages (recomputed here, matching `STYLE_METHODS.md`). Passed with `--sigma` in every color run, so the broken-free runs use the same scale.

### Broken-free set

Study 1 drops a brief from every set when any of its pages is broken (`src/score.py:122-124`). `scripts/study1_exclude.py OUT_DIR` writes the combined exclude files `study1_exclude_b1.json` and `study1_exclude_b2.json` from these sources.

| Source | Entries used |
| --- | --- |
| `data/renders/v4_blind_rest/broken_449_human_qwen.json` | the 56 `human` entries only. Its `qwen_b1` and `qwen_b2` entries rate the old v4 Qwen pages and were left out. |
| `data/renders/v5_blind/broken.json`, batch 1 | `sonnet_b1` 13, `qwen_b1` 175, `gemma_b1` 80 |
| `data/renders/v5_blind/broken.json`, batch 2 | `sonnet_b2` 16, `qwen_b2` 178, `gemma_b2` 86 |

The union leaves 210 briefs in batch 1 and 196 in batch 2. Sonnet's page 2293 is in the broken list. Qwen's broken pages remove most of the dropped briefs.

### Commands

From the repo root, one command reproduces every Study 1 number:

```
scripts/score_study1.sh OUT_DIR embeddings color color_roles typography interaction decoration
```

It writes the exclude files with `scripts/study1_exclude.py`, then runs `src.score` for each batch and track in both modes, with `--boot 2000` and the default `--seed 0`:

```
.venv/bin/python -m src.score --set human=data/renders/human \
  --set sonnet=data/renders/sonnet_v5_batch$b --set qwen=data/renders/qwen_inst_v5_batch$b \
  --set gemma=data/renders/gemma_it_v5_batch$b --ids <briefs/study1_ids.txt, comma-joined> \
  --vectors $t.npz --boot 2000 [--sigma 15.9799 for color] [--exclude OUT_DIR/study1_exclude_b$b.json]
```

`$t` is `embeddings`, `color`, `color_roles`, `typography`, `interaction` or `decoration`, and `$b` is 1 or 2. Raw outputs go to `OUT_DIR/b{1,2}_<track>_{all,brokenfree}.txt`, and `scripts/study1_tables.py` builds `OUT_DIR/tables.md`. A rerun on 2026-12-18 reproduced the layout outputs byte for byte, and the table script reproduces the tables below from the original outputs.

### How to read the tables

- **Vendi** is the effective number of distinct designs among the briefs scored. Layout is the DINOv2 embedding of the wireframe (`embeddings.npz`). Color is RBF Vendi at sigma 15.98. The other tracks use a cosine kernel.
- **Difference** is the model minus human. The 95% interval comes from 2,000 paired half-samples (`src/score.py:78-85`). The p value comes from 2,000 paired permutations (`src/score.py:88-99`). The interval and the p value come from different procedures, so they can disagree near 0.05.
- **% of human** is the model's Vendi divided by the human Vendi on the same briefs. It is a point estimate with no interval of its own.
- **Pair distance** is the check measure. Its difference and p come from the same run.
- **Finding rule** (`STYLE_METHODS.md`, "Scoring rules for every component"). A finding needs both measures in the same direction with p < 0.05, in both batches, on the broken-free set. Color must also hold at 0.5 sigma and 2 sigma. The era check against professional human pages is not run: `quality/rater_B.csv` has 0 of 257 labels.

### Batch 1, all pages

| Track | Briefs | Human | Model | Vendi | Diff [95% CI] | p | % of human | Pair dist diff, p |
|---|---|---|---|---|---|---|---|---|
| layout | 449 | 1.932 | Sonnet | 1.774 | -0.157 [-0.218, -0.096] | 0.000 | 91.8% | -0.014, 0.000 |
| layout | 449 | 1.932 | Qwen | 1.885 | -0.047 [-0.116, +0.024] | 0.208 | 97.6% | -0.002, 0.716 |
| layout | 449 | 1.932 | Gemma | 1.731 | -0.201 [-0.258, -0.143] | 0.000 | 89.6% | -0.016, 0.000 |
| color | 448 | 6.364 | Sonnet | 7.125 | +0.761 [-0.133, +1.665] | 0.148 | 112.0% | +1.357, 0.156 |
| color | 448 | 6.364 | Qwen | 4.862 | -1.502 [-2.340, -0.582] | 0.003 | 76.4% | -4.302, 0.000 |
| color | 448 | 6.364 | Gemma | 3.958 | -2.406 [-3.213, -1.622] | 0.000 | 62.2% | -5.954, 0.000 |
| color_roles | 448 | 12.739 | Sonnet | 11.646 | -1.094 [-2.230, +0.011] | 0.150 | 91.4% | -0.053, 0.000 |
| color_roles | 448 | 12.739 | Qwen | 5.556 | -7.183 [-8.062, -6.267] | 0.000 | 43.6% | -0.128, 0.000 |
| color_roles | 448 | 12.739 | Gemma | 5.680 | -7.059 [-7.883, -6.173] | 0.000 | 44.6% | -0.128, 0.000 |
| typography | 447 | 2.939 | Sonnet | 2.442 | -0.497 [-0.600, -0.391] | 0.000 | 83.1% | -0.034, 0.000 |
| typography | 447 | 2.939 | Qwen | 1.502 | -1.436 [-1.530, -1.348] | 0.000 | 51.1% | -0.112, 0.000 |
| typography | 447 | 2.939 | Gemma | 1.377 | -1.561 [-1.652, -1.471] | 0.000 | 46.9% | -0.129, 0.000 |
| interaction | 448 | 2.693 | Sonnet | 1.957 | -0.735 [-0.891, -0.582] | 0.000 | 72.7% | -0.141, 0.000 |
| interaction | 448 | 2.693 | Qwen | 1.726 | -0.966 [-1.113, -0.820] | 0.000 | 64.1% | -0.182, 0.000 |
| interaction | 448 | 2.693 | Gemma | 1.529 | -1.163 [-1.313, -1.031] | 0.000 | 56.8% | -0.222, 0.000 |
| decoration | 446 | 1.290 | Sonnet | 1.250 | -0.040 [-0.075, -0.007] | 0.029 | 96.9% | -0.011, 0.001 |
| decoration | 446 | 1.290 | Qwen | 1.293 | +0.003 [-0.033, +0.038] | 0.901 | 100.2% | -0.000, 0.909 |
| decoration | 446 | 1.290 | Gemma | 1.312 | +0.021 [-0.014, +0.056] | 0.334 | 101.7% | +0.005, 0.196 |

### Batch 1, broken-free (interpreted)

| Track | Briefs | Human | Model | Vendi | Diff [95% CI] | p | % of human | Pair dist diff, p |
|---|---|---|---|---|---|---|---|---|
| layout | 210 | 1.959 | Sonnet | 1.766 | -0.194 [-0.272, -0.116] | 0.000 | 90.1% | -0.018, 0.000 |
| layout | 210 | 1.959 | Qwen | 1.745 | -0.214 [-0.292, -0.133] | 0.000 | 89.1% | -0.019, 0.000 |
| layout | 210 | 1.959 | Gemma | 1.674 | -0.286 [-0.360, -0.208] | 0.000 | 85.5% | -0.025, 0.000 |
| color | 210 | 6.837 | Sonnet | 6.485 | -0.352 [-1.611, +0.949] | 0.657 | 94.9% | -0.364, 0.826 |
| color | 210 | 6.837 | Qwen | 3.935 | -2.902 [-4.092, -1.623] | 0.000 | 57.6% | -7.440, 0.000 |
| color | 210 | 6.837 | Gemma | 3.282 | -3.554 [-4.650, -2.352] | 0.000 | 48.0% | -9.143, 0.000 |
| color_roles | 210 | 12.211 | Sonnet | 10.679 | -1.532 [-2.949, -0.122] | 0.126 | 87.5% | -0.062, 0.000 |
| color_roles | 210 | 12.211 | Qwen | 5.313 | -6.897 [-7.956, -5.856] | 0.000 | 43.5% | -0.139, 0.000 |
| color_roles | 210 | 12.211 | Gemma | 5.392 | -6.819 [-7.889, -5.716] | 0.000 | 44.2% | -0.141, 0.000 |
| typography | 210 | 2.928 | Sonnet | 2.504 | -0.425 [-0.577, -0.267] | 0.000 | 85.5% | -0.030, 0.000 |
| typography | 210 | 2.928 | Qwen | 1.502 | -1.427 [-1.561, -1.302] | 0.000 | 51.3% | -0.113, 0.000 |
| typography | 210 | 2.928 | Gemma | 1.389 | -1.540 [-1.681, -1.407] | 0.000 | 47.4% | -0.131, 0.000 |
| interaction | 210 | 2.830 | Sonnet | 2.041 | -0.790 [-1.007, -0.576] | 0.000 | 72.1% | -0.152, 0.000 |
| interaction | 210 | 2.830 | Qwen | 1.707 | -1.123 [-1.312, -0.946] | 0.000 | 60.3% | -0.209, 0.000 |
| interaction | 210 | 2.830 | Gemma | 1.545 | -1.285 [-1.476, -1.108] | 0.000 | 54.6% | -0.246, 0.000 |
| decoration | 210 | 1.285 | Sonnet | 1.267 | -0.018 [-0.067, +0.028] | 0.520 | 98.6% | -0.007, 0.116 |
| decoration | 210 | 1.285 | Qwen | 1.298 | +0.013 [-0.036, +0.060] | 0.698 | 101.0% | +0.001, 0.768 |
| decoration | 210 | 1.285 | Gemma | 1.331 | +0.046 [-0.007, +0.099] | 0.138 | 103.6% | +0.009, 0.095 |

### Batch 2, all pages (repeat)

| Track | Briefs | Human | Model | Vendi | Diff [95% CI] | p | % of human | Pair dist diff, p |
|---|---|---|---|---|---|---|---|---|
| layout | 449 | 1.932 | Sonnet | 1.779 | -0.152 [-0.215, -0.091] | 0.000 | 92.1% | -0.013, 0.000 |
| layout | 449 | 1.932 | Qwen | 1.886 | -0.045 [-0.113, +0.023] | 0.213 | 97.6% | -0.001, 0.662 |
| layout | 449 | 1.932 | Gemma | 1.746 | -0.186 [-0.238, -0.131] | 0.000 | 90.4% | -0.014, 0.000 |
| color | 448 | 6.364 | Sonnet | 6.910 | +0.546 [-0.331, +1.403] | 0.281 | 108.6% | +1.367, 0.158 |
| color | 448 | 6.364 | Qwen | 5.113 | -1.251 [-2.105, -0.342] | 0.014 | 80.3% | -4.042, 0.000 |
| color | 448 | 6.364 | Gemma | 4.004 | -2.360 [-3.180, -1.545] | 0.000 | 62.9% | -5.946, 0.000 |
| color_roles | 448 | 12.739 | Sonnet | 11.533 | -1.207 [-2.384, -0.059] | 0.104 | 90.5% | -0.055, 0.000 |
| color_roles | 448 | 12.739 | Qwen | 5.742 | -6.998 [-7.843, -6.107] | 0.000 | 45.1% | -0.125, 0.000 |
| color_roles | 448 | 12.739 | Gemma | 5.551 | -7.189 [-8.054, -6.303] | 0.000 | 43.6% | -0.135, 0.000 |
| typography | 448 | 2.940 | Sonnet | 2.441 | -0.499 [-0.595, -0.402] | 0.000 | 83.0% | -0.034, 0.000 |
| typography | 448 | 2.940 | Qwen | 1.493 | -1.448 [-1.537, -1.348] | 0.000 | 50.8% | -0.113, 0.000 |
| typography | 448 | 2.940 | Gemma | 1.365 | -1.576 [-1.662, -1.485] | 0.000 | 46.4% | -0.131, 0.000 |
| interaction | 448 | 2.693 | Sonnet | 1.998 | -0.695 [-0.854, -0.549] | 0.000 | 74.2% | -0.133, 0.000 |
| interaction | 448 | 2.693 | Qwen | 1.741 | -0.952 [-1.099, -0.813] | 0.000 | 64.6% | -0.182, 0.000 |
| interaction | 448 | 2.693 | Gemma | 1.462 | -1.231 [-1.378, -1.098] | 0.000 | 54.3% | -0.235, 0.000 |
| decoration | 444 | 1.289 | Sonnet | 1.250 | -0.039 [-0.073, -0.007] | 0.040 | 97.0% | -0.010, 0.001 |
| decoration | 444 | 1.289 | Qwen | 1.311 | +0.022 [-0.015, +0.060] | 0.298 | 101.7% | +0.004, 0.333 |
| decoration | 444 | 1.289 | Gemma | 1.319 | +0.031 [-0.005, +0.066] | 0.182 | 102.3% | +0.006, 0.087 |

### Batch 2, broken-free (repeat, interpreted)

| Track | Briefs | Human | Model | Vendi | Diff [95% CI] | p | % of human | Pair dist diff, p |
|---|---|---|---|---|---|---|---|---|
| layout | 196 | 1.924 | Sonnet | 1.775 | -0.149 [-0.219, -0.072] | 0.001 | 92.3% | -0.013, 0.006 |
| layout | 196 | 1.924 | Qwen | 1.767 | -0.158 [-0.237, -0.077] | 0.000 | 91.8% | -0.013, 0.003 |
| layout | 196 | 1.924 | Gemma | 1.640 | -0.285 [-0.355, -0.212] | 0.000 | 85.2% | -0.026, 0.000 |
| color | 196 | 6.282 | Sonnet | 6.622 | +0.340 [-0.813, +1.536] | 0.638 | 105.4% | +1.863, 0.222 |
| color | 196 | 6.282 | Qwen | 4.122 | -2.159 [-3.266, -1.021] | 0.000 | 65.6% | -6.282, 0.000 |
| color | 196 | 6.282 | Gemma | 3.142 | -3.140 [-4.145, -2.039] | 0.000 | 50.0% | -8.224, 0.000 |
| color_roles | 196 | 10.771 | Sonnet | 10.315 | -0.456 [-1.828, +0.946] | 0.637 | 95.8% | -0.047, 0.012 |
| color_roles | 196 | 10.771 | Qwen | 5.498 | -5.273 [-6.293, -4.222] | 0.000 | 51.0% | -0.105, 0.000 |
| color_roles | 196 | 10.771 | Gemma | 5.278 | -5.493 [-6.490, -4.454] | 0.000 | 49.0% | -0.124, 0.000 |
| typography | 196 | 2.945 | Sonnet | 2.497 | -0.448 [-0.595, -0.301] | 0.000 | 84.8% | -0.031, 0.000 |
| typography | 196 | 2.945 | Qwen | 1.467 | -1.478 [-1.614, -1.344] | 0.000 | 49.8% | -0.119, 0.000 |
| typography | 196 | 2.945 | Gemma | 1.363 | -1.582 [-1.706, -1.453] | 0.000 | 46.3% | -0.135, 0.000 |
| interaction | 196 | 2.890 | Sonnet | 2.044 | -0.846 [-1.059, -0.642] | 0.000 | 70.7% | -0.164, 0.000 |
| interaction | 196 | 2.890 | Qwen | 1.734 | -1.157 [-1.359, -0.966] | 0.000 | 60.0% | -0.222, 0.000 |
| interaction | 196 | 2.890 | Gemma | 1.434 | -1.457 [-1.643, -1.273] | 0.000 | 49.6% | -0.281, 0.000 |
| decoration | 196 | 1.243 | Sonnet | 1.274 | +0.031 [-0.009, +0.069] | 0.157 | 102.5% | +0.001, 0.823 |
| decoration | 196 | 1.243 | Qwen | 1.323 | +0.080 [+0.036, +0.125] | 0.004 | 106.4% | +0.014, 0.007 |
| decoration | 196 | 1.243 | Gemma | 1.321 | +0.079 [+0.033, +0.126] | 0.006 | 106.3% | +0.015, 0.006 |

### Color at 0.5 sigma and 2 sigma

The color finding rule also needs the same direction at sigma 7.99 and 31.96. Model minus human Vendi, with p:

| Run | Sonnet 7.99 | Sonnet 31.96 | Qwen 7.99 | Qwen 31.96 | Gemma 7.99 | Gemma 31.96 |
|---|---|---|---|---|---|---|
| Batch 1, all | +7.206, 0.008 | +0.069, 0.568 | -6.516, 0.008 | -0.491, 0.000 | -11.871, 0.000 | -0.675, 0.000 |
| Batch 1, broken-free | +2.486, 0.459 | -0.188, 0.321 | -10.476, 0.001 | -0.855, 0.000 | -13.351, 0.000 | -1.018, 0.000 |
| Batch 2, all | +6.085, 0.023 | +0.046, 0.675 | -5.497, 0.023 | -0.454, 0.000 | -11.625, 0.000 | -0.657, 0.000 |
| Batch 2, broken-free | +4.386, 0.168 | +0.064, 0.723 | -7.459, 0.006 | -0.682, 0.000 | -12.097, 0.000 | -0.859, 0.000 |

### Finding rule applied

| Track | Sonnet 5.5 | Qwen2.5-Coder-3B | Gemma 3 4B |
|---|---|---|---|
| layout | less varied | less varied (broken-free only) | less varied |
| color | no finding | less varied | less varied |
| color_roles | no finding (pair distance only) | less varied | less varied |
| typography | less varied | less varied | less varied |
| interaction | less varied | less varied | less varied |
| decoration | no finding | no finding (batch 2 only, more varied) | no finding (batch 2 only, more varied) |

None of these has passed the era check yet.

### Human baseline

The human pages are the reference in every run, so their Vendi changes only with the brief set. On all 449 briefs, human Vendi is 1.93 for layout, 6.36 for color, 12.74 for color roles, 2.94 for typography, 2.69 for interaction and 1.29 for decoration. Dropping broken briefs moves human color roles the most: 12.74 on 449 briefs, 12.21 on batch 1's 210 and 10.77 on batch 2's 196. The two broken-free sets differ, so a batch 1 broken-free number and a batch 2 broken-free number are not directly comparable. The human pages include 56 rated broken in the v4 rating, and those briefs are dropped from every set.

### Claude Sonnet 5.5

Broken-free, Sonnet is the closest of the three models to human on every track except decoration. It is clearly less varied in layout (90.1% of human, broken-free batch 1), typography (85.5%) and interaction (72.1%), and all three hold in batch 2. On color its Vendi is above human on all pages (112.0%) and below human broken-free (94.9%), and neither difference is significant. At 0.5 sigma it is more varied than human on all pages (p = 0.008 and 0.023), but not broken-free. For color roles the pair-distance check is significant in every run while Vendi is not (p 0.10 to 0.64). In batch 1 broken-free the Vendi interval excludes 0 but the permutation p is 0.126, so the rule records no finding. Its decoration gap appears on all pages (p = 0.029 and 0.040) and disappears broken-free, so it does not count. Sonnet has the fewest broken pages (13 and 16), and page 2293 is a refusal.

### Qwen2.5-Coder-3B-Instruct

Qwen's layout depends on broken pages. On all pages it is 97.6% of human with p about 0.21 in both batches. Broken-free it falls to 89.1% and 91.8% with p ≤ 0.001, close to Sonnet. Its 175 and 178 broken pages therefore add layout variety that the sound pages lack. On the style tracks Qwen is far below human: color 57.6%, color roles 43.5%, typography 51.3% and interaction 60.3% (broken-free batch 1). All of these hold in both batches and, for color, at all three sigmas. Decoration shows no gap in batch 1 (p = 0.698). It is more varied than human in batch 2 broken-free (+0.080, p = 0.004), so it fails the two-batch rule. Qwen's broken pages also drive the shrinking of the broken-free set to 210 and 196 briefs. Every Study 1 comparison is therefore limited to briefs where Qwen produced a sound page.

### Gemma 3 4B-it

Broken-free, Gemma is the least varied model on layout, color, typography and interaction, and about level with Qwen on color roles. Broken-free batch 1 gives layout 85.5% of human, color 48.0%, color roles 44.2%, typography 47.4% and interaction 54.6%. Every one of these holds in batch 2 and passes both measures, and color holds at all three sigmas. Its layout gap is the largest of the three models in both batches (-0.286 and -0.285). Decoration is at or above human in every run. It is significant only in batch 2 broken-free (+0.079, p = 0.006), so the rule records no finding. Gemma has 80 and 86 broken pages, fewer than Qwen and more than Sonnet.

### Caveats

- The broken-free set is the union of four sets' broken briefs, so it keeps the briefs where every model produced a sound page. It is not the per-model set used in `data/renders/v5_scores` (386, 241 and 328 briefs). The two choices can give different numbers.
- Batch 1 and batch 2 agree in direction and significance on every track except decoration. There Qwen and Gemma move from no difference in batch 1 to more varied than human in batch 2 broken-free.
- The README plan also lists a pooled-models score and content–design coupling for Study 1. Neither was computed here, and no script in `src/` computes the pooled score (checked with `grep -n pool src/score.py`).
- The UIClip layout cross-check and the structure score in `STYLE_METHODS.md` have no outputs in the Study 1 render folders, and no module in `src/` mentions UIClip (checked with `grep -rli uiclip src/`). Only `embeddings.npz` is scored for layout.

[Back to contents](#contents)

## Study 3 results: Vendi and content sensitivity

### How the tables were made

`scripts/score_study3.sh` runs `src.score23` once for the design table and once per sampling lever, for each style track, with half-sample Vendi intervals (`src/score.py:78`, `half_interval`) and bootstrap intervals for content sensitivity:

```
scripts/score_study3.sh OUT_DIR embeddings color color_roles interaction decoration typography
```

- **Design-instruction table:** 9 sets (`sonnet`, `qwen`, `gemma` at `none`, `nudge`, `brainstorm`) in one run.
- **Sampling tables:** one run per lever, as rule 7 of `quality/study23_broken_rule.md` and `quality/study3_sampling.md` require ("one common brief set per lever table"). Temperature: `qwen` and `gemma` at `none`, `temp07`, `temp13`. top_p: the same two models at `none`, `topp080`, `topp095`. Each run has 6 sets. Sonnet rejects non-default sampling and has no sampling levers. Before 2026-12-18 all 10 sampling sets ran as one table, which is stricter than the rule and left broken-free W and A on 45 briefs.
- **Ratings:** every run reads `data/renders/study2_default_broken.json` for the `none` level (the v5 and batch 3-5 ratings with the 10 default-level retry pages re-rated) and the human ratings from `data/renders/v4_blind_rest/broken_449_human_qwen.json`. The design run adds `data/renders/study3_design_{sonnet,qwen,gemma}_blind/broken.json`. The sampling runs add `data/renders/study3_sampling_final_broken.json`, which `scripts/combine_sampling_ratings.py` rebuilds from the full-run ratings, the check-stage ratings and the 20 retry verdicts.
- **Tracks:** `--vectors` is `embeddings.npz` (layout), `color.npz`, `color_roles.npz`, `interaction.npz`, `decoration.npz` or `typography.npz`. Color uses the RBF kernel with sigma = 18.427, the median pair distance of the human pages. The other tracks use cosine.
- **Outputs:** `/private/tmp/claude-501/s/737136525056/scratchpad/final/design_<track>.txt` and `sampling_{temp,topp}_<track>.txt`, run on 2026-12-18. The tables below are generated from those files by `/private/tmp/claude-501/s/737136525056/scratchpad/final/tables.py`, not copied by hand.

Each run uses one common brief set for all its sets. W and A need 2 or more pages per brief in every set. Vendi needs an ok human page and 1 or more pages in every set (`src/score23.py:144-145`). A brief set under 50 is flagged "too few briefs: reported, not interpreted" (`src/score23.py:146`, rule 4 of `quality/study23_broken_rule.md`). Every broken-free brief set is now at or above 50. The temperature table's W and A set has 51 briefs, one above the minimum, so any change to the Qwen or Gemma ratings needs a recount.

| Run | Block | W, A briefs | Vendi briefs |
| --- | --- | --- | --- |
| Design | All pages | 100 | 100 |
| Design | Broken-free | 65 | 76 |
| Sampling, temperature | All pages | 100 | 100 |
| Sampling, temperature | Broken-free | 51 | 69 |
| Sampling, top_p | All pages | 100 | 100 |
| Sampling, top_p | Broken-free | 69 | 78 |

Temperature all pages: decoration uses 96 W, A briefs and 99 Vendi briefs, typography 97 and 99.

Human Vendi, the denominator of "Vendi % of human". 86 of the 100 human pages are ok in every file.

| Track | Design, all pages | Design, broken-free | Temperature, broken-free | top_p, broken-free |
| --- | --- | --- | --- | --- |
| Layout | 1.851 | 1.835 | 1.834 | 1.837 |
| Color | 5.519 | 5.771 | 5.574 | 5.939 |
| Color roles | 12.123 | 11.331 | 11.246 | 11.728 |
| Interaction | 2.734 | 2.791 | 2.829 | 2.846 |
| Decoration | 1.305 | 1.297 | 1.312 | 1.292 |
| Typography | 2.875 | 2.920 | 2.866 | 2.883 |

The denominator changes with the brief set. Compare percentages only within one table and block. For the same reason, the `none` rows differ a little between the design table and the two sampling tables (Qwen layout broken-free: 95.1, 94.3 and 94.9).

How to read the measures. Vendi % of human scores one random page per brief against the human page for the same briefs, so it measures variety across briefs. Content sensitivity (CS) is (W − A) / (1 − A). It is high when pages for the same brief agree more than pages for different briefs. A drop in CS means the brief decides less of the page.

### Design instruction, broken-free (main table)

Vendi is % of human. Differences are level minus `none`, with 95% intervals. `*` marks an interval that excludes 0. W and A on 65 briefs, Vendi on 76.

| Track | Model | Vendi none → nudge → brainstorm | ΔVendi nudge | ΔVendi brainstorm | CS none | ΔCS nudge | ΔCS brainstorm |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Layout | Sonnet | 92.3 → 105.2 → 109.6 | +12.9 [5.4, 19.7]* | +17.3 [7.6, 26.9]* | 0.766 | −0.165 [−0.207, −0.123]* | −0.346 [−0.391, −0.302]* |
| Layout | Qwen | 95.1 → 94.8 → 99.9 | −0.3 [−8.1, 7.4] | +4.8 [−3.7, 13.2] | 0.307 | −0.036 [−0.144, 0.075] | −0.090 [−0.180, −0.006]* |
| Layout | Gemma | 89.2 → 93.0 → 92.7 | +3.7 [−3.5, 10.9] | +3.5 [−3.3, 10.2] | 0.552 | −0.111 [−0.185, −0.043]* | −0.074 [−0.145, −0.007]* |
| Color | Sonnet | 87.3 → 112.9 → 133.4 | +25.6 [4.1, 45.5]* | +46.1 [7.0, 78.4]* | 0.781 | −0.283 [−0.372, −0.195]* | −0.656 [−0.724, −0.579]* |
| Color | Qwen | 53.8 → 62.5 → 97.4 | +8.8 [−13.8, 29.3] | +43.7 [5.4, 73.2]* | 0.089 | +0.020 [−0.081, 0.130] | +0.013 [−0.098, 0.129] |
| Color | Gemma | 50.6 → 74.1 → 80.7 | +23.5 [1.5, 41.6]* | +30.1 [2.0, 52.5]* | 0.535 | −0.050 [−0.196, 0.099] | −0.350 [−0.454, −0.235]* |
| Color roles | Sonnet | 87.8 → 123.8 → 140.1 | +36.0 [16.2, 55.3]* | +52.3 [27.0, 75.4]* | 0.617 | −0.225 [−0.293, −0.152]* | −0.424 [−0.494, −0.350]* |
| Color roles | Qwen | 46.5 → 47.0 → 55.3 | +0.5 [−10.7, 12.0] | +8.9 [−3.9, 21.2] | 0.217 | −0.064 [−0.150, 0.027] | −0.102 [−0.190, −0.011]* |
| Color roles | Gemma | 45.3 → 60.7 → 66.0 | +15.4 [3.1, 26.5]* | +20.7 [5.6, 33.6]* | 0.521 | −0.171 [−0.236, −0.102]* | −0.321 [−0.391, −0.251]* |
| Interaction | Sonnet | 65.6 → 63.8 → 46.8 | −1.8 [−12.0, 8.7] | −18.8 [−28.6, −9.4]* | 0.654 | −0.052 [−0.176, 0.074] | −0.470 [−0.600, −0.329]* |
| Interaction | Qwen | 59.7 → 66.7 → 70.1 | +7.0 [−4.6, 18.4] | +10.4 [−1.0, 21.8] | 0.055 | +0.044 [−0.128, 0.216] | −0.039 [−0.194, 0.114] |
| Interaction | Gemma | 54.7 → 64.5 → 65.0 | +9.9 [−1.4, 20.5] | +10.3 [−1.0, 21.4] | 0.280 | +0.030 [−0.143, 0.182] | −0.042 [−0.210, 0.115] |
| Decoration | Sonnet | 97.2 → 95.1 → 101.3 | −2.1 [−7.1, 2.3] | +4.1 [−2.2, 10.4] | 0.742 | −0.172 [−0.266, −0.077]* | −0.479 [−0.547, −0.406]* |
| Decoration | Qwen | 101.2 → 102.3 → 105.5 | +1.0 [−5.4, 8.1] | +4.3 [−3.3, 11.8] | 0.244 | −0.042 [−0.173, 0.096] | −0.144 [−0.255, −0.018]* |
| Decoration | Gemma | 103.1 → 107.8 → 107.1 | +4.7 [−2.8, 11.6] | +4.0 [−2.6, 10.4] | 0.590 | −0.212 [−0.303, −0.119]* | −0.297 [−0.400, −0.186]* |
| Typography | Sonnet | 81.7 → 75.8 → 89.6 | −5.8 [−10.7, −1.1]* | +7.9 [0.9, 14.6]* | 0.708 | −0.035 [−0.092, 0.026] | −0.406 [−0.470, −0.338]* |
| Typography | Qwen | 52.6 → 60.1 → 61.2 | +7.5 [0.5, 14.4]* | +8.7 [0.6, 16.5]* | 0.139 | −0.039 [−0.150, 0.076] | −0.058 [−0.167, 0.053] |
| Typography | Gemma | 47.9 → 64.8 → 61.5 | +16.8 [11.2, 22.3]* | +13.5 [7.2, 19.7]* | 0.590 | −0.223 [−0.340, −0.102]* | −0.259 [−0.379, −0.133]* |

### Design instruction, all pages

Same layout as above. Point values only. `*` marks an interval that excludes 0. 100 briefs.

| Track | Model | Vendi none → nudge → brainstorm | ΔVendi nudge, brainstorm | ΔCS nudge, brainstorm |
| --- | --- | --- | --- | --- |
| Layout | Sonnet | 91.2 → 106.5 → 110.2 | +15.3*, +19.0* | −0.171*, −0.364* |
| Layout | Qwen | 99.8 → 100.9 → 107.3 | +1.2, +7.5 | −0.022, −0.068* |
| Layout | Gemma | 90.5 → 93.8 → 94.1 | +3.3, +3.6 | −0.074*, −0.070* |
| Color | Sonnet | 93.9 → 120.5 → 149.9 | +26.6*, +56.0* | −0.228*, −0.572* |
| Color | Qwen | 67.7 → 80.1 → 109.9 | +12.3, +42.2* | +0.007, −0.028 |
| Color | Gemma | 58.7 → 86.4 → 83.7 | +27.8*, +25.1 | −0.009, −0.345* |
| Color roles | Sonnet | 87.8 → 119.1 → 141.3 | +31.3*, +53.5* | −0.182*, −0.413* |
| Color roles | Qwen | 44.4 → 46.1 → 57.2 | +1.7, +12.9* | −0.047*, −0.078* |
| Color roles | Gemma | 43.6 → 58.5 → 61.3 | +14.9*, +17.7* | −0.134*, −0.289* |
| Interaction | Sonnet | 70.4 → 65.5 → 47.0 | −4.8, −23.4* | −0.042, −0.419* |
| Interaction | Qwen | 63.2 → 66.4 → 73.4 | +3.2, +10.2 | +0.024, −0.034 |
| Interaction | Gemma | 54.8 → 66.4 → 66.4 | +11.7*, +11.6* | +0.020, −0.024 |
| Decoration | Sonnet | 96.6 → 94.6 → 101.9 | −2.1, +5.2 | −0.164*, −0.472* |
| Decoration | Qwen | 100.8 → 101.6 → 105.2 | +0.8, +4.4 | +0.027, −0.061* |
| Decoration | Gemma | 102.6 → 106.6 → 106.4 | +4.0, +3.8 | −0.152*, −0.268* |
| Typography | Sonnet | 83.0 → 76.4 → 92.2 | −6.6*, +9.2* | −0.057*, −0.427* |
| Typography | Qwen | 52.4 → 60.0 → 64.6 | +7.6*, +12.2* | −0.032, −0.045 |
| Typography | Gemma | 48.4 → 63.5 → 61.2 | +15.2*, +12.8* | −0.217*, −0.265* |

Every difference marked `*` in both blocks has the same sign in both. The `*` marks disagree in six places:

- Gemma color brainstorm Vendi: +25.1 [−0.1, 45.7] all pages, +30.1 [2.0, 52.5]* broken-free.
- Qwen color roles nudge CS: −0.047 [−0.090, −0.006]* all pages, −0.064 [−0.150, 0.027] broken-free.
- Qwen color roles brainstorm Vendi: +12.9 [2.0, 23.5]* all pages, +8.9 [−3.9, 21.2] broken-free.
- Gemma interaction nudge Vendi: +11.7 [1.6, 22.0]* all pages, +9.9 [−1.4, 20.5] broken-free.
- Gemma interaction brainstorm Vendi: +11.6 [1.2, 22.2]* all pages, +10.3 [−1.0, 21.4] broken-free.
- Sonnet typography nudge CS: −0.057 [−0.107, −0.004]* all pages, −0.035 [−0.092, 0.026] broken-free.

The Qwen default level drops more on removing broken pages than the other models do: color 67.7 to 53.8, layout 99.8 to 95.1.

### Sampling: Vendi, broken-free (main table)

Qwen and Gemma only. Each lever is its own table, so each has its own `none` value. Differences are level minus `none` with 95% intervals. `*` marks an interval that excludes 0. Vendi on 69 briefs (temperature) and 78 (top_p).

| Track | Model | none (temp table) | Δ temp 0.7 | Δ temp 1.3 | none (top_p table) | Δ top_p 0.80 | Δ top_p 0.95 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Layout | Qwen | 94.3 | −3.7 [−11.0, 4.3] | −10.1 [−18.2, −2.0]* | 94.9 | −0.9 [−8.2, 6.3] | +0.3 [−6.6, 7.5] |
| Layout | Gemma | 88.3 | +0.9 [−5.9, 7.3] | −1.1 [−7.2, 5.0] | 88.3 | +1.1 [−4.7, 6.9] | +1.7 [−4.1, 7.4] |
| Color | Qwen | 54.2 | +3.6 [−14.5, 21.9] | +3.0 [−21.0, 24.4] | 51.2 | +0.8 [−16.2, 16.7] | +1.9 [−15.7, 18.2] |
| Color | Gemma | 49.3 | +0.9 [−9.8, 11.6] | −1.6 [−13.0, 9.8] | 48.5 | +0.3 [−8.9, 9.8] | −0.1 [−10.1, 10.4] |
| Color roles | Qwen | 46.1 | −1.4 [−11.5, 8.8] | −3.5 [−14.8, 8.1] | 45.6 | −6.1 [−14.3, 3.1] | −3.4 [−12.1, 6.2] |
| Color roles | Gemma | 45.3 | +0.5 [−7.0, 7.7] | +1.2 [−6.6, 9.1] | 45.2 | −2.4 [−8.9, 4.7] | −3.4 [−10.1, 3.8] |
| Interaction | Qwen | 60.1 | −7.4 [−17.7, 4.3] | −5.0 [−15.7, 7.4] | 58.7 | −6.5 [−16.8, 3.6] | −1.7 [−12.2, 9.8] |
| Interaction | Gemma | 52.3 | −0.9 [−8.9, 7.2] | −1.1 [−9.9, 8.2] | 53.2 | −2.1 [−10.1, 6.1] | −1.2 [−9.5, 7.4] |
| Decoration | Qwen | 100.7 | −3.5 [−9.6, 2.7] | +2.6 [−6.5, 11.4] | 101.8 | −2.4 [−8.7, 4.2] | −2.1 [−7.9, 4.1] |
| Decoration | Gemma | 100.9 | +0.5 [−5.1, 5.9] | −1.2 [−6.5, 4.0] | 103.5 | −0.9 [−5.9, 4.0] | +1.1 [−4.2, 6.5] |
| Typography | Qwen | 52.7 | −4.4 [−9.9, 1.2] | +11.0 [2.6, 19.6]* | 53.2 | −3.9 [−9.3, 1.5] | −3.7 [−9.2, 1.8] |
| Typography | Gemma | 47.7 | −0.1 [−3.0, 2.9] | +0.6 [−2.8, 3.9] | 48.7 | −0.4 [−3.4, 2.3] | −0.0 [−3.1, 3.0] |

### Sampling: content sensitivity, broken-free (main table)

W and A on 51 briefs (temperature) and 69 (top_p).

| Track | Model | none (temp table) | Δ temp 0.7 | Δ temp 1.3 | none (top_p table) | Δ top_p 0.80 | Δ top_p 0.95 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Layout | Qwen | 0.326 | +0.040 [−0.042, 0.129] | −0.196 [−0.289, −0.093]* | 0.308 | +0.047 [−0.027, 0.118] | +0.034 [−0.033, 0.105] |
| Layout | Gemma | 0.565 | +0.026 [−0.044, 0.099] | −0.049 [−0.116, 0.008] | 0.566 | +0.082 [0.033, 0.135]* | +0.010 [−0.027, 0.045] |
| Color | Qwen | 0.023 | +0.052 [−0.060, 0.158] | +0.015 [−0.092, 0.116] | 0.078 | +0.117 [0.036, 0.206]* | −0.053 [−0.146, 0.052] |
| Color | Gemma | 0.497 | +0.058 [−0.031, 0.138] | −0.086 [−0.204, 0.000] | 0.510 | +0.127 [0.059, 0.197]* | +0.063 [−0.000, 0.128] |
| Color roles | Qwen | 0.219 | −0.012 [−0.090, 0.070] | −0.161 [−0.263, −0.063]* | 0.208 | +0.101 [0.017, 0.189]* | −0.019 [−0.094, 0.056] |
| Color roles | Gemma | 0.494 | +0.014 [−0.053, 0.081] | −0.085 [−0.142, −0.020]* | 0.496 | +0.065 [0.013, 0.122]* | +0.011 [−0.041, 0.062] |
| Interaction | Qwen | 0.105 | −0.103 [−0.271, 0.053] | +0.101 [−0.144, 0.339] | 0.068 | −0.069 [−0.224, 0.090] | +0.056 [−0.143, 0.251] |
| Interaction | Gemma | 0.306 | +0.027 [−0.148, 0.193] | −0.019 [−0.180, 0.139] | 0.242 | +0.139 [−0.011, 0.284] | +0.045 [−0.118, 0.217] |
| Decoration | Qwen | 0.176 | +0.081 [−0.049, 0.211] | +0.011 [−0.123, 0.154] | 0.231 | +0.115 [−0.004, 0.228] | −0.023 [−0.137, 0.080] |
| Decoration | Gemma | 0.590 | −0.001 [−0.092, 0.101] | −0.196 [−0.299, −0.098]* | 0.593 | +0.089 [0.023, 0.150]* | +0.022 [−0.040, 0.083] |
| Typography | Qwen | 0.176 | +0.049 [−0.102, 0.181] | −0.119 [−0.263, 0.033] | 0.141 | +0.171 [0.037, 0.301]* | +0.104 [0.003, 0.198]* |
| Typography | Gemma | 0.614 | +0.009 [−0.103, 0.119] | −0.075 [−0.184, 0.048] | 0.613 | +0.121 [0.050, 0.195]* | +0.045 [−0.011, 0.112] |

### Sampling, all pages

Point values only, 100 briefs (temperature decoration 96, typography 97). All-pages sets include the broken pages: 34.2% to 56.8% for Qwen and 13.6% to 19.8% for Gemma.

Vendi:

| Track | Model | none (temp table) | Δ temp 0.7 | Δ temp 1.3 | none (top_p table) | Δ top_p 0.80 | Δ top_p 0.95 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Layout | Qwen | 99.8 | −5.2 | +12.3* | 99.8 | −3.3 | −1.5 |
| Layout | Gemma | 90.5 | +1.0 | +0.5 | 90.5 | +0.4 | +0.5 |
| Color | Qwen | 67.8 | +3.9 | −10.4 | 67.8 | +5.6 | +4.3 |
| Color | Gemma | 58.4 | −1.2 | −2.8 | 58.4 | −1.9 | −2.6 |
| Color roles | Qwen | 44.5 | −3.4 | −0.4 | 44.5 | −4.9 | −2.1 |
| Color roles | Gemma | 43.6 | +0.1 | +1.3 | 43.6 | −1.2 | −1.5 |
| Interaction | Qwen | 63.6 | −8.3 | −7.7 | 63.6 | −9.6 | −4.2 |
| Interaction | Gemma | 55.1 | −0.9 | +0.1 | 55.1 | −0.6 | −0.4 |
| Decoration | Qwen | 100.6 | −2.6 | +2.7 | 100.7 | −2.3 | −1.4 |
| Decoration | Gemma | 102.4 | −0.2 | −0.9 | 102.5 | −1.0 | +0.1 |
| Typography | Qwen | 52.2 | −3.9 | +16.4* | 52.2 | −3.9 | −2.8 |
| Typography | Gemma | 48.1 | −0.4 | +0.9 | 48.3 | −0.0 | +0.1 |

Content sensitivity:

| Track | Model | none (temp table) | Δ temp 0.7 | Δ temp 1.3 | none (top_p table) | Δ top_p 0.80 | Δ top_p 0.95 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Layout | Qwen | 0.219 | +0.083* | −0.165* | 0.219 | +0.140* | +0.058* |
| Layout | Gemma | 0.525 | +0.041* | −0.064* | 0.525 | +0.077* | +0.005 |
| Color | Qwen | 0.077 | +0.042 | −0.059* | 0.077 | +0.085* | +0.010 |
| Color | Gemma | 0.532 | +0.069* | −0.051* | 0.532 | +0.082* | +0.045* |
| Color roles | Qwen | 0.203 | +0.025 | −0.155* | 0.203 | +0.077* | −0.009 |
| Color roles | Gemma | 0.488 | +0.040* | −0.063* | 0.488 | +0.068* | +0.005 |
| Interaction | Qwen | 0.061 | +0.034 | −0.014 | 0.061 | −0.001 | +0.058 |
| Interaction | Gemma | 0.239 | +0.055 | +0.002 | 0.239 | +0.152* | +0.024 |
| Decoration | Qwen | 0.183 | +0.097* | −0.080* | 0.179 | +0.134* | +0.072* |
| Decoration | Gemma | 0.570 | +0.061* | −0.088* | 0.566 | +0.096* | +0.021 |
| Typography | Qwen | 0.142 | +0.110* | −0.104* | 0.149 | +0.091* | +0.082* |
| Typography | Gemma | 0.595 | +0.056* | −0.074* | 0.590 | +0.149* | +0.027 |

With all pages, more content-sensitivity differences exclude 0, because 100 briefs give narrower intervals than 51 or 69. Every difference marked `*` in both blocks has the same sign in both, with one exception: Qwen layout Vendi at temperature 1.3 rises +12.3* with all pages and falls −10.1* broken-free. The gain comes from broken pages. Qwen typography Vendi at temperature 1.3 rises in both blocks (+16.4* all pages, +11.0* broken-free).

### Broken rates behind the sets

Counts come from the header lines of `design_embeddings.txt`, `sampling_temp_embeddings.txt` and `sampling_topp_embeddings.txt` (rated broken out of 500).

| Model | none | nudge | brainstorm | temp 0.7 | temp 1.3 | top_p 0.80 | top_p 0.95 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Sonnet | 11 (2.2%) | 23 (4.6%) | 41 (8.2%) | – | – | – | – |
| Qwen | 189 (37.8%) | 230 (46.0%) | 210 (42.0%) | 173 (34.6%) | 284 (56.8%) | 171 (34.2%) | 180 (36.0%) |
| Gemma | 76 (15.2%) | 90 (18.0%) | 76 (15.2%) | 74 (14.8%) | 99 (19.8%) | 68 (13.6%) | 80 (16.0%) |

Qwen temperature 1.3's 284 include the 49 blank renders, which `src/score23.py` now drops as "render failed" before the rating check, so the header reads "rated broken 235, render failed 49" and the set has 451 pages. Qwen nudge, brainstorm, temp 0.7 and top_p 0.80 each lose 1 more rules-broken page. On the typography track a few pages more have no vectors (pages with no text): Qwen brainstorm 2, temp 0.7 2, top_p 0.80 1 and temperature 1.3 71.

### What the numbers say

#### Claude Sonnet 5.5

**Design instruction.** Both levels raise variety on layout, color and color roles, with every interval excluding 0. Broken-free, Sonnet moves from below human (87 to 92%) to above it (105 to 140%). Typography moves both ways: nudge lowers it 5.8 points [−10.7, −1.1] to 75.8% and brainstorm raises it 7.9 points [0.9, 14.6] to 89.6%, still below human. Interaction falls under brainstorm by 18.8 points to 46.8%, and A rises from 0.802 to 0.929, so brainstorm pages share more interaction features across briefs. Decoration does not move. The cost is content sensitivity. It falls on every track where it changes, and brainstorm removes about half of it or more (layout 0.766 to 0.420, color 0.781 to 0.125, typography 0.708 to 0.302). The broken rate rises from 2.2% to 8.2%. The color intervals are wide (brainstorm +46.1 [7.0, 78.4]), so the size of the color gain is uncertain even though its sign is not.

**Sampling.** Not measured. Sonnet rejects non-default sampling.

#### Qwen2.5-Coder-3B

**Design instruction.** Broken-free, Qwen gains variety on two tracks. Color rises under brainstorm, +43.7 [5.4, 73.2], from 53.8% to 97.4% of human, with a wide interval. Typography rises at both levels, +7.5 [0.5, 14.4] and +8.7 [0.6, 16.5], from 52.6% to about 61%, with lower ends just above 0. Layout and decoration already sit near human (95 to 106%). Color roles (47 to 55%) and interaction (60 to 70%) stay well below human, and their gains have intervals spanning 0. Brainstorm lowers content sensitivity on layout, color roles and decoration, but the upper ends (−0.006, −0.011, −0.018) barely clear 0. Qwen's baseline CS is already low (0.055 to 0.307), so there is little left to lose. Broken rates are 37.8% to 46.0%.

**Sampling.** No setting raises broken-free variety on layout, color, color roles, interaction or decoration. Temperature 1.3 lowers layout Vendi by 10.1 points [−18.2, −2.0], from 94.3% to 84.2% of human, and breaks 56.8% of pages. It raises typography Vendi by 11.0 points [2.6, 19.6], from 52.7% to 63.7%. The temperature 1.3 pages name many invented or garbled fonts (the second font round marked such names unknown), which may explain the typography gain. Temperature 1.3 also lowers content sensitivity on layout (−0.196) and color roles (−0.161): the brief decides less of the page. top_p 0.80 does the opposite. It raises content sensitivity on color (+0.117), color roles (+0.101) and typography (+0.171) without changing variety. top_p 0.95 raises typography content sensitivity (+0.104 [0.003, 0.198]). Temperature 0.7 changes nothing broken-free.

#### Gemma 3 4B

**Design instruction.** Both levels raise variety on color (+23.5 and +30.1), color roles (+15.4 and +20.7) and typography (+16.8 and +13.5), with intervals excluding 0. Typography has the narrowest intervals ([11.2, 22.3] and [7.2, 19.7]), from 47.9% to 64.8% and 61.5% of human. Gemma still ends below human on all three tracks. Layout and decoration do not change. Interaction rises about 10 points at both levels. The interval excludes 0 with all pages but not broken-free (lower ends −1.4 and −1.0), so that gain is not established. Content sensitivity falls on layout, color roles, decoration and typography at both levels and on color under brainstorm (−0.350). The trade-off is milder than Sonnet's on layout (−0.07 to −0.11). The broken rate barely moves (15.2% to 18.0% and 15.2%).

**Sampling.** No sampling level changes variety. Broken-free Vendi differences are within 3.4 points, and every interval spans 0. Content sensitivity moves. top_p 0.80 raises it on layout (+0.082), color (+0.127), color roles (+0.065), decoration (+0.089) and typography (+0.121), and on interaction by +0.139 with an interval just reaching below 0. Same-brief pages agree more while different-brief pages do not: color W rises from 0.872 to 0.904 and A stays at 0.74. Temperature 1.3 lowers it on color roles (−0.085) and decoration (−0.196), and on color by −0.086 with an upper end of 0.000. Temperature 0.7 and top_p 0.95 change nothing broken-free. Gemma's broken rates stay between 13.6% and 19.8%, so broken pages matter less here than for Qwen.

#### Human baseline

**Design instruction.** The reference is one human page per brief, with 86 of 100 pages ok. Broken-free Vendi uses 76 briefs: layout 1.835, color 5.771, color roles 11.331, interaction 2.791, decoration 1.297, typography 2.920. Only Sonnet passes human on layout, color and color roles, and only after a design instruction. No model reaches human on typography: the highest is Sonnet brainstorm at 89.6%, and Qwen and Gemma stay at 65% or below. Gemma and Qwen stay below human on color roles and interaction at every level. Qwen brainstorm reaches human on color (97.4%), but with a wide interval. No model reaches human on interaction (highest: Qwen brainstorm, 70.1%). Decoration is near 100% for every model and level. Human decoration Vendi is low (about 1.3), so this track separates little. The human set has one page per brief, so it has no W and no content sensitivity to compare.

**Sampling.** Broken-free sampling Vendi uses 69 briefs (temperature) and 78 (top_p). No sampling level moves Qwen or Gemma closer to human on layout, color, color roles, interaction or decoration. Qwen at temperature 1.3 moves away from human on layout (94.3% to 84.2%) and toward it on typography (52.7% to 63.7%).

[Back to contents](#contents)

## Submission requirements

This section lists what the course, the team's own documents, and the ACL sources require for the final submission. Today is 2026-12-18. Sources are the three PDFs in `/Users/Parkj/4901b/final-project/`, the repo at `/Users/Parkj/4901b/final-project/project-repo`, and the ACL pages listed at the end. Items marked "inferred" are not stated in any source.

### Deadline status

- The course overview sets the final submission for Dec 4 and the live demo for Nov 24 to 26. Both dates have passed.
- The new 6-page paper requirement has no due date in the brief, and no source states one.
- The team needs the instructor to confirm the due date for the paper before it plans the remaining work.

### Course requirements

Source: `COMP4901B_Course_Project_Overview.pdf`, pages 1 to 3. The header reads "25% of the final course grade." The milestone table totals "Assignment 3 total 20%." The two figures conflict, and the instructor should confirm which applies.

| Date | Deliverable | What to submit (quoted) | Course grade |
| --- | --- | --- | --- |
| Sep 24 | Team registration | "Team members" | none listed |
| Oct 9 | Project proposal | "1–2 pages; question, related work, baseline, resources, and evaluation plan" | 2% |
| Nov 24–26 | Live presentation / demo | "Problem, system or method, controlled evidence, failure case, and takeaway" | 4% |
| Dec 4 | Final submission | "6–8 page report, code and reproducibility package, contribution statement" | 14% |

- **Proposal headings.** The proposal uses these headings: Problem and motivation; Related work; Data or tasks; Method and baseline; Evaluation; Resources and risks; Work plan.
- **Milestone report.** The overview asks for a report that covers "what has been implemented, what remains uncertain, actual API or compute use, preliminary results, one informative failure case, and a revised plan." The milestone table gives no date for it. The overview also says: "If the original idea is infeasible, narrow the claim and document why."
- **Final report content.** The overview lists six parts: abstract and introduction; background and related work; task, data, models, and resource assumptions; method or system design; evaluation setup, results, and controlled comparisons; failure analysis, limitations, responsible use, and conclusion.
- **Final report form.** The overview says the report "should read like a short ML/NLP conference paper and use the included report template." It says "The 6–8 page limit excludes references and appendices." The included template is not in the course folder or the repo.
- **Submission package.** The overview says: "Submit one PDF and one clean code archive per team." The archive should include "a README, dependency lock or requirements file, prompts and configurations, evaluation code, and commands to reproduce the principal results."
- **Archive exclusions.** The archive must not include "API keys, private data, model checkpoints, caches, or unrelated dependency source code."
- **API records.** For API models, record "provider, model name, access date, decoding parameters, and estimated cost."
- **Local model records.** For local models, record "the exact model revision, quantization or adaptation settings, hardware, and runtime." The overview adds: "A reviewer should be able to understand what was run even if an external model later changes."
- **Submission method.** No source names an upload site, email address, or course platform. The method is not stated.
- **Minimum technical expectations.** Every project must include:
  - a precise research question or success criterion;
  - at least one non-trivial baseline and one controlled comparison, ablation, or counterfactual;
  - a documented dataset or task suite with train, development, and test separation when applicable;
  - justified automatic metrics plus qualitative inspection, with human evaluation when the claim requires it;
  - saved prompts, configurations, model or API versions, seeds, and evaluation code;
  - a cost and compute statement, failure analysis, limitations, and a responsible-use discussion.
- **Collaboration rules.** Each report must state every member's contribution. "Normally, team members receive the same mark." Reuse of work from another course must be disclosed in advance. AI tools may be used when licenses permit, and the team must cite them. The team remains responsible for generated code, claims, and references. Projects that interact with real users, personal data, external accounts, or consequential tools must be discussed with the instructor before data collection or deployment.
- **Grading rubric.** The final report and reproducibility package are graded on this rubric. The live demo is graded separately.

| Criterion | Share | What strong work demonstrates (quoted in part) |
| --- | --- | --- |
| Problem and positioning | 15% | "A focused, worthwhile question and accurate relationship to relevant work." |
| Technical depth | 25% | "Correct implementation, justified design choices, and substantial work beyond connecting an API." |
| Experimental design | 25% | "Fair baselines, controlled comparisons, suitable metrics, and credible task construction." |
| Analysis and reliability | 20% | "Failure cases, uncertainty, limitations, and conclusions calibrated to the evidence." |
| Reproducibility and communication | 15% | "Clear writing and figures, complete citations, documented model versions, and runnable code." |

### The other two PDFs

- **`LLM Project Proposal.pdf`** (2 pages, dated Oct 9, 2026). This is the team's own document. It restates the proposal headings and the Dec 4 final date. Its $100 API budget and its "Study B" and "Study C" names are the team's choices, not course rules. Its study names differ from the Studies 1 to 3 used in the repo.
- **`Revised Project Plan Design Homogenization in LLM Web Generation.pdf`** (32 pages, dated Nov 16, 2026). This is the team's internal plan. It restates the demo window (Nov 24 to 26) and the Dec 4 deadline. It names the overview as the source for "requirements, deadlines, and grading rubric" (page 32). It also adds a "demo slides" task on Nov 23. That task is a team plan, not a course rule. Its names ("Part 0" and "Path 1" to "Path 3") differ from the repo names.
- Neither document adds a course deliverable beyond the overview.

### New requirement: ACL-style research paper

The brief gives this requirement as added by the student on 2026-12-18. It asks for a 6-page paper in ACL style, with acknowledgements, citations, and one or two figures.

**Open questions for the instructor:**

1. **Length.** The overview allows 6 to 8 pages, excluding references and appendices. Six pages fits that range. The ACL long-paper limit is 8 content pages for the review version and 9 for the final version. Confirm whether the 6 pages include figures (ACL counts them), and whether they include the Limitations section (ACL excludes it).
2. **Figure count.** "One or two figures" is ambiguous. Confirm whether one is enough or two are required.
3. **Template.** The overview says to use "the included report template." Confirm that this template is the ACL template.
4. **Anonymity.** The overview does not say whether grading is blind. If it is not, use the non-anonymous version of the template. This is inferred.
5. **Contribution statement.** The overview requires one. The ACL page does not mention it. Confirm where it goes, such as a labeled section or the acknowledgements. This is inferred.

**ACL rules.** Sources are listed at the end. The formatting page is a summary returned by WebFetch, so check exact wording on the live page before quoting it in the paper.

- **Page limits.** Long paper, review version: "up to eight (8) pages of content plus unlimited pages for references." Long paper, final version: "up to nine (9) pages of content plus unlimited pages for acknowledgments and references."
- **Excluded from the limit.** References, acknowledgments (final version only), appendices, the Limitations section, and the Ethical Considerations section. Figures and tables in the main text count toward the limit.
- **Limitations section.** Required for all submissions. It goes after the conclusion and before the references, with no page break. It may not contain new experiments, figures, or analysis.
- **Ethical Considerations.** Optional. Same placement and same restriction as Limitations.
- **Acknowledgments.** Unnumbered. Placed immediately before the references. The page says: "Do not include this section in the review version." The template's `acl_latex.tex` has no review-mode rule for this section, so the team must remove it by hand for the review version.
- **Line numbers and page numbers.** The review version keeps a ruler and page numbers. The final version has neither.
- **Template options.** The template text says to change "review" to "final" for the camera-ready version. It says "preprint" gives "a non-anonymous version with page numbers." For the final version, omit the `review` option.
- **Template files.** The template comes from the `acl-org/acl-style-files` repo, with Overleaf and zip options. The main file is `acl_latex.tex` for LaTeX and pdfLaTeX. `acl_lualatex.tex` is for XeLaTeX and LuaLaTeX. The README says: "must use the official ACL style templates," and "may not modify these style files." The README gives no template year. The style files `acl.sty` and `acl_natbib.bst` are named in the repo listing. The template text names `acl_natbib.bst`. I did not open `acl.sty` directly.
- **Font.** Times Roman. Times New Roman or Computer Modern Roman is acceptable if Times Roman is not available.
- **Font sizes.** Title 15 pt bold. Author names and affiliations 12 pt. Section headings 12 pt bold. Subsection headings 11 pt bold. Body 11 pt, single-spaced. Captions, abstract, and bibliography 10 pt. Footnotes 9 pt.
- **Page and columns.** A4 paper with 2.5 cm margins. Two columns, each 7.7 cm wide, with a 0.6 cm gap. The course PDFs use US Letter, but the course states no paper size.
- **Abstract.** Maximum 200 words. Indented 0.6 cm on each side.
- **PDF fonts.** All fonts must be embedded. The page suggests `pdffonts` to check.
- **Figures.** Each figure is at least one column wide. Text may not wrap beside a figure. A wide figure may span both columns. Use vector formats (PDF or EPS) where possible. Text in figures should match the body text size where possible. Figures must read in grayscale, and must not rely on color alone. Captions go below the figure, in 10 pt, numbered, for example "Figure 1: Caption of the Figure." One-line captions are centered. Longer captions are left-aligned.
- **Citations.** The template uses natbib. Its text says: "The style is based on the natbib package and supports all natbib citation commands." The bibliography style is `acl_natbib.bst`. The formatting page gives "(Gusfield, 1997)" for parenthetical citations and "Gusfield (1997)" for narrative citations. Two authors are both named. Three or more authors use "et al." Several citations share one pair of parentheses, separated by semicolons.
- **Commands.** The formatting page does not mention `\citet` or `\citep`. The team should check the commands against the natbib documentation and the template.
- **References.** Alphabetical by first author, with full author names. DOIs are preferred. ACL Anthology links are the second choice. The page says to keep one style guide throughout.
- **BibTeX from the ACL Anthology.** Each paper page has a button that copies the bibkey, and a button that downloads citation data, including BibTeX. Bulk files are also offered, including `anthology.bib.gz` and sharded files for Overleaf. Keys follow `{authors}-{year}-{title-word}`, for example `galley-etal-2004-whats`. The FAQ does not describe entry types.

### Checklist for the final submission

Status key: **Present** means the file or item exists now. **Partial** means some material exists. **Missing** means nothing exists in the repo or course folder. **Unknown** means the sources do not say.

| # | Item | Requirement source | Status | Evidence |
| --- | --- | --- | --- | --- |
| 1 | Final paper PDF, ACL style, 6 pages | New student requirement; overview "Final submission" Dec 4 | Missing | No `.tex`, `.bib`, or paper PDF in the repo or the course folder. |
| 2 | ACL template files | New requirement; overview "included report template" | Missing | Not in the repo or the course folder. Download from `acl-org/acl-style-files`. |
| 3 | Abstract (max 200 words) and introduction | Overview item 1; ACL rules | Missing | None. |
| 4 | Background and related work | Overview item 2 | Partial | Related work and 7 references in `LLM Project Proposal.pdf`. None in the repo. |
| 5 | Task, data, models, resource assumptions | Overview item 3 | Partial | `README.md` lines 13 to 21 (setup). Model names in `configs/*.yaml`. |
| 6 | Method or system design | Overview item 4 | Partial | `figures/architecture/` holds 8 PNG diagrams. The folder is untracked, and `.gitignore:14` ignores `*.png`. |
| 7 | Evaluation, results, controlled comparisons | Overview item 5; rubric "Experimental design" | Partial | Scoring code exists: `src/score.py`, `src/score23.py`. No results write-up. `TODO.md:106` section 7 has "Results table and plot per study," unchecked. |
| 8 | Failure analysis | Overview item 6; minimum expectations | Missing | None in the write-up. |
| 9 | Limitations section | ACL rules (required); overview item 6 | Partial | `TODO.md:109` has one open item. `quality/style_track.md:122` lists "Limitations to state." The Nov 16 plan (page 32) lists five limitations. |
| 10 | Responsible use | Overview item 6; minimum expectations | Missing | None in the repo. The Nov 16 plan's source list gives Design2Code under ODC-By and WebSight under CC-BY-4.0. These were not checked in this review. |
| 11 | Conclusion | Overview item 6 | Missing | None. |
| 12 | Acknowledgements (final version only) | New requirement; ACL rules | Missing | None. |
| 13 | Contribution statement for every member | Overview "Collaboration" and Dec 4 row | Missing | The proposal says the team will "document our individual contributions." No statement exists in the repo. |
| 14 | BibTeX file and reference list | New requirement; overview rubric "complete citations" | Missing | The proposal's 7 references are the starting point. `quality/study3_design_instruction.md:21` asks for a citation check before the write-up. |
| 15 | Figures, at least one (or two), vector, ACL rules | New requirement; ACL rules | Missing | No result figures. The 8 architecture PNGs are raster and ignored by git. |
| 16 | Code archive README | Overview archive list | Partial | `README.md` exists and is modified and uncommitted. It has no "commands to reproduce the principal results" section. Commands are in `REPO_MAP.md`. |
| 17 | Dependency file | Overview archive list | Present | `requirements.txt` has 30 pinned lines (`==`). It is modified and uncommitted. `requirements-colab.txt` has 3 lines. |
| 18 | Prompts and configurations | Overview archive list | Present | `prompts/` and `configs/` (32 entries). |
| 19 | Evaluation code | Overview archive list | Present | `src/score.py`, `src/score23.py`, `src/validity.py`, `src/blind_rating.py`. `tests/` has 18 entries. |
| 20 | Seeds | Minimum expectations | Partial | Configs set an engine seed of `0` and per-request seeds (`configs/gemma_it_v5.yaml:15`). No seed record for API runs was found. |
| 21 | Model versions and revisions | Overview archive and local-model rules | Present | `COST_AND_COMPUTE.md`: Hugging Face revisions for Qwen (`488639f1`), Gemma (`093f9f38`) and DINOv2 (`ed25f3a3`), found by checking that each repo's `main` predates every run. Precision float16 (Qwen) and bfloat16 (Gemma), no quantization. |
| 22 | API records: access date, estimated cost, decoding settings | Overview API rules | Present | `COST_AND_COMPUTE.md`: dates, decoding settings and token counts per Sonnet folder; about $97 in all, the Opus brief run estimated. |
| 23 | Cost and compute statement | Minimum expectations | Partial | `COST_AND_COMPUTE.md`. GPU hours were not logged: Qwen is estimated at 10 to 19 T4 hours from the notebook's planning figure, and Gemma's L4 time is unknown. The Colab account's usage history has the real numbers. |
| 24 | Live demo or slides | Overview Nov 24 to 26 row | Unknown | No slides or demo file in the repo or the course folder. Whether the demo happened is not stated. |
| 25 | Team registration | Overview Sep 24 row | Unknown | Not in the repo. The proposal names two team members. |
| 26 | Committed code | Inferred | Missing | `git status` shows many modified and untracked files. Nothing from the current session is committed. The archive must come from a commit or from a clean export. |
| 27 | Data access for reproduction | Overview "commands to reproduce" (inferred) | Present | `scripts/pack_data.py` builds a 125 MB archive of `data/` without PNGs, and `DATA.md` documents it. Unpacked alone, it reproduces the scores byte for byte. Uploaded 2026-12-19 to Zenodo, https://doi.org/10.5281/zenodo.25366397, linked in `DATA.md`; the record's file matches the local archive (size and MD5). |
| 28 | Secrets kept out of the archive | Overview exclusions | Present, check needed | `.env` is gitignored (`.gitignore:8`) and not tracked (`git ls-files .env` returns nothing). It must stay out of the archive. Not read in this review. |
| 29 | Rater files in `quality/` | Overview exclusion "private data" (inferred) | Unknown | `quality/rater_A.csv` and `quality/rater_B.csv` exist. Their contents were not checked. |

### Sources and fetch notes

- ACL formatting rules: https://acl-org.github.io/ACLPUB/formatting.html (fetched 2026-12-18)
- ACL style repo README: https://github.com/acl-org/acl-style-files (fetched 2026-12-18)
- ACL template text: https://raw.githubusercontent.com/acl-org/acl-style-files/master/acl_latex.tex (fetched 2026-12-18)
- ACL Anthology BibTeX FAQ: https://aclanthology.org/faq/bib/ (fetched 2026-12-18)
- ACL Anthology home page: https://aclanthology.org/ (fetched 2026-12-18; no BibTeX instructions on that page)
- Failed fetches, both HTTP 404: `https://raw.githubusercontent.com/acl-org/acl-style-files/master/latex/acl_latex.tex` and `https://github.com/acl-org/acl-style-files/tree/master/latex`. The `latex/` folder path did not resolve, so the template was read from the repo root.
- Not verified: `\citet` and `\citep` usage, and whether `acl.sty` sits at the repo root.

[Back to contents](#contents)

## Open issues found while writing this document

The section agents checked the docs against the code and data. These items need a decision or a fix.

### Results and data

Items 1 to 7 were fixed or resolved on 2026-12-18.

1. **Typography was incomplete. Fixed.** 164 unscored font families were sorted with the Study 1 rules: 60 unknown names, 30 twins or judgment rows, and 104 families scored by two new blind raters (Opus 5.5, Sonnet 5.5) with the Study 1 prompt and calibration set. All 20 moods were kept (rater agreement median 0.90). Every Study 3 and default-level folder now has `typography.npz`, and typography is in every Study 3 table. See [Typography](#typography).
2. **The sampling ratings file missed the check stage. Fixed.** The check stage rated the first 20 briefs of batch 1 under set names like `qwen_temp07`, which `src.score23 --broken` cannot match. `scripts/combine_sampling_ratings.py` now rebuilds `data/renders/study3_sampling_final_broken.json` with those 43 broken pages renamed, and its output matches the file the tables use byte for byte.
3. **Sampling content sensitivity, broken-free, was under the minimum. Fixed.** The sampling sets ran as one 10-set table, which is stricter than the rule: rule 7 of `quality/study23_broken_rule.md` (2026-12-14, before any sampling page existed) and `quality/study3_sampling.md` set one brief set per lever table. Scored per lever, broken-free W and A use 51 briefs (temperature) and 69 (top_p), both at or above 50. Per-model brief sets stay rejected by the rule.
4. **18 default-level retry pages were never rendered. Fixed.** They are rendered, embedded and style-extracted in `data/renders/{qwen_inst_v5,gemma_it_v5}_retry_batch{11-15}`. The 10 in the 100 briefs were re-rated blind (4 broken), and `data/renders/study2_default_broken.json` replaces the two older rating files in every Study 3 run. Qwen `none` gains 5 ok pages (306 to 311).
5. **49 Qwen temperature 1.3 pages render blank. Fixed in scoring.** `src/score23.py` now drops a page whose `render.jsonl` row is not ok or blank ("render failed") in both modes, so every track scores the same 451 pages. Broken-free numbers do not change. All pages, Qwen temperature 1.3 layout Vendi moves from 114.7% to 112.1% of human.
6. **The design-instruction gate results were never recorded. Fixed.** `quality/study3_design_instruction.md` now has a "Check-stage results (2026-12-18)" section, recomputed with `src.design_gates` because the Colab cell outputs were empty. Every gate passes on the first 20 briefs and on all of batch 1.
7. **The human pages were rated in the v4 round only. Resolved, no change needed.** All 449 human screenshots are pixel-identical to the v4 blind pages after the shared resize, and the rubric file is identical across the v4, v5 and Study 3 rating sets. The v4 ratings stand.
8. **The professional-pages check cannot run.** `quality/rater_B.csv` has 0 of 257 labels, so the planned style check against professional human pages only is blocked.

### Code and method

9. **sigma comes from different pages in the two scorers.** `src.score` uses the reference set on the scored ids after `--exclude` (`src/score.py:132-133`). `src.score23` uses all human pages on `--ids`, broken pages included (`src/score23.py:127-132`), and prints no 0.5 sigma or 2 sigma rows.
10. **No Study 1 scoring command was recorded. Fixed 2026-12-18.** `scripts/score_study1.sh` with `briefs/study1_ids.txt` and `scripts/study1_exclude.py` reproduces the Study 1 results in this document, which use half-sample intervals. The older 2026-12-13 summary (`data/renders/v5_scores/SUMMARY.md`) predates the half-sample switch and is superseded.
11. **Two planned measures do not exist in code.** The UIClip layout cross-check and the structure score in `STYLE_METHODS.md` have no implementation. The section-shuffle and font-swap validity checks in `README.md` have no test.
12. **The 4096 px canvas question is open.** `src/render.py` clips at 2048 px. `HANDOFF.md` lists the larger canvas as an open question with no recorded decision.

### Docs out of date

13. `README.md:18` says the briefs were written at temperature 0. `src/api_briefs.py` (v4) uses API defaults. Only the v1 and v2 Llama writers used temperature 0.
14. `README.md:39` says Study 1 uses 484 prompts and 3-4 models. Study 1 uses 449 briefs and 3 models. `TODO.md` still lists "484 or 449" as an open decision.
15. `README.md`'s "Measuring design" table lists Aesthetic and Components. The code has six tracks: layout, color, color roles, typography, interaction, decoration.
16. `handcheck/README.md` stops at brief version v3. REPO_MAP statuses are stale, for example "full runs not done" for the sampling configs.

### Submission

17. The course deadlines in `COMP4901B_Course_Project_Overview.pdf` (demo Nov 24-26, final Dec 4) have passed. The new 6-page ACL paper has no due date in any source, and the overview's grading weights disagree (25% vs a 20% milestone total). Confirm both with the instructor.
18. `data/` (6 GB) lives in Google Drive and is gitignored. `scripts/pack_data.py` builds a 125 MB package without screenshots, documented in `DATA.md`. Uploaded 2026-12-19: https://doi.org/10.5281/zenodo.25366397, linked in `DATA.md`.

[Back to contents](#contents)
