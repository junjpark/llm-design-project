# Path 2 criteria, fixed before any base page exists

Written 2026-11-18, before the first base or format-control page was generated. Nothing here changes after results come in. If something must change, add a dated note below and say why; never edit the rules above it.

## Question

Does post-training narrow the layouts a model writes? We compare checkpoints of the same model before and after post-training, on the same briefs, with the same sampling. We do not favour any answer: "post-training narrows", "no effect" and "post-training adds variety" are all results.

## Arms

Three arms per model, Qwen2.5-Coder-3B and Gemma 3 4B. Every arm runs on all 449 Part 0 briefs, batches 1 and 2, with the Part 0 seeds, temperature 1.0, min-p 0, 6,000-token cap and precision.

| Arm | Checkpoint | Prompt | Config |
| --- | --- | --- | --- |
| Instruct | instruct | chat request (`prompts/instruct.txt`) | `qwen_inst`, `gemma_it` (the Part 0 pages) |
| Format control | instruct | start of an HTML file (`prompts/base.txt`), no chat template | `qwen_inst_baseprompt`, `gemma_it_baseprompt` |
| Base | base | start of an HTML file (`prompts/base.txt`) | `qwen_base`, `gemma_pt` |

| Comparison | Holds equal | Measures |
| --- | --- | --- |
| Base vs format control | prompt | **post-training (the main comparison)** |
| Format control vs instruct | checkpoint | the prompt format |
| Base vs instruct | nothing but the briefs | both together (the plan's original comparison) |
| Each arm vs human | | where each arm sits; secondary |

Both base-prompt arms stop at the first `</html>`. The chat arm ends on its own and `extract_html` keeps the page; both give one HTML document per brief.

## Trial gates (Colab stages 5, 20, 50)

During the trials we never compute Vendi, pair distance or any diversity number on base or format-control pages. The gates only ask whether the pages are real, comparable web pages. Each arm is checked on its own.

| Stage | Gate | Passes if | If it fails |
| --- | --- | --- | --- |
| 5 | Mechanics | Every saved page starts with the prompt; every page that stopped normally ends at one `</html>` with no second document; all 5 render. | A bug. Fix the code, delete the folder, rerun the stage. |
| 20 | Format | At least 80% of pages render non-blank, and at most 10% are cut off at the 6,000-token cap. | One prompt revision is allowed, aimed only at format (for example the model writes prose instead of HTML). It applies to both base-prompt arms. Every wording tried is reported. |
| 20 and 50 | On topic | Mean link coverage (`src.validity.link_coverage`: share of the brief's link labels in the page's visible text, comments excluded) is at least half of the same model's instruct arm on the same briefs. | Reported, not fixed. A model ignoring its brief is a result about that model. |
| 50 | Freeze | Prompt, configs and code are frozen for both base-prompt arms. | |

Link coverage on the existing pages, all 449 briefs (442 have links), for reference:

| Set | Mean | Pages at 0 |
| --- | ---: | ---: |
| Human | 0.96 | 1% |
| Sonnet b1 | 0.98 | 0% |
| Qwen instruct b1 / b2 | 0.73 / 0.73 | 6% / 4% |
| Gemma instruct b1 / b2 | 0.93 / 0.92 | 0% / 1% |

Never done for any arm: change temperature, token cap, seeds or brief text; retry or replace a page because it came out badly. Bad pages are data and are counted.

## Broken rating

All pages of every Path 2 arm on all 449 briefs, both batches, rated by the Part 0 pair (rater 1 Opus 5.5, rater 2 Sonnet 5.5), blind, with the rubric in `src/blind_rating.py`. Pages both raters flag are broken; one-rater flags go to the user, judged from the screenshot alone. Refused pages count as broken.

| Pages to rate | Count |
| --- | ---: |
| Base and format control, 2 models, 2 batches, 449 briefs | 3,592 |
| Gemma instruct, the 299 briefs Part 0 did not rate, 2 batches | 598 |
| Qwen instruct and human | already rated on all 449 |
| Total | 4,190 |

The cost estimate and a yes from the user come before any rater agent starts.

## Decision rules

- Main measure: paired Vendi difference between two arms on the same briefs. Check measure: mean pair distance. A finding needs both, in the same direction, with permutation p < 0.05.
- It must hold in batch 1 and batch 2 separately. Batches are never pooled.
- Repeat check: each new arm's batch 1 vs batch 2. If they differ (p < 0.05), that arm is too noisy to read, and we say so.
- Matched validity: every comparison is reported twice, with all pages and broken-free (a brief drops when broken in either arm). The broken-free result is the one we interpret.
- Too little data: if fewer than 100 briefs remain in a broken-free comparison, the result is "inconclusive", not "no effect". (Part 0's strict Qwen check with 155 briefs was already borderline, p 0.03 to 0.09.)

## What each outcome means

Read on base vs format control, broken-free, both measures, both batches.

| Outcome | Meaning |
| --- | --- |
| Format control less varied than base, both models | Post-training narrows layouts. |
| No difference, with at least 100 briefs | Post-training does not explain the narrowing; it is already in the pretrained model or comes from how pages are requested. |
| Format control more varied than base | Post-training adds variety; the base model falls back on a few templates. |
| The two models disagree | The effect depends on the model or its training recipe. Report both and do not generalize. |
| A difference with all pages that vanishes broken-free | The variety came from broken pages, not design. |

Format control vs instruct is read the same way and answers a separate question: does asking in a chat change layouts? If it does, the base vs instruct comparison mixes two causes, and only base vs format control speaks to post-training.

Secondary: each arm against human, on the briefs both have valid. If base is level with human and instruct is below, post-training accounts for the whole human-to-instruct gap; if base is already below human, pretraining accounts for part of it. The share is reported as a number with its interval.

## Known limits

- One base-prompt wording. A different wording could change the base arms; the format control means it affects both of them alike.
- Post-training is one step here. Path 2 cannot say whether supervised fine-tuning or preference tuning is responsible.
- Two small models (3B and 4B). Larger models may behave differently.

## Changes after this was written

- **2026-11-18, gate 1 wording clarified (no rule changed).** Gate 1 checks the code: the prompt is glued on, generation stops at one `</html>`, and the renderer handles every page without crashing. "All 5 render" means the renderer ran without error, not that every page shows content. A page the model wrote empty or blank is a model result: it counts toward gate 2's non-blank rate and the broken rating, not as a gate 1 failure. Clarified after stage 5, when Qwen base page 4260 came out as a full stylesheet with an empty `<body>` and rendered blank; the renderer reported it correctly. Decided by the user before any later stage ran.

## Gate log

| Date | Arm | Stage | Gate | Result |
| --- | --- | --- | --- | --- |
| 2026-11-18 | `qwen_base` | 5 | 1, mechanics | Pass. 5 / 5 start with the prompt and stop at one `</html>`; 0 cut off; 4 / 5 show content (4260 empty body, a model result). |
| 2026-11-18 | `gemma_pt` | 5 | 1, mechanics | Pass. 5 / 5 start with the prompt and stop at one `</html>`; 0 cut off; 5 / 5 show content. |
| 2026-11-18 | `qwen_inst_baseprompt` | 5 | 1, mechanics | Pass. 5 / 5 start with the prompt; 4 stopped at one `</html>`; page 1895 cut off at 6,000 tokens in a loop repeating the same CSS rules (a model result for gate 2 and the broken rating); 0 render errors. |
| 2026-11-18 | `gemma_it_baseprompt` | 5 | 1, mechanics | Pass. 5 / 5 start with the prompt and stop at one `</html>`; 0 cut off; 5 / 5 show content. |

From here on, gates are checked with `python -m src.path2_gates --stage N`.
