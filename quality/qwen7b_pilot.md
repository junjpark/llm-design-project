# Qwen 7B pilot: switching rule

Written 2026-12-13, before any Qwen2.5-Coder-7B-Instruct page was generated.

## Why

Qwen2.5-Coder-3B-Instruct breaks 39% to 40% of its v5 pages (175 and 178 of 449), so the broken-free check keeps only about 240 briefs. Studies 2 and 3 use 5 samples per prompt, where that rate costs much more. The 7B is the same family and prompt, so it may break fewer pages. Qwen stays in the study either way: dropping it would leave Study 3's temperature and top_p rows on one open model.

## Pilot

- Config `configs/qwen_inst7b_v5.yaml`: `qwen_inst_v5` with the 7B model, bf16 on an L4. Prompt, briefs, temperature, max_tokens and seeds unchanged.
- Generate trial stage 50, batch 1 (`notebooks/part0_qwen.ipynb`, `CONFIG = 'qwen_inst7b_v5'`).
- Broken rating as in v5: two blind raters (Opus 5.5 high, Sonnet 5.5 high), the user decides one-rater flags.

On the same 50 briefs, the v5 broken counts are: Qwen 3B 16 (batch 1) and 25 (batch 2), Gemma 3 4B 7 and 7, Sonnet 0 (batch 1).

## Rule

- **Switch to the 7B** if at most 10 of the 50 batch 1 pages are broken (20% or less). Then generate its two full batches and redo Study 1 for it.
- **Otherwise keep the 3B**, and report its broken rate as a limitation.
- Either way, the 3B's Study 1 results stay in the report.
- The rule looks only at the broken rate. No Vendi or style score of 7B pages is computed before the decision.
- The write-up names the open models' sizes (Qwen 7B or 3B, Gemma 4B) and makes no Qwen-against-Gemma claim that size could explain.

## Outcome (2026-12-13)

- All 50 pages generated, none cut off at max_tokens (median 912 tokens), all 50 rendered (`data/renders/qwen_inst7b_v5_batch1/`).
- Broken rating in `data/renders/qwen7b_pilot_blind/`: the raters agree on 45 of 50; 10 broken by both, 5 flagged by one (the user kept 2 and 8 as broken, dropped 7, 19 and 49).
- **12 of 50 broken (24%), above the limit of 10. Qwen stays at 3B.** No Vendi or style score of the 7B pages was computed.
- Page 14919 loads `rick.jpg` as a script (`src.violations`). Its retry was not run: the rule had already failed.
- For reference, the 3B broke 16 and 25 of the same briefs, so the 7B breaks fewer pages but not enough to pass the limit.
