# Rater calibration: do Sonnet raters go easy on Sonnet pages?

Sonnet 5.5 generated some of the pages, so Sonnet 5.5 raters might judge them too gently. Two Sonnet 5.5 raters re-rated 150 of the 750 v3-brief pages that two Opus 5.5 raters had already judged: 30 per set (human, Sonnet batches 1 and 2, Qwen batch 2, Gemma batch 2), with up to 10 Opus-flagged pages per set. They used the same screenshots, rubric, and prompt, in a fresh shuffle. Full output: `data/renders/v3briefs/calib_sonnet/results.txt`.

## Sonnet pages against other pages

"Caught" is the number of Opus-broken pages that both Sonnet raters also flagged.

| Pages | Opus both | Sonnet both | Caught |
| --- | ---: | ---: | ---: |
| Sonnet (60) | 7 | 5 | 5 of 7 |
| Other (90) | 23 | 24 | 22 of 23 |

## Hand check

The project owner judged 20 Sonnet pages blind to model labels (every Sonnet page any rater flagged, plus random ones) and called 6 broken.

| Both-rater label | Matches hand label | Hand-broken pages missed |
| --- | ---: | --- |
| Opus | 17 of 20 | sonnet_b1 11465 |
| Sonnet | 19 of 20 | sonnet_b1 11465 |

Opus also flagged both pages Sonnet missed (sonnet_b1 7557 and sonnet_b2 16873), and the owner judged both fine. Sonnet agreed with the owner on both.

## Decision

The first part of the rule fired: Sonnet caught 71% of Opus-broken Sonnet pages against 96% of the others, a gap of 24 points (the limit was 20). The hand check did not fire the second part, because no hand-broken page was caught by Opus and missed by Sonnet. The v4 rating therefore uses rater 1 = Opus 5.5 and rater 2 = Sonnet 5.5 on every page, and every one-rater flag gets a blind verdict.

## Limitation

All raters, the brief writer, and one of the three generators are Anthropic models, so the pipeline could favor Sonnet pages. The calibration found Sonnet raters catching fewer Opus-broken Sonnet pages than other pages (5 of 7 against 22 of 23). It cannot say why. Only 7 Sonnet pages were Opus-broken, so only a large bias would show, and two missed pages decide the gap. The hand check, the one check with no model involved, sided with Sonnet on both pages (the owner judged them not broken) and found no broken Sonnet page that Opus caught and Sonnet missed. The one page the owner called broken and both models missed (sonnet_b1 11465) shows a shared blind spot, not a Sonnet-only one. The v4 design limits the risk: Opus rates every page, so a broken Sonnet page escapes only if Opus misses it too, and one-rater flags get a blind verdict. Any remaining bias runs toward a smaller Sonnet gap from human pages. A missed broken page keeps its brief in the broken-free check, and on v3 pages broken pages added variety, so a miss would shrink the measured gap and could not create it.
