# Instruction candidates for the dev check (PLAN step 21)

`candidates.csv` lists every instruction tried on dev. Written 2026-12-14, **before any
dev results were computed**. Nothing is added after seeing results.

Design (following Su et al. 2023, INSTRUCTOR [VERIFY]):
- Each target (situation, emotion) gets the same five kinds of candidate, so neither
  method gets more tuning effort than the other:
  - the original draft wording;
  - a short and a detailed wording in the INSTRUCTOR template
    ("Represent the (domain) (text type) for (task objective)");
  - a paraphrase of each in the Qwen3 model-card style ("Given ..., retrieve ...").
- Detail level (short vs. detailed) and paraphrase spread are reported as in INSTRUCTOR's
  analysis. Detailed wordings name the target's parts and say to ignore the other dimension.
- No-instruction Qwen3 is reported as a reference row, never selected.

Selection rule (fixed before running; `python -m src.tune_prompts`):
1. Score each candidate on all 105 dev pairs: Spearman with the label-derived score of its
   own target (situation candidates vs. situation score, emotion vs. emotion).
2. Best = highest rho. A candidate is *tied* with the best if the 95% song-level bootstrap
   interval of (its rho - best rho) contains 0 (2,000 resamples of the 15 dev songs, seed 13).
3. Winner = the tied candidate with the fewest words (ties broken by higher rho).
