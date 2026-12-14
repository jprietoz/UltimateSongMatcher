# Dev/eval split

Seed 13; 15 dev and 55 eval songs; best of 20000 random subsets (cost 1.39).

### emotion_family

| value | total | dev | eval | dev_expected |
|---|---|---|---|---|
| Affection | 16 | 3 | 13 | 3.4 |
| Fragility | 15 | 3 | 12 | 3.2 |
| Hostility | 6 | 2 | 4 | 1.3 |
| Release | 10 | 2 | 8 | 2.1 |
| Sorrow | 23 | 5 | 18 | 4.9 |

### situation_family

| value | total | dev | eval | dev_expected |
|---|---|---|---|---|
| BETRAYAL | 4 | 1 | 3 | 0.9 |
| IMBALANCE | 18 | 4 | 14 | 3.9 |
| SELF_WORTH | 8 | 2 | 6 | 1.7 |
| SEPARATION | 18 | 4 | 14 | 3.9 |
| UNATTAINABLE | 4 | 1 | 3 | 0.9 |
| UNCLEAR | 3 | 0 | 3 | 0.6 |
| UNION | 15 | 3 | 12 | 3.2 |

## Deviations

- situation_family=UNCLEAR: all 3 songs in eval

Families with a single song can only be in one set.
