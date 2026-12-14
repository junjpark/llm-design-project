# Study 3: the temperature and top_p levers

**Status: draft, 2026-12-14.** Written before any page at these values exists. It becomes fixed when both partners approve it, before the check stage below. After that, a change is a dated note, and every value tried is reported.

## Levels

Qwen2.5-Coder-3B-Instruct and Gemma 3 4B-it only: Sonnet 5.5 rejects non-default temperature and top_p (checked 2026-12-14), so its only Study 3 lever is the design instruction. Everything else is the v5 setup (`prompts/instruct_v5.txt`, min_p 0, max_tokens 6000, no top_k). The Study 2 pages (temperature 1.0, top_p 1.0) are one level of both levers.

| Lever | Values | Held fixed | Configs |
| --- | --- | --- | --- |
| Temperature | 0.7 · **1.0** · 1.3 | top_p 1.0 | `<model>_v5_temp07.yaml`, `_temp13.yaml` |
| top_p | 0.8 · 0.95 · **1.0** | temperature 1.0 | `<model>_v5_topp080.yaml`, `_topp095.yaml` |

Bold: the Study 2 level. `<model>` is `qwen_inst` or `gemma_it`. Each config differs from `<model>_v5.yaml` only in `name` and the one setting, which `tests/test_generate.py` checks; `src.generate.sampling` passes top_p to vLLM (default 1.0, so older configs run as before).

Why these values:
- **Temperature 0.7** is Qwen2.5-Coder's recommended setting (its `generation_config.json`: temperature 0.7, top_p 0.8, top_k 20, repetition penalty 1.05, checked 2026-12-14), so it stands for what a user gets from the model's defaults. Gemma 3's published recommendation is temperature 1.0, top_k 64, top_p 0.95; its `generation_config.json` is gated, so check it on Colab before the write-up.
- **Temperature 1.3** is the only level that asks whether more randomness closes the gap. It is also the level most likely to break pages, hence the gates below.
- **top_p 0.8 and 0.95** are Qwen2.5's and Gemma 3's recommended values. top_p cannot go above 1.0, so this lever can only cut randomness: it asks whether the truncated settings people actually use shrink diversity further.
- The recommended top_k (Qwen 20, Gemma 64) and Qwen's repetition penalty are not used, so each lever moves one setting.

## Check stage, before the full runs

The first 20 briefs of the trial order, batch 1, for each model and new value: 2 models × 4 values × 20 = 160 pages, on Colab (notebook cell 12). Gates, per model and value:

1. At most 2 of 20 pages cut off at max_tokens.
2. At most 1 of 20 replies with no HTML document to extract.
3. All 160 pages get the v5 broken rating (two blind raters, Opus 5.5 and Sonnet 5.5; the user decides one-rater flags). For each lever, the projected common brief set must be at least 50, the minimum in `quality/study23_broken_rule.md`:

   projected = 100 × the product, over the lever's six sets (2 models × 3 levels), of P(at least 2 of 5 pages ok) = 1 − q⁵ − 5(1 − q)q⁴,

   with q the set's broken rate: the Study 2 rate for the 1.0 level (Qwen 0.378, Gemma 0.154 over batches 1 to 5) and the check-stage rate for a new level. Example: with Gemma at 0.25 at temperature 1.3 and the 0.7 levels as broken as 1.0, Qwen can break up to about 60% of its 1.3 pages (projected 56) before the gate fails (65%: 48).

If a gate fails, the run stops for a decision. If temperature 1.3 fails gate 1 or 3, the next value tried is 1.2, with a new check stage; every value tried is reported. A page that fails a gate is model output and is reported.

### Check-stage results (2026-12-14)

All gates passed. Gate 1: no page cut off. Gate 2: one reply with no HTML (Qwen temperature 1.3, brief 16639: 22 tokens of gibberish). Gate 3: the raters agreed on 146 of 160 pages; the user kept 6 and dropped 8 of the 14 one-rater flags. Broken pages, of 20:

| Level | Qwen | Gemma |
|---|---|---|
| temperature 0.7 | 7 | 3 |
| temperature 1.3 | 11 | 4 |
| top_p 0.8 | 7 | 2 |
| top_p 0.95 | 7 | 2 |

Projected common brief set: temperature 64.6, top_p 82.8 (minimum 50). Temperature 1.3 stays; no 1.2 run. Ratings are in `data/renders/study3_sampling_check_blind/` (`broken.json`, `verdicts.txt`).

## Full runs

The 100 Studies 2–3 briefs (`briefs/study23_ids.txt`, `--sample 100`) × 5 samples (batches 1 to 5) for each model and new value: 2 models × 4 values × 500 = 4,000 pages, free on Colab (notebook cell 13). The check stage's 20 pages are the first 20 of batch 1 and are kept (the stages nest). Violation check, retry, render and broken rating as for the Study 2 batches.

## Scoring and reporting

- Scored like every other Study 3 set: Vendi as a percentage of human and content sensitivity (W, A), on every track.
- Broken pages follow `quality/study23_broken_rule.md`: dropped one page at a time, with one common brief set per lever table (the six sets above) and the 50-brief minimum. Every number is reported with all pages and broken-free.
- Each set's broken rate and cut-off rate are reported: a setting that widens diversity by breaking pages is a result too.
