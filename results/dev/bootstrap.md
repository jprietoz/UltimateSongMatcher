# Paired bootstrap

Split: **dev**. Pairs evaluated: **105** (all pairs within the split; scores derived from agreed song labels). Pairs with an UNCLEAR song excluded: **0**.

Pairs share songs, so intervals come from resampling songs, not pairs. With few songs the intervals are wide; results are exploratory. Pair-level p-values in summary.csv assume independent pairs and are too small; use the intervals.

## All evaluated pairs

Difference: rho(qwen3_sit) - rho(qwen3_emo) with the given label-derived score; 10000 song-level resamples (seed 13); 95% percentile interval.

| rating | n_pairs | observed_diff | ci95_low | ci95_high | share_diff_gt_0 | resamples_dropped_undefined |
|---|---|---|---|---|---|---|
| situation | 105 | -0.101 | -0.421 | 0.168 | 0.203 | 0 |
| emotion | 105 | -0.006 | -0.349 | 0.331 | 0.469 | 0 |

## Excluding same-artist pairs (4 excluded, 101 remain)

Difference: rho(qwen3_sit) - rho(qwen3_emo) with the given label-derived score; 10000 song-level resamples (seed 13); 95% percentile interval.

| rating | n_pairs | observed_diff | ci95_low | ci95_high | share_diff_gt_0 | resamples_dropped_undefined |
|---|---|---|---|---|---|---|
| situation | 101 | -0.102 | -0.443 | 0.170 | 0.206 | 3 |
| emotion | 101 | 0.001 | -0.370 | 0.342 | 0.478 | 0 |
