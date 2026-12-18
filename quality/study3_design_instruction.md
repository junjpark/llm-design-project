# Study 3: the design instruction lever

**Status: draft, 2026-12-14.** Written before any page at these levels exists. It becomes fixed when both partners approve it, before the check stage below. After that, a change is a dated note, and every wording tried is reported.

## Why this lever

It replaces the README's prompt-specificity lever (1 sentence, key content as a list, full content). The briefs were audited to contain no design words, so even the full level gives the model no design direction. Cutting content changes what goes on the page, and it leaves less for the design to adapt to, which muddles Study 2's content sensitivity. The question a user faces is different: if I ask for design, do I get more variety? Sonnet 5.5 rejects non-default temperature and top_p, so this is Sonnet's only Study 3 lever.

## Levels

Each level adds one paragraph after the brief. The text is the same for every brief and names no style, so any added variety comes from the model, not from a list of styles we hand it. Everything else is the v5 prompt (`prompts/instruct_v5.txt`), word for word.

| Level | Prompt file | Added paragraph |
| --- | --- | --- |
| none | `instruct_v5.txt` | (nothing) |
| nudge | `instruct_v5_nudge.txt` | Give the page a distinctive visual design of its own; avoid a generic template look. |
| brainstorm | `instruct_v5_brainstorm.txt` | Before writing any code, list 5 very different visual directions for this page, numbered 1 to 5, one line each. Then build the page in direction {k}. |

At the brainstorm level, the last line becomes "Reply with the 5 numbered directions, then the HTML, starting with <!DOCTYPE html>." `src.generate.extract_html` keeps only the HTML, so the list is not part of the page; it stays in `pages.jsonl` as part of the reply.

**Direction number k.** `src.generate.direction_for(batch, id)`: each brief's samples 1 to 5 (batches 1 to 5) build directions 1 to 5 once each, in an order fixed by the page id. k is the only thing that varies between prompts at this level, and it carries no design content. The idea follows work on mode collapse that has a model list several options before sampling one ("verbalized sampling"); check the citation before the write-up.

## Runs

- **Models:** Sonnet 5.5, Qwen2.5-Coder-3B-Instruct and Gemma 3 4B-it, with the v5 settings unchanged (`configs/<model>_v5_nudge.yaml`, `<model>_v5_brainstorm.yaml`; only `name` and `prompt_template` differ, which `tests/test_generate.py` checks).
- **Pages:** the Studies 2–3 prompt set (`briefs/study23_ids.txt`, the first 100 of the trial order, so `--sample 100`) × 5 samples, batches 1 to 5, per model and level: 2 levels × 3 models × 500 = 3,000 pages. The none level is the Study 2 set.
- **Cost:** Sonnet's 1,000 pages cost about $35 through the Batch API, which `src.generate_claude` uses. The check stage measured it: nudge pages average about 5,400 output tokens ($0.028 a page) and brainstorm pages about 8,300 ($0.042), against 4,200 for the none level. The generator prints its own estimate and asks first; it bases that on the pages already in the folder, or 3,000 output tokens a page for an empty one.

## Check stage, before the full runs

The first 20 briefs of the trial order, batch 1, for each model and level (120 pages; Sonnet's 40 cost under $1). Proposed gates, per model and level:

1. At most 2 of 20 pages cut off at max_tokens.
2. At most 1 of 20 replies with no HTML document to extract.
3. Brainstorm only: at least 18 of 20 replies list 5 numbered directions before the HTML.

`python -m src.design_gates DIR...` checks the three gates for each batch folder (gate 3 only for brainstorm folders) and prints pass or FAIL. A page that fails a gate is model output and is reported. If a gate fails, the run stops for a decision. Any change to the wording reruns the check stage.

## Scoring and reporting

- Scored like every other Study 3 set: Vendi as a percentage of human (one sample per prompt) and content sensitivity, on every track.
- Broken pages are rated as in v5 and every result is reported with and without them.
- Reported, not scored: how often the brainstorm replies list 5 directions, and, for each level, the share of pages that load a web font.

### Check-stage results (2026-12-18)

Recorded after the fact: no output of the check stage was saved (Colab cell 14 runs the gates but its notebook outputs are empty), so the gates were recomputed on 2026-12-18 from `pages.jsonl`. All gates pass. The batch-1 folders now hold the full 100 briefs, because the stages nest, and `src.design_gates` reads a whole folder and scales its limits to the page count (10, 5 and 90 of 100). So the table below applies the doc's limits (2, 1 and 18 of 20) to the first 20 ids of `briefs/study23_ids.txt` in each folder, with the same `has_html` and `lists_directions` checks, and the command's own full-batch-1 counts follow it.

`.venv/bin/python -m src.design_gates data/outputs/{sonnet,qwen_inst,gemma_it}_v5_{nudge,brainstorm}/batch1`

Check stage, first 20 briefs of batch 1 (gate 3 is for brainstorm only):

| Set | Gate 1: cut off (at most 2) | Gate 2: no HTML (at most 1) | Gate 3: 5 directions listed (at least 18) |
|---|---|---|---|
| sonnet_v5_nudge | 0 pass | 0 pass | n/a |
| sonnet_v5_brainstorm | 0 pass | 0 pass | 20 pass |
| qwen_inst_v5_nudge | 0 pass | 0 pass | n/a |
| qwen_inst_v5_brainstorm | 0 pass | 0 pass | 19 pass |
| gemma_it_v5_nudge | 0 pass | 0 pass | n/a |
| gemma_it_v5_brainstorm | 0 pass | 0 pass | 20 pass |

Full batch 1, 100 pages per set (what the command prints; limits at most 10, 5 and at least 90): cut off 0, 0, 1, 0, 0, 0 and no HTML 1, 0, 0, 1, 0, 0 in the order above (Sonnet nudge's one is a refusal; Qwen brainstorm's is a reply with no HTML); directions listed 100 (Sonnet), 97 (Qwen), 100 (Gemma). Every gate passes.

Passing means the full runs go ahead on the wording above, unchanged.
