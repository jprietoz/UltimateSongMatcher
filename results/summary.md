# Summary

Split: **eval**. Pairs evaluated: **1326** (all pairs within the split; scores derived from agreed song labels). Pairs with an UNCLEAR song excluded: **159**. Songs: **52**.

Spearman with label-derived scores (main result: situation), with song-level 95% intervals (10000 resamples). Cosine ranges differ across methods; compare orderings, not score levels. Pairs share songs, so intervals come from resampling songs, not pairs. With few songs the intervals are wide; results are exploratory. Pair-level p-values in summary.csv assume independent pairs and are too small; use the intervals.

| method | n_pairs | spearman_situation | situation_ci95_low | situation_ci95_high | spearman_emotion | emotion_ci95_low | emotion_ci95_high |
|---|---|---|---|---|---|---|---|
| tfidf | 1326 | -0.026 | -0.113 | 0.078 | 0.014 | -0.087 | 0.124 |
| bge_m3 | 1326 | 0.118 | 0.005 | 0.234 | 0.095 | -0.008 | 0.207 |
| qwen3_emo | 1326 | 0.221 | 0.092 | 0.350 | 0.244 | 0.113 | 0.378 |
| qwen3_sit | 1326 | 0.163 | 0.060 | 0.268 | 0.112 | 0.010 | 0.216 |

## RQ2 subset: pairs whose songs share an emotion family

| method | n_pairs | spearman_situation | reason |
|---|---|---|---|
| tfidf | 297 | -0.104 |  |
| bge_m3 | 297 | 0.043 |  |
| qwen3_emo | 297 | 0.027 |  |
| qwen3_sit | 297 | -0.031 |  |

## Excluding same-artist pairs

Excluded 79 same-artist pairs; 1247 remain.

| method | n_pairs | spearman_situation | situation_ci95_low | situation_ci95_high | spearman_emotion | emotion_ci95_low | emotion_ci95_high |
|---|---|---|---|---|---|---|---|
| tfidf | 1247 | -0.027 | -0.122 | 0.086 | 0.022 | -0.081 | 0.136 |
| bge_m3 | 1247 | 0.116 | 0.002 | 0.235 | 0.093 | -0.009 | 0.201 |
| qwen3_emo | 1247 | 0.218 | 0.086 | 0.346 | 0.238 | 0.103 | 0.375 |
| qwen3_sit | 1247 | 0.171 | 0.068 | 0.277 | 0.116 | 0.012 | 0.222 |
