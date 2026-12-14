# Summary

Split: **dev**. Pairs evaluated: **105** (all pairs within the split; scores derived from agreed song labels). Pairs with an UNCLEAR song excluded: **0**. Songs: **15**.

Spearman with label-derived scores (main result: situation), with song-level 95% intervals (10000 resamples). Cosine ranges differ across methods; compare orderings, not score levels. Pairs share songs, so intervals come from resampling songs, not pairs. With few songs the intervals are wide; results are exploratory. Pair-level p-values in summary.csv assume independent pairs and are too small; use the intervals.

| method | n_pairs | spearman_situation | situation_ci95_low | situation_ci95_high | spearman_emotion | emotion_ci95_low | emotion_ci95_high |
|---|---|---|---|---|---|---|---|
| tfidf | 105 | 0.004 | -0.236 | 0.308 | 0.178 | -0.163 | 0.449 |
| bge_m3 | 105 | 0.141 | -0.129 | 0.409 | 0.244 | -0.129 | 0.513 |
| qwen3_emo | 105 | 0.178 | -0.100 | 0.473 | 0.149 | -0.147 | 0.406 |
| qwen3_sit | 105 | 0.076 | -0.165 | 0.297 | 0.144 | -0.184 | 0.434 |

## RQ2 subset: pairs whose songs share an emotion family

| method | n_pairs | spearman_situation | reason |
|---|---|---|---|
| tfidf | 18 | 0.017 |  |
| bge_m3 | 18 | 0.121 |  |
| qwen3_emo | 18 | 0.198 |  |
| qwen3_sit | 18 | -0.045 |  |

## Excluding same-artist pairs

Excluded 4 same-artist pairs; 101 remain.

| method | n_pairs | spearman_situation | situation_ci95_low | situation_ci95_high | spearman_emotion | emotion_ci95_low | emotion_ci95_high |
|---|---|---|---|---|---|---|---|
| tfidf | 101 | -0.030 | -0.265 | 0.270 | 0.147 | -0.206 | 0.441 |
| bge_m3 | 101 | 0.103 | -0.159 | 0.377 | 0.213 | -0.172 | 0.503 |
| qwen3_emo | 101 | 0.147 | -0.115 | 0.445 | 0.114 | -0.164 | 0.353 |
| qwen3_sit | 101 | 0.046 | -0.203 | 0.271 | 0.114 | -0.218 | 0.420 |
