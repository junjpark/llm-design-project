# Vendi intervals: bootstrap vs half-sample (2026-12-18)

**Decision:** 95% intervals on Vendi (src.score, and Vendi % of human in src.score23) use half-samples, not the bootstrap. Content sensitivity in src.score23 keeps the bootstrap. Point estimates are unchanged. Decided before any Study 3 result was reported.

## The problem

The bootstrap redraws the briefs with replacement, so about a third of each replicate is copies. A copy adds a page identical to one already there, which lowers Vendi, and it lowers it more the more diverse the set:

| Set (color roles, 76 pages) | Vendi | Mean over bootstrap replicates | Drop |
| --- | --- | --- | --- |
| 76 completely different pages | 76 | 43.1 | 43% |
| Human | 11.13 | 9.51 | 15% |
| Gemma 3 4B | 5.31 | 4.98 | 6% |
| Qwen2.5-Coder-3B | 4.78 | 4.53 | 5% |

In "Vendi % of human" the denominator shrinks more than the numerator, so the replicates sit above the estimate and the interval is shifted up. Layout (human Vendi about 1.8) barely shows it; color roles (about 11) shows it most.

## The simulation

`scripts/vendi_interval_sim.py`. Population: the 448 Study 1 briefs with a human, Sonnet 5.5, Qwen and Gemma page, used only because the true value is known there. A simulated study draws 76 briefs without repeats (the Study 3 size); the truth is the mean of the statistic over 4,000 such draws. 500 studies × 1,000 replicates per track. Because studies come from a finite pool of 448, an interval of the right width covers about 97%, not 95% (the oracle column uses the true spread, so it shows 95).

Methods:
- **Percentile:** the old bootstrap interval.
- **Basic:** the bootstrap interval reflected around the estimate. **Basic-log:** the same on the log scale.
- **Half-sample:** 38 of the 76 briefs without repeats; interval = estimate minus the 97.5th and 2.5th percentiles of each draw's deviation from the draws' mean. A half-sample without repeats has about the full sample's variance and never contains a copy.

Coverage of a nominal 95% interval (misses below / above the truth):

| Track | Statistic | Percentile | Basic | Basic-log | Half-sample | Oracle |
| --- | --- | --- | --- | --- | --- | --- |
| Color roles | Qwen % of human | 82.6 (0.0/17.4) | 78.2 (21.6/0.2) | 79.6 (19.6/0.8) | 97.0 (2.2/0.8) | 93.8 |
| | Gemma % of human | 81.8 (0.0/18.2) | 76.4 (23.6/0.0) | 76.8 (22.8/0.4) | 95.6 (4.0/0.4) | 95.6 |
| | Sonnet % of human | 94.6 (3.6/1.8) | 86.6 (8.4/5.0) | 88.4 (5.2/6.4) | 93.2 (5.0/1.8) | 95.8 |
| | Sonnet − Qwen | 87.2 (12.8/0.0) | 89.0 (1.2/9.8) | 89.0 (1.2/9.8) | 94.8 (4.0/1.2) | 96.2 |
| | Gemma − Qwen | 96.0 (2.0/2.0) | 97.2 (0.8/2.0) | 97.2 (0.8/2.0) | 98.0 (0.4/1.6) | 95.8 |
| Color | Qwen % of human | 94.2 (1.8/4.0) | 85.0 (14.0/1.0) | 88.8 (8.4/2.8) | 92.6 (6.6/0.8) | 95.4 |
| | Gemma % of human | 95.4 (1.2/3.4) | 87.0 (12.6/0.4) | 89.6 (8.2/2.2) | 94.0 (5.4/0.6) | 95.0 |
| | Sonnet % of human | 95.0 (2.0/3.0) | 88.6 (10.0/1.4) | 90.0 (6.4/3.6) | 93.4 (5.8/0.8) | 95.0 |
| | Sonnet − Qwen | 94.4 (3.6/2.0) | 93.6 (3.6/2.8) | 93.6 (3.6/2.8) | 96.4 (2.8/0.8) | 94.2 |
| | Gemma − Qwen | 94.6 (1.8/3.6) | 93.8 (1.8/4.4) | 93.8 (1.8/4.4) | 97.2 (0.4/2.4) | 94.2 |
| Layout | Qwen % of human | 95.2 (2.4/2.4) | 91.6 (7.0/1.4) | 92.6 (5.4/2.0) | 95.0 (3.8/1.2) | 94.8 |
| | Gemma % of human | 94.4 (2.2/3.4) | 92.2 (5.6/2.2) | 92.2 (5.0/2.8) | 95.8 (2.4/1.8) | 94.4 |
| | Sonnet % of human | 94.4 (3.2/2.4) | 88.0 (10.4/1.6) | 88.0 (9.6/2.4) | 92.6 (6.0/1.4) | 95.2 |
| | Sonnet − Qwen | 94.8 (2.2/3.0) | 93.2 (2.8/4.0) | 93.2 (2.8/4.0) | 95.2 (1.8/3.0) | 94.8 |
| | Gemma − Qwen | 93.2 (1.0/5.8) | 92.4 (2.0/5.6) | 92.4 (2.0/5.6) | 93.8 (1.0/5.2) | 94.2 |

## Reading

- The percentile interval fails where Vendi is high: on color roles it misses 17–18% of the time, always above. On color and layout it is fine.
- Basic and basic-log overcorrect and are worse than doing nothing on most rows.
- Half-sample covers 92.6–98.0% everywhere. Its weak spot is a mild lean to misses below (up to 6.6%) on color and Sonnet layout.

## Limits

- One page per brief; the 200 random page draws of src.score23 are not simulated.
- Interaction and decoration were not simulated. Their human Vendi (2.8 and 1.3) is low, like layout's, where the old interval was fine too.
- Mean pair distance in src.score also moved to half-samples (one code path). It is a mean, so the bootstrap was not biased for it beyond the copied pairs at distance 0; half-samples remove those too.
