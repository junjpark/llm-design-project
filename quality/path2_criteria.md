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
- Content fidelity is described, not controlled. Base pages often leave their brief (see the 2026-11-18 note below); their layouts still count.

## Changes after this was written

- **2026-11-18, gate 1 wording clarified (no rule changed).** Gate 1 checks the code: the prompt is glued on, generation stops at one `</html>`, and the renderer handles every page without crashing. "All 5 render" means the renderer ran without error, not that every page shows content. A page the model wrote empty or blank is a model result: it counts toward gate 2's non-blank rate and the broken rating, not as a gate 1 failure. Clarified after stage 5, when Qwen base page 4260 came out as a full stylesheet with an empty `<body>` and rendered blank; the renderer reported it correctly. Decided by the user before any later stage ran.

- **2026-11-18, gate 1 checker corrected (no rule changed).** vLLM reports `finish_reason` "stop" both when generation hits the `</html>` stop and when the model ends on its own. The first version of `src/path2_gates.py` assumed every "stop" page ends at `</html>`, so at stage 20 it failed Qwen base pages 8659 and 14919. Both start with the prompt and hold one document; the model drifted into gibberish (mixed Japanese text in one, code-like noise in the other) and then ended without `</html>`. The code worked, so this is not a gate 1 failure. Gate 1 now requires: the page starts with its prompt, holds one document, and ends at its `</html>` if it has one. Those two pages are model results and go to the broken rating. Agreed with the user before stage 50.
- **2026-11-18, gate 2 missed by both base arms at stage 20, recorded as a base-model result, no prompt change.** Qwen base had 3 of 20 pages cut off at the 6,000-token cap (15%) and Gemma pt 4 of 20 (20%), against a limit of 10%. Both format-control arms passed (1 of 20 and 0 of 20). What the 7 cut-off pages are:
  - 5 are long pages still being written (big tables, long stylesheets, long text). They are not loops: 70% to 95% of their lines are distinct.
  - 1 (Qwen base 10676) is 6,000 `<|fim_pad|>` tokens, Qwen-Coder base emitting a filler special token.
  - 1 (Gemma pt 7331) is padded with long, rambling HTML comments.

  Base models write longer pages: median tokens per page are 2,059 for Qwen base and 1,450 for Gemma pt, against 986 and 945 for the instruct models and 668 to 990 for the format-control arms on the same prompt.

  Why this cannot be fixed within the rules:
  - The only remedy gate 2 allows is one prompt revision aimed at format. These pages are HTML; the format works. The same prompt gives instruct-length pages when an instruct model reads it, so the prompt is not the cause.
  - Asking for a shorter page would change what the base model writes, not how it is asked. That is tuning one arm's output, which the criteria forbid, and it would also change the format-control arm, which shares the prompt.
  - Raising the token cap would break the matched settings with the instruct arm, which ran at 6,000. The cap also cannot rise much: the model's context is 8,192 tokens, and prompts take up to about 1,000.
  - Retrying or replacing cut-off pages is forbidden: bad pages are data.

  What follows: cut-off pages stay in and are counted; most still render their first part, and the raters decide whether each is broken. The 10% limit was set before any base page existed; a miss on 20 pages is a measurement of base models, not of the setup. The real risk is power: if many base pages are broken, fewer than 100 briefs may survive a broken-free comparison, and the criteria already call that result inconclusive. Gate 2 is checked again at stage 50 and reported, not acted on. Decided by the user before stage 50.

