# Paired bootstrap

Split: **eval**. Pairs evaluated: **1326** (all pairs within the split; scores derived from agreed song labels). Pairs with an UNCLEAR song excluded: **159**.

Pairs share songs, so intervals come from resampling songs, not pairs. With few songs the intervals are wide; results are exploratory. Pair-level p-values in summary.csv assume independent pairs and are too small; use the intervals.

## All evaluated pairs

Difference: rho(qwen3_sit) - rho(qwen3_emo) with the given label-derived score; 10000 song-level resamples (seed 13); 95% percentile interval.

| rating | n_pairs | observed_diff | ci95_low | ci95_high | share_diff_gt_0 | resamples_dropped_undefined |
|---|---|---|---|---|---|---|
| situation | 1326 | -0.058 | -0.191 | 0.059 | 0.177 | 0 |
| emotion | 1326 | -0.132 | -0.248 | -0.017 | 0.010 | 0 |

## Excluding same-artist pairs (79 excluded, 1247 remain)

Difference: rho(qwen3_sit) - rho(qwen3_emo) with the given label-derived score; 10000 song-level resamples (seed 13); 95% percentile interval.

| rating | n_pairs | observed_diff | ci95_low | ci95_high | share_diff_gt_0 | resamples_dropped_undefined |
|---|---|---|---|---|---|---|
| situation | 1247 | -0.046 | -0.182 | 0.074 | 0.234 | 0 |
| emotion | 1247 | -0.122 | -0.243 | -0.003 | 0.022 | 0 |
