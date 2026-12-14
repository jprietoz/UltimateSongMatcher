# Dev check: Qwen3 instruction candidates

Dev songs: 15; pairs: 105. Targets are label-derived pair scores. Song-level bootstrap: 2000 resamples, seed 13. Selection rule: `prompts/candidates/README.md` (fixed before running).

## Dev pair targets

| target | score_0 | score_1 | score_2 |
|---|---|---|---|
| situation | 89 | 6 | 10 |
| emotion | 87 | 9 | 9 |

## Situation candidates (rho vs. situation score)

| cand_id | detail | style | words | rho | diff_vs_best | ci_lo | ci_hi | tied | rho_other_target |
|---|---|---|---|---|---|---|---|---|---|
| sit_draft | short | draft | 19 | 0.077 | -0.052 | -0.176 | 0.093 | True | 0.219 |
| sit_tmpl_short | short | instructor | 12 | 0.065 | -0.064 | -0.222 | 0.115 | True | 0.131 |
| sit_qwen_short | short | qwen | 12 | 0.076 | -0.053 | -0.198 | 0.088 | True | 0.144 |
| sit_tmpl_detail | detailed | instructor | 33 | 0.044 | -0.085 | -0.210 | 0.030 | True | 0.170 |
| sit_qwen_detail | detailed | qwen | 34 | 0.129 | 0.000 | 0.000 | 0.000 | True | 0.208 |

Reference, no instruction: rho = 0.028 (not a candidate).

Mean rho by detail level: detailed 0.087, short 0.073.
Paraphrase spread sit_detail: 0.044 to 0.129 (gap 0.085).
Paraphrase spread sit_short: 0.065 to 0.076 (gap 0.011).

**Winner: `sit_qwen_short`**: Given song lyrics, retrieve other song lyrics about the same relationship situation

## Emotion candidates (rho vs. emotion score)

| cand_id | detail | style | words | rho | diff_vs_best | ci_lo | ci_hi | tied | rho_other_target |
|---|---|---|---|---|---|---|---|---|---|
| emo_draft | short | draft | 10 | 0.149 | 0.000 | 0.000 | 0.000 | True | 0.178 |
| emo_tmpl_short | short | instructor | 12 | 0.089 | -0.061 | -0.339 | 0.214 | True | 0.160 |
| emo_qwen_short | short | qwen | 12 | 0.112 | -0.037 | -0.343 | 0.206 | True | 0.133 |
| emo_tmpl_detail | detailed | instructor | 25 | 0.127 | -0.023 | -0.268 | 0.182 | True | 0.133 |
| emo_qwen_detail | detailed | qwen | 24 | 0.101 | -0.048 | -0.399 | 0.227 | True | 0.100 |

Reference, no instruction: rho = 0.079 (not a candidate).

Mean rho by detail level: detailed 0.114, short 0.117.
Paraphrase spread emo_detail: 0.101 to 0.127 (gap 0.026).
Paraphrase spread emo_short: 0.089 to 0.112 (gap 0.023).

**Winner: `emo_draft`**: Given song lyrics, represent the dominant emotions the narrator expresses.

Dev has 15 songs, so these numbers are a sanity check, not evidence. Do not report them as results.
