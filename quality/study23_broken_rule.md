# Studies 2 and 3: the broken-page rule

**Status: approved by both partners, 2026-12-19 (drafted 2026-12-14).** Written after the broken rating of batches 1 to 5 and before any Study 2 or 3 score was computed. It becomes fixed when both partners approve it. After that, a change is a dated note.

## Why Study 1's rule does not work here

Study 1 drops a brief from every set when any of its pages is broken (`src.score --exclude`). With one page per brief that loses little. Studies 2 and 3 use 5 pages per brief, and Qwen breaks about a third of its pages in every batch, so the same rule would keep only the briefs where all 5 Qwen pages are fine: 15 of 100.

Broken pages on the 100 shared briefs (`briefs/study23_ids.txt`), batches 1 to 5:

| | Sonnet 5.5 | Gemma 3 4B | Qwen2.5-Coder-3B |
| --- | --- | --- | --- |
| Broken per batch (of 100) | 0, 2, 2, 2, 5 | 17, 18, 13, 17, 12 | 33, 46, 35, 38, 37 |
| Pages not broken (of 500) | 489 | 423 | 311 |
| Briefs with all 5 pages ok | 90 | 59 | 15 |
| Briefs with at least 2 ok pages | 100 | 97 | 90 |
| Briefs with no ok page | 0 | 0 | 3 |

Sources: `data/renders/v5_blind/broken.json` (batches 1 and 2) and `data/renders/study2_b345_blind/broken.json` (batches 3 to 5). A broken page is one both raters flag, or one rater flags and the user keeps; a refused page counts as broken.

## The rule

1. **Drop pages, not briefs.** A broken page leaves the analysis; the brief's other pages stay.
2. **W, A and content sensitivity.** A brief counts only if it has at least 2 ok pages (W needs a same-brief pair). Every set in one comparison uses the same briefs: those with at least 2 ok pages in every set compared. For Study 2 (three models) that is **87 briefs**, keeping 425 Sonnet, 378 Gemma and 295 Qwen pages.
   - W: the mean similarity of each brief's same-brief pairs, then the mean over briefs, so a brief with 2 ok pages weighs as much as one with 5.
   - A: every different-brief pair among the ok pages of those briefs, each pair of briefs weighted equally.
   - W and A are means of pairs, so their expected value does not depend on how many pages go in. The "same number of pages" rule in the README is for Vendi, whose value grows with the number of pages.
3. **Vendi as a percentage of human.** One ok page per brief, to match the human set's one page per brief, drawn at random from the brief's ok pages; Vendi is averaged over 200 such draws. A brief counts when the human page is ok and every model compared has an ok page: **83 briefs** for Study 2, the same briefs for every model. (Changed 2026-12-15, before any Study 2 or 3 score: the draft took each model's first ok sample. The samples are drawn alike, so the first is no better than any other, and it used 1 of up to 5 pages per brief; the average uses them all and removes the luck of which sample came first.)
4. **Minimum.** A broken-free result counts only if its common brief set has at least 50 briefs. Below that it is reported as too few briefs, not interpreted.
5. **Report both.** Every number is reported with all pages and broken-free, and the broken-free number is the one interpreted, as in Study 1. Each set's broken rate is reported as a result of its own.
6. **Bootstrap.** Confidence intervals resample briefs, not pages, so all pages of a brief stay together.
7. **Study 3.** The same rule. The common brief set is computed over every set in one table (one lever's levels × the models at those levels), and the 50-brief minimum applies to it.

## Considered and rejected

- **Study 1's rule (drop the brief everywhere):** 15 briefs for Qwen.
- **A separate brief set per model:** more briefs per model, but each model keeps a different subset (Qwen keeps the briefs it finds easy), so a difference between models could come from the content instead of the model.
- **Exactly 2 ok pages per brief, subsampled:** equal page counts, but W would rest on one pair per brief, which is too noisy.
- **Vendi on batch 1 only:** 55 common briefs instead of 83, with no gain: a later sample is drawn from the same model and prompt.
- **Vendi on each brief's first ok sample:** the 2026-12-14 draft. Fair but noisy, since it scores one fixed draw and drops the other ok pages.
- **Vendi on all ok pages pooled:** not comparable with human's one page per brief, because Vendi grows with the number of pages and same-brief pages are partly alike.

## Known effect

Broken pages may resemble each other (an unstyled page looks like any other unstyled page), so dropping them can move W and A. The all-pages and broken-free numbers side by side show how much.
