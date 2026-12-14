# Emotion traps

Split: **dev**. Pairs evaluated: **105** (all pairs within the split; scores derived from agreed song labels). Pairs with an UNCLEAR song excluded: **0**.

Categories from label-derived scores: true match = same central experience; broad trap = same emotion, different situation family; fine trap = same emotion, same family, different central experience.

Score = share of (trap, true match) comparisons where the method scores the trap lower (ties 0.5). 0.5 = cannot tell them apart; 1.0 = always ranks the trap lower.

| method | category | n_traps | n_true_matches | share_trap_scored_lower |
|---|---|---|---|---|
| tfidf | BROAD_TRAP | 4 | 10 | 0.425 |
| tfidf | FINE_TRAP | 2 | 10 | 0.150 |
| bge_m3 | BROAD_TRAP | 4 | 10 | 0.375 |
| bge_m3 | FINE_TRAP | 2 | 10 | 0.350 |
| qwen3_emo | BROAD_TRAP | 4 | 10 | 0.575 |
| qwen3_emo | FINE_TRAP | 2 | 10 | 0.100 |
| qwen3_sit | BROAD_TRAP | 4 | 10 | 0.425 |
| qwen3_sit | FINE_TRAP | 2 | 10 | 0.350 |

## Category counts

| final_category | n |
|---|---|
| TRUE_MATCH | 10 |
| BROAD_TRAP | 4 |
| FINE_TRAP | 2 |
| OTHER | 89 |
