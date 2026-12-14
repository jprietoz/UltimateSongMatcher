# Emotion traps

Split: **eval**. Pairs evaluated: **1326** (all pairs within the split; scores derived from agreed song labels). Pairs with an UNCLEAR song excluded: **159**.

Categories from label-derived scores: true match = same central experience; broad trap = same emotion, different situation family; fine trap = same emotion, same family, different central experience.

Score = share of (trap, true match) comparisons where the method scores the trap lower (ties 0.5). 0.5 = cannot tell them apart; 1.0 = always ranks the trap lower.

| method | category | n_traps | n_true_matches | share_trap_scored_lower |
|---|---|---|---|---|
| tfidf | BROAD_TRAP | 41 | 123 | 0.487 |
| tfidf | FINE_TRAP | 20 | 123 | 0.593 |
| bge_m3 | BROAD_TRAP | 41 | 123 | 0.517 |
| bge_m3 | FINE_TRAP | 20 | 123 | 0.441 |
| qwen3_emo | BROAD_TRAP | 41 | 123 | 0.531 |
| qwen3_emo | FINE_TRAP | 20 | 123 | 0.331 |
| qwen3_sit | BROAD_TRAP | 41 | 123 | 0.496 |
| qwen3_sit | FINE_TRAP | 20 | 123 | 0.356 |

## Category counts

| final_category | n |
|---|---|
| TRUE_MATCH | 123 |
| BROAD_TRAP | 41 |
| FINE_TRAP | 20 |
| OTHER | 1142 |