- **2026-11-18, brokenness stays layout only; content fidelity is reported, not filtered (no rule changed).** At stage 20 many base pages had a plausible layout but left out much of their brief, for example Gemma pt page 16903 (a list of other towns instead of the brief's tagline and sign-up invitation; link coverage 0.19). Pages under 0.5 link coverage on the 20 stage briefs: human 0, Qwen instruct 5, Qwen format control 4, Qwen base 13, Gemma instruct 0, Gemma format control 2, Gemma pt 8. The broken rubric judges layout, not content, so raters will likely pass such pages. Decided by the user before stage 50 and before any diversity number:
  - Brokenness keeps the Part 0 rubric and raters, unchanged, so Part 0 and Path 2 are judged alike. The research question is about layout, and diversity is measured on wireframes, which hide all text.
  - Content fidelity is reported, never used to drop pages: mean link coverage for every set, Part 0 and Path 2, next to the validity numbers (`src/validity.py`, "On brief" column). A content filter only in Path 2 would break consistency with Part 0, where it was not used.
  - An on-brief sensitivity check (dropping briefs under 0.5 coverage) was considered and not adopted. If one is ever run, it must be labelled as added after results.
  - So if a base arm comes out more varied than its format control, the report must say how often that arm's pages left their brief, since off-brief pages can add layout variety that the brief did not ask for.
  - Brokenness in these small models cannot be reduced within the design: that would take retrying pages, larger models, or a better prompt, and all three are ruled out.

- **2026-11-18, freeze after stage 50.** All four arms have run stage 50 and their gates are logged below. From here on, nothing that shapes the pages changes: the prompt, the generation code, the four base-prompt configs and the Colab requirements. Their git object hashes at the freeze (`git hash-object <file>`, first 12 characters):

  | File | Hash |
  | --- | --- |
  | `prompts/base.txt` | `87c1c48d5b13` |
  | `src/generate.py` | `c4910708974d` |
  | `configs/qwen_base.yaml` | `dc226259dc85` |
  | `configs/gemma_pt.yaml` | `98f8490ed331` |
  | `configs/qwen_inst_baseprompt.yaml` | `9ca003aca881` |
  | `configs/gemma_it_baseprompt.yaml` | `7b7939312f82` |
  | `requirements-colab.txt` (vLLM 0.33.0) | `6176395364e8` |

  If any of them must change, every base-prompt page made before the change is deleted and that arm starts again from stage 5. The stage 5 to 50 pages are real batch 1 pages and stay in. Analysis code (`src/path2_gates.py`, `src/validity.py`, rendering, scoring) is not frozen, but the decision rules above are. Stage 150, batch 2 at stage 150, and the two full batches follow.

- **2026-11-18, renderer bug found at stage 150 and fixed (analysis code, not frozen).** Format-control Qwen page 14347 (batch 1) has a `<form>` holding a field with `id="style"`. In a browser that field hides the form's own `.style`, so the wireframe script in `src/render.py` crashed and the page was recorded as failed to load. That is a bug in our renderer, not the model: any page with such a form, human or AI, would have hit it. The script now reads the real style in that one case (`css(el)` in `WIREFRAME_JS` and `SETTLE_JS`), with a test in `tests/test_render.py`. Check that nothing else moved: 30 already-rendered pages (6 each from human, Qwen instruct, Gemma pt, Qwen base batch 2 and Sonnet) were rendered again and their wireframes are pixel-identical to the saved ones. No Part 0 page had a render error, so no Part 0 render is affected. Page 14347 was re-rendered and passes.
- **2026-11-19, measured area stays 1280 x 2048 (no rule changed).** Path 2 uses the same top 1280 x 2048 px wireframes as Part 0, embedded at 224 x 364. The 1280 x 4096 canvas proposed in `HANDOFF.md` (open question 5) was not adopted. Tall base pages are judged on their top 2048 px only. Decided by the user before any Path 2 page was embedded or scored.

## Gate log

| Date | Arm | Stage | Gate | Result |
| --- | --- | --- | --- | --- |
| 2026-11-18 | `qwen_base` | 5 | 1, mechanics | Pass. 5 / 5 start with the prompt and stop at one `</html>`; 0 cut off; 4 / 5 show content (4260 empty body, a model result). |
| 2026-11-18 | `gemma_pt` | 5 | 1, mechanics | Pass. 5 / 5 start with the prompt and stop at one `</html>`; 0 cut off; 5 / 5 show content. |
| 2026-11-18 | `qwen_inst_baseprompt` | 5 | 1, mechanics | Pass. 5 / 5 start with the prompt; 4 stopped at one `</html>`; page 1895 cut off at 6,000 tokens in a loop repeating the same CSS rules (a model result for gate 2 and the broken rating); 0 render errors. |
| 2026-11-18 | `gemma_it_baseprompt` | 5 | 1, mechanics | Pass. 5 / 5 start with the prompt and stop at one `</html>`; 0 cut off; 5 / 5 show content. |

From here on, gates are checked with `python -m src.path2_gates --stage N`.

| Date | Arm | Stage | Gate | Result |
| --- | --- | --- | --- | --- |
| 2026-11-18 | `qwen_base` | 20 | 1, 2, 3 | Gate 1 pass (after the checker correction above; 8659 and 14919 ended without `</html>`). Gate 2 **missed**: 19 / 20 non-blank, 3 / 20 cut off (15%). Gate 3 pass: coverage 0.39 against instruct 0.72 (54%). |
| 2026-11-18 | `qwen_inst_baseprompt` | 20 | 1, 2, 3 | Pass. 20 / 20 non-blank, 1 cut off (5%). Coverage 0.76 against 0.72. |
| 2026-11-18 | `gemma_pt` | 20 | 1, 2, 3 | Gate 1 pass. Gate 2 **missed**: 20 / 20 non-blank, 4 / 20 cut off (20%). Gate 3 pass: coverage 0.53 against instruct 0.99 (54%). |
| 2026-11-18 | `gemma_it_baseprompt` | 20 | 1, 2, 3 | Pass. 20 / 20 non-blank, 0 cut off. Coverage 0.89 against 0.99. |
| 2026-11-18 | `gemma_pt` | 50 | 1, 2, 3 | Gate 1: checker flagged 48 / 50 plus 1 render error; inspected, all model output, code works. 3288 cut off after emitting unused filler tokens and starting a new copy of the prompt ("A web page built from this brief...") with no `</html>` before it, so the stop could not fire; 16692 is one page with a stray `<!DOCTYPE html>` after `</head>`; 14957 has `<meta http-equiv="refresh">` to another file, so the page navigates away and the renderer records it as failed to load (a broken page). Checker left strict. Gate 2 **missed**, reported only (as decided at stage 20): 49 / 50 non-blank, 6 / 50 cut off (12%). Gate 3 **missed**, reported, not fixed (as the criteria say): coverage 0.44 against instruct 0.96 (46%). Logged with the user's agreement. |
| 2026-11-18 | `gemma_it_baseprompt` | 50 | 1, 2, 3 | Pass. 50 / 50 mechanics, 0 render errors, 50 / 50 non-blank, 0 cut off. Coverage 0.92 against 0.96. |
| 2026-11-18 | `qwen_base` | 50 | 1, 2, 3 | Gate 1: checker flagged 49 / 50; inspected, model output, code works: 14957 is cut off and has a garbled `<?xml ...?><!DOCTYPE html PUBLIC` written as text inside a `<p>`, not a second document. Checker left strict. Gate 2 **missed**, reported only (as decided at stage 20): 49 / 50 non-blank (4260, the empty body from stage 5), 9 / 50 cut off (18%); of the 6 new cut-offs, 1 is `<|fim_pad|>` filler again and 5 are long pages. Gate 3 pass: coverage 0.44 against instruct 0.73 (60%). |
| 2026-11-18 | `qwen_inst_baseprompt` | 50 | 1, 2, 3 | Pass. 50 / 50 mechanics, 0 render errors, 50 / 50 non-blank, 2 / 50 cut off (4%). Coverage 0.76 against 0.73. |
| 2026-11-18 | `qwen_base` | 150, b1 / b2 | 1, 2, 3 (reported) | Gate 1 flagged 2 / 3 pages, all model output: stray `<!DOCTYPE>` mid-page (14957 b1, 10032 and 7853 b2) or the model restarting the prompt text (1438 b1, 16627 b2); 0 render errors. Non-blank 97% / 99%. Cut off 32 (21%) / 25 (17%). Coverage 0.40 / 0.39 against instruct 0.72 / 0.76 (56% / 51%). |
| 2026-11-18 | `qwen_inst_baseprompt` | 150, b1 / b2 | 1, 2, 3 (reported) | b1: one render error (14347) was a renderer bug, fixed (note below); after re-rendering, all gates pass. b2: gate 1 flagged page 11, a stray `<!DOCTYPE>` mid-page (model output). Non-blank 100% / 100%. Cut off 4 (3%) / 2 (1%). Coverage 0.71 / 0.74 against 0.72 / 0.76. |
| 2026-11-18 | `gemma_pt` | 150, b1 / b2 | 1, 2, 3 (reported) | Gate 1 flagged 3 / 3 pages, all model output: stray `<!DOCTYPE>` mid-page (16692 b1; 10691, 14957, 1679 b2) or the model restarting the prompt text (3288, 8368 b1); 1 / 1 render errors, both `<meta http-equiv="refresh">` redirects (14957 b1, 12910 b2). Non-blank 97% / 95%. Cut off 23 (15%) / 26 (17%). Coverage 0.39 / 0.37 against instruct 0.93 / 0.92 (42% / 40%). |
| 2026-11-18 | `gemma_it_baseprompt` | 150, b1 / b2 | 1, 2, 3 (reported) | Pass in both batches. Non-blank 100%, 0 cut off. Coverage 0.91 / 0.91 against 0.93 / 0.92. |

Full batches, all 449 briefs (`python -m src.path2_gates --stage 449 --batch N`). Before the check, the seven frozen files still matched their freeze hashes, and every page's seed matched `seed_for(batch, id)`.

| Date | Arm | Stage | Gate | Result |
| --- | --- | --- | --- | --- |
| 2026-11-19 | `qwen_base` | 449, b1 / b2 | 1, 2, 3 (reported) | Gate 1 flagged 6 / 5 pages, all model output: a second document started mid-page (in a `<title>`, in PHP, after garbled text) or the model restarting the prompt text (19, 4211 b1). Render errors 1 / 1, both redirects written by the model (11202 b1 `window.location`, 3380 b2 meta refresh). Non-blank 434 (97%) / 431 (96%). Cut off 78 (17%) / 85 (19%). Median tokens 1,888 / 1,971. Coverage 0.39 / 0.39 against instruct 0.73 / 0.73 (54% / 54%). |
| 2026-11-19 | `qwen_inst_baseprompt` | 449, b1 / b2 | 1, 2, 3 (reported) | b1 passes every gate. b2: gate 1 flags only page 11 (stray `<!DOCTYPE>`, from stage 150). 0 render errors. Non-blank 100% / 100%. Cut off 11 (2%) / 8 (2%). Coverage 0.71 / 0.73 against 0.73 / 0.73. |
| 2026-11-19 | `gemma_pt` | 449, b1 / b2 | 1, 2, 3 (reported) | Gate 1 flagged 10 / 7 pages, all model output: a second document started mid-page (some inside a JavaScript string, a comment or after `<unused60>` filler tokens) or the model restarting the prompt text (3288, 3714, 8368, 927 b1; 10668 b2). Render errors 2 / 2, all meta-refresh redirects written by the model (14957, 4241 b1; 12910, 9031 b2). Non-blank 419 (93%) / 429 (96%). Cut off 73 (16%) / 69 (15%). Median tokens 2,310 / 2,139. Coverage 0.40 / 0.38 against instruct 0.93 / 0.92 (43% / 42%). |
| 2026-11-19 | `gemma_it_baseprompt` | 449, b1 / b2 | 1, 2, 3 (reported) | Pass in both batches. 0 render errors, non-blank 100%, 0 cut off. Coverage 0.90 / 0.90 against 0.93 / 0.92. |

Generation is complete for all four arms. No render error came from our code. The redirect pages have no screenshot and go to the broken rating as pages that failed to load.
