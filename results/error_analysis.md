# Error analysis lists (eval, PLAN step 29)

For each method: the **traps it scored highest** (same emotion, different situation, yet ranked as similar) and the **true matches it scored lowest** (same central experience, yet ranked as dissimilar). *Percentile* = where the pair falls among all 1326 eval pairs for that method (100 = the most similar pair). A trap above the 50th percentile, or a true match below it, is an error worth reading.

Labels are the agreed song labels: emotion; situation family / central experience. Read the songs and explain in your own words what likely fooled the method (paraphrase, never quote lyrics).

## tfidf

Traps above the 50th percentile: 30 of 61. True matches below it: 62 of 123.

### Highest-scored traps (top 10)

| pair | type | percentile | score | song A | song B |
|---|---|---|---|---|---|
| eval_809 | broad trap | 99.8 | 0.630 | s026 Malcolm Todd – Walk to Class (Insecurity; Self-Worth / self doubt) | s055 Beyoncé – Love Drought (Insecurity; Imbalance / taken for granted) |
| eval_424 | broad trap | 94.7 | 0.532 | s014 Laufey, Philharmonia Orchestra – Let You Break My Heart Again (Longing; Unattainable / not chosen) | s039 Ariana Grande – we can't be friends (wait for your love) (Longing; Separation / still attached) |
| eval_1057 | broad trap | 92.9 | 0.517 | s036 Tyla, Tems – No.1 (feat. Tems) (Confidence; Imbalance / taken for granted) | s043 Malcolm Todd – Mr. Incorrect (Confidence; Separation / moved on) |
| eval_263 | broad trap | 87.9 | 0.496 | s009 The Marías – Back To Me (Longing; Separation / still attached) | s014 Laufey, Philharmonia Orchestra – Let You Break My Heart Again (Longing; Unattainable / not chosen) |
| eval_1322 | broad trap | 87.3 | 0.494 | s047 SZA – Drew Barrymore (Insecurity; Self-Worth / self doubt) | s055 Beyoncé – Love Drought (Insecurity; Imbalance / taken for granted) |
| eval_937 | broad trap | 85.7 | 0.489 | s031 Ariana Grande – everytime (Uncertainty; Imbalance / toxic relationship) | s045 Billie Eilish – CHIHIRO (Uncertainty; Separation / still attached) |
| eval_1434 | broad trap | 83.9 | 0.482 | s055 Beyoncé – Love Drought (Insecurity; Imbalance / taken for granted) | s061 Ariana Grande – needy (Insecurity; Self-Worth / self doubt) |
| eval_184 | broad trap | 81.1 | 0.474 | s006 Steve Lacy – the feeling (Longing; Imbalance / partner wont commit) | s039 Ariana Grande – we can't be friends (wait for your love) (Longing; Separation / still attached) |
| eval_158 | broad trap | 80.5 | 0.471 | s005 Olivia Rodrigo – cigarette smoke (Regret; Separation / still attached) | s068 Bruno Mars – When I Was Your Man (Regret; Betrayal / ex with someone new) |
| eval_446 | broad trap | 76.6 | 0.457 | s014 Laufey, Philharmonia Orchestra – Let You Break My Heart Again (Longing; Unattainable / not chosen) | s063 The Marías – Sienna (Longing; Separation / still attached) |

### Lowest-scored true matches (bottom 10)

| pair | type | percentile | score | song A | song B |
|---|---|---|---|---|---|
| eval_976 | true match | 1.2 | 0.190 | s033 Ariana Grande – Baby I (Love; Union / found) | s052 Daniel Caesar, H.E.R. – Best Part (feat. H.E.R.) (Love; Union / found) |
| eval_534 | true match | 1.4 | 0.192 | s016 Laufey – Promise (Longing; Separation / still attached) | s062 Steve Lacy – Infrunami (Regret; Separation / still attached) |
| eval_154 | true match | 2.0 | 0.196 | s005 Olivia Rodrigo – cigarette smoke (Regret; Separation / still attached) | s062 Steve Lacy – Infrunami (Regret; Separation / still attached) |
| eval_823 | true match | 3.1 | 0.209 | s027 Faye Webster – In A Good Way (Love; Union / found) | s033 Ariana Grande – Baby I (Love; Union / found) |
| eval_1270 | true match | 4.5 | 0.223 | s044 Laufey – Fragile (Longing; Separation / still attached) | s062 Steve Lacy – Infrunami (Regret; Separation / still attached) |
| eval_846 | true match | 5.1 | 0.232 | s027 Faye Webster – In A Good Way (Love; Union / found) | s056 Kali Uchis – ILYSMIH (Love; Union / found) |
| eval_1155 | true match | 6.7 | 0.246 | s039 Ariana Grande – we can't be friends (wait for your love) (Longing; Separation / still attached) | s062 Steve Lacy – Infrunami (Regret; Separation / still attached) |
| eval_327 | true match | 7.4 | 0.249 | s010 Olivia Rodrigo – expectations (Confidence; Separation / moved on) | s035 Daniel Caesar – Let Me Go (Acceptance; Separation / moved on) |
| eval_1011 | true match | 7.5 | 0.250 | s034 Ariana Grande, Big Sean – Right There (Love; Union / found) | s056 Kali Uchis – ILYSMIH (Love; Union / found) |
| eval_858 | true match | 7.8 | 0.252 | s028 Laufey – Must Be Love (Love; Union / found) | s033 Ariana Grande – Baby I (Love; Union / found) |

## bge_m3

Traps above the 50th percentile: 34 of 61. True matches below it: 45 of 123.

### Highest-scored traps (top 10)

| pair | type | percentile | score | song A | song B |
|---|---|---|---|---|---|
| eval_594 | broad trap | 98.0 | 0.730 | s020 Marvin Gaye – Just To Keep You Satisfied (Acceptance; Imbalance / toxic relationship) | s035 Daniel Caesar – Let Me Go (Acceptance; Separation / moved on) |
| eval_633 | fine trap | 97.7 | 0.729 | s021 Justin Bieber, Drake – Right Here (Love; Union / pursuing) | s033 Ariana Grande – Baby I (Love; Union / found) |
| eval_651 | fine trap | 97.1 | 0.725 | s021 Justin Bieber, Drake – Right Here (Love; Union / pursuing) | s051 Daniel Caesar, Kali Uchis – Get You (feat. Kali Uchis) (Love; Union / found) |
| eval_424 | broad trap | 96.2 | 0.722 | s014 Laufey, Philharmonia Orchestra – Let You Break My Heart Again (Longing; Unattainable / not chosen) | s039 Ariana Grande – we can't be friends (wait for your love) (Longing; Separation / still attached) |
| eval_596 | broad trap | 95.7 | 0.721 | s020 Marvin Gaye – Just To Keep You Satisfied (Acceptance; Imbalance / toxic relationship) | s037 Ariana Grande – eternal sunshine (Acceptance; Betrayal / cheated on) |
| eval_1057 | broad trap | 94.6 | 0.716 | s036 Tyla, Tems – No.1 (feat. Tems) (Confidence; Imbalance / taken for granted) | s043 Malcolm Todd – Mr. Incorrect (Confidence; Separation / moved on) |
| eval_601 | fine trap | 93.8 | 0.715 | s020 Marvin Gaye – Just To Keep You Satisfied (Acceptance; Imbalance / toxic relationship) | s042 Daniel Caesar – Loose (Acceptance; Imbalance / manipulated) |
| eval_1022 | broad trap | 92.4 | 0.710 | s035 Daniel Caesar – Let Me Go (Acceptance; Separation / moved on) | s037 Ariana Grande – eternal sunshine (Acceptance; Betrayal / cheated on) |
| eval_1084 | broad trap | 91.6 | 0.707 | s037 Ariana Grande – eternal sunshine (Acceptance; Betrayal / cheated on) | s042 Daniel Caesar – Loose (Acceptance; Imbalance / manipulated) |
| eval_1027 | broad trap | 91.1 | 0.706 | s035 Daniel Caesar – Let Me Go (Acceptance; Separation / moved on) | s042 Daniel Caesar – Loose (Acceptance; Imbalance / manipulated) |

### Lowest-scored true matches (bottom 10)

| pair | type | percentile | score | song A | song B |
|---|---|---|---|---|---|
| eval_824 | true match | 2.1 | 0.548 | s027 Faye Webster – In A Good Way (Love; Union / found) | s034 Ariana Grande, Big Sean – Right There (Love; Union / found) |
| eval_1360 | true match | 2.2 | 0.549 | s049 Frank Ocean – Thinkin Bout You (Longing; Separation / still attached) | s062 Steve Lacy – Infrunami (Regret; Separation / still attached) |
| eval_223 | true match | 2.5 | 0.553 | s008 Olivia Rodrigo – lacy (Jealousy; Self-Worth / self doubt) | s026 Malcolm Todd – Walk to Class (Insecurity; Self-Worth / self doubt) |
| eval_1324 | true match | 2.6 | 0.553 | s047 SZA – Drew Barrymore (Insecurity; Self-Worth / self doubt) | s057 boy pablo – i hope she loves me back (Insecurity; Self-Worth / self doubt) |
| eval_534 | true match | 3.5 | 0.558 | s016 Laufey – Promise (Longing; Separation / still attached) | s062 Steve Lacy – Infrunami (Regret; Separation / still attached) |
| eval_154 | true match | 6.3 | 0.570 | s005 Olivia Rodrigo – cigarette smoke (Regret; Separation / still attached) | s062 Steve Lacy – Infrunami (Regret; Separation / still attached) |
| eval_304 | true match | 8.8 | 0.583 | s009 The Marías – Back To Me (Longing; Separation / still attached) | s062 Steve Lacy – Infrunami (Regret; Separation / still attached) |
| eval_242 | true match | 10.6 | 0.588 | s008 Olivia Rodrigo – lacy (Jealousy; Self-Worth / self doubt) | s047 SZA – Drew Barrymore (Insecurity; Self-Worth / self doubt) |
| eval_1471 | true match | 11.0 | 0.589 | s062 Steve Lacy – Infrunami (Regret; Separation / still attached) | s063 The Marías – Sienna (Longing; Separation / still attached) |
| eval_859 | true match | 12.1 | 0.591 | s028 Laufey – Must Be Love (Love; Union / found) | s034 Ariana Grande, Big Sean – Right There (Love; Union / found) |

## qwen3_emo

Traps above the 50th percentile: 48 of 61. True matches below it: 40 of 123.

### Highest-scored traps (top 10)

| pair | type | percentile | score | song A | song B |
|---|---|---|---|---|---|
| eval_1022 | broad trap | 98.6 | 0.816 | s035 Daniel Caesar – Let Me Go (Acceptance; Separation / moved on) | s037 Ariana Grande – eternal sunshine (Acceptance; Betrayal / cheated on) |
| eval_194 | broad trap | 97.4 | 0.806 | s006 Steve Lacy – the feeling (Longing; Imbalance / partner wont commit) | s049 Frank Ocean – Thinkin Bout You (Longing; Separation / still attached) |
| eval_652 | fine trap | 97.4 | 0.806 | s021 Justin Bieber, Drake – Right Here (Love; Union / pursuing) | s052 Daniel Caesar, H.E.R. – Best Part (feat. H.E.R.) (Love; Union / found) |
| eval_692 | fine trap | 96.8 | 0.804 | s022 Bruno Mars – Risk It All (Love; Union / pursuing) | s052 Daniel Caesar, H.E.R. – Best Part (feat. H.E.R.) (Love; Union / found) |
| eval_634 | fine trap | 95.1 | 0.798 | s021 Justin Bieber, Drake – Right Here (Love; Union / pursuing) | s034 Ariana Grande, Big Sean – Right There (Love; Union / found) |
| eval_158 | broad trap | 95.0 | 0.797 | s005 Olivia Rodrigo – cigarette smoke (Regret; Separation / still attached) | s068 Bruno Mars – When I Was Your Man (Regret; Betrayal / ex with someone new) |
| eval_1338 | broad trap | 94.9 | 0.796 | s048 SZA – Open Arms (just SZA) (Sadness; Separation / moved on) | s054 Doja Cat – Been Like This (Sadness; Imbalance / toxic relationship) |
| eval_601 | fine trap | 93.5 | 0.789 | s020 Marvin Gaye – Just To Keep You Satisfied (Acceptance; Imbalance / toxic relationship) | s042 Daniel Caesar – Loose (Acceptance; Imbalance / manipulated) |
| eval_651 | fine trap | 93.2 | 0.787 | s021 Justin Bieber, Drake – Right Here (Love; Union / pursuing) | s051 Daniel Caesar, Kali Uchis – Get You (feat. Kali Uchis) (Love; Union / found) |
| eval_184 | broad trap | 92.2 | 0.784 | s006 Steve Lacy – the feeling (Longing; Imbalance / partner wont commit) | s039 Ariana Grande – we can't be friends (wait for your love) (Longing; Separation / still attached) |

### Lowest-scored true matches (bottom 10)

| pair | type | percentile | score | song A | song B |
|---|---|---|---|---|---|
| eval_1291 | true match | 7.5 | 0.556 | s045 Billie Eilish – CHIHIRO (Uncertainty; Separation / still attached) | s063 The Marías – Sienna (Longing; Separation / still attached) |
| eval_154 | true match | 10.3 | 0.569 | s005 Olivia Rodrigo – cigarette smoke (Regret; Separation / still attached) | s062 Steve Lacy – Infrunami (Regret; Separation / still attached) |
| eval_1237 | true match | 10.4 | 0.570 | s043 Malcolm Todd – Mr. Incorrect (Confidence; Separation / moved on) | s048 SZA – Open Arms (just SZA) (Sadness; Separation / moved on) |
| eval_155 | true match | 14.1 | 0.586 | s005 Olivia Rodrigo – cigarette smoke (Regret; Separation / still attached) | s063 The Marías – Sienna (Longing; Separation / still attached) |
| eval_1324 | true match | 15.1 | 0.588 | s047 SZA – Drew Barrymore (Insecurity; Self-Worth / self doubt) | s057 boy pablo – i hope she loves me back (Insecurity; Self-Worth / self doubt) |
| eval_1112 | true match | 20.8 | 0.612 | s038 Ariana Grande – bye (Confidence; Separation / moved on) | s043 Malcolm Todd – Mr. Incorrect (Confidence; Separation / moved on) |
| eval_223 | true match | 21.2 | 0.613 | s008 Olivia Rodrigo – lacy (Jealousy; Self-Worth / self doubt) | s026 Malcolm Todd – Walk to Class (Insecurity; Self-Worth / self doubt) |
| eval_781 | true match | 22.5 | 0.617 | s025 Big Sean, E-40 – I Don't Fuck With You (Anger; Betrayal / ex with someone new) | s068 Bruno Mars – When I Was Your Man (Regret; Betrayal / ex with someone new) |
| eval_340 | true match | 22.9 | 0.618 | s010 Olivia Rodrigo – expectations (Confidence; Separation / moved on) | s048 SZA – Open Arms (just SZA) (Sadness; Separation / moved on) |
| eval_535 | true match | 23.3 | 0.618 | s016 Laufey – Promise (Longing; Separation / still attached) | s063 The Marías – Sienna (Longing; Separation / still attached) |

## qwen3_sit

Traps above the 50th percentile: 38 of 61. True matches below it: 49 of 123.

### Highest-scored traps (top 10)

| pair | type | percentile | score | song A | song B |
|---|---|---|---|---|---|
| eval_634 | fine trap | 99.9 | 0.738 | s021 Justin Bieber, Drake – Right Here (Love; Union / pursuing) | s034 Ariana Grande, Big Sean – Right There (Love; Union / found) |
| eval_1022 | broad trap | 98.0 | 0.693 | s035 Daniel Caesar – Let Me Go (Acceptance; Separation / moved on) | s037 Ariana Grande – eternal sunshine (Acceptance; Betrayal / cheated on) |
| eval_184 | broad trap | 97.4 | 0.690 | s006 Steve Lacy – the feeling (Longing; Imbalance / partner wont commit) | s039 Ariana Grande – we can't be friends (wait for your love) (Longing; Separation / still attached) |
| eval_594 | broad trap | 97.1 | 0.685 | s020 Marvin Gaye – Just To Keep You Satisfied (Acceptance; Imbalance / toxic relationship) | s035 Daniel Caesar – Let Me Go (Acceptance; Separation / moved on) |
| eval_937 | broad trap | 96.9 | 0.684 | s031 Ariana Grande – everytime (Uncertainty; Imbalance / toxic relationship) | s045 Billie Eilish – CHIHIRO (Uncertainty; Separation / still attached) |
| eval_1338 | broad trap | 96.4 | 0.680 | s048 SZA – Open Arms (just SZA) (Sadness; Separation / moved on) | s054 Doja Cat – Been Like This (Sadness; Imbalance / toxic relationship) |
| eval_1434 | broad trap | 95.9 | 0.679 | s055 Beyoncé – Love Drought (Insecurity; Imbalance / taken for granted) | s061 Ariana Grande – needy (Insecurity; Self-Worth / self doubt) |
| eval_051 | fine trap | 95.4 | 0.676 | s001 Olivia Rodrigo – begged (Neglect; Imbalance / toxic relationship) | s065 Omar Apollo – Endlessly (Neglect; Imbalance / taken for granted) |
| eval_601 | fine trap | 93.6 | 0.667 | s020 Marvin Gaye – Just To Keep You Satisfied (Acceptance; Imbalance / toxic relationship) | s042 Daniel Caesar – Loose (Acceptance; Imbalance / manipulated) |
| eval_656 | fine trap | 92.9 | 0.663 | s021 Justin Bieber, Drake – Right Here (Love; Union / pursuing) | s056 Kali Uchis – ILYSMIH (Love; Union / found) |

### Lowest-scored true matches (bottom 10)

| pair | type | percentile | score | song A | song B |
|---|---|---|---|---|---|
| eval_1324 | true match | 1.6 | 0.460 | s047 SZA – Drew Barrymore (Insecurity; Self-Worth / self doubt) | s057 boy pablo – i hope she loves me back (Insecurity; Self-Worth / self doubt) |
| eval_824 | true match | 5.2 | 0.489 | s027 Faye Webster – In A Good Way (Love; Union / found) | s034 Ariana Grande, Big Sean – Right There (Love; Union / found) |
| eval_065 | true match | 8.1 | 0.501 | s003 Olivia Rodrigo, Robert Smith – what's wrong with me (Uncertainty; Imbalance / toxic relationship) | s020 Marvin Gaye – Just To Keep You Satisfied (Acceptance; Imbalance / toxic relationship) |
| eval_534 | true match | 8.4 | 0.502 | s016 Laufey – Promise (Longing; Separation / still attached) | s062 Steve Lacy – Infrunami (Regret; Separation / still attached) |
| eval_154 | true match | 10.3 | 0.509 | s005 Olivia Rodrigo – cigarette smoke (Regret; Separation / still attached) | s062 Steve Lacy – Infrunami (Regret; Separation / still attached) |
| eval_1360 | true match | 11.7 | 0.513 | s049 Frank Ocean – Thinkin Bout You (Longing; Separation / still attached) | s062 Steve Lacy – Infrunami (Regret; Separation / still attached) |
| eval_074 | true match | 16.6 | 0.527 | s003 Olivia Rodrigo, Robert Smith – what's wrong with me (Uncertainty; Imbalance / toxic relationship) | s031 Ariana Grande – everytime (Uncertainty; Imbalance / toxic relationship) |
| eval_1306 | true match | 17.1 | 0.528 | s046 SZA – Normal Girl (Insecurity; Self-Worth / self doubt) | s057 boy pablo – i hope she loves me back (Insecurity; Self-Worth / self doubt) |
| eval_823 | true match | 17.3 | 0.528 | s027 Faye Webster – In A Good Way (Love; Union / found) | s033 Ariana Grande – Baby I (Love; Union / found) |
| eval_1296 | true match | 18.3 | 0.530 | s046 SZA – Normal Girl (Insecurity; Self-Worth / self doubt) | s047 SZA – Drew Barrymore (Insecurity; Self-Worth / self doubt) |

## Fooled every embedding method

Percentiles for bge_m3, qwen3_emo and qwen3_sit. These are the clearest cases to discuss.

### Traps in the top quarter for all three (13)

| pair | type | bge_m3 | qwen3_emo | qwen3_sit | song A | song B |
|---|---|---|---|---|---|---|
| eval_1022 | broad trap | 92 | 99 | 98 | s035 Daniel Caesar – Let Me Go (Acceptance; Separation / moved on) | s037 Ariana Grande – eternal sunshine (Acceptance; Betrayal / cheated on) |
| eval_601 | fine trap | 94 | 94 | 94 | s020 Marvin Gaye – Just To Keep You Satisfied (Acceptance; Imbalance / toxic relationship) | s042 Daniel Caesar – Loose (Acceptance; Imbalance / manipulated) |
| eval_634 | fine trap | 81 | 95 | 100 | s021 Justin Bieber, Drake – Right Here (Love; Union / pursuing) | s034 Ariana Grande, Big Sean – Right There (Love; Union / found) |
| eval_1338 | broad trap | 83 | 95 | 96 | s048 SZA – Open Arms (just SZA) (Sadness; Separation / moved on) | s054 Doja Cat – Been Like This (Sadness; Imbalance / toxic relationship) |
| eval_651 | fine trap | 97 | 93 | 83 | s021 Justin Bieber, Drake – Right Here (Love; Union / pursuing) | s051 Daniel Caesar, Kali Uchis – Get You (feat. Kali Uchis) (Love; Union / found) |
| eval_051 | fine trap | 88 | 88 | 95 | s001 Olivia Rodrigo – begged (Neglect; Imbalance / toxic relationship) | s065 Omar Apollo – Endlessly (Neglect; Imbalance / taken for granted) |
| eval_652 | fine trap | 84 | 97 | 88 | s021 Justin Bieber, Drake – Right Here (Love; Union / pursuing) | s052 Daniel Caesar, H.E.R. – Best Part (feat. H.E.R.) (Love; Union / found) |
| eval_596 | broad trap | 96 | 88 | 85 | s020 Marvin Gaye – Just To Keep You Satisfied (Acceptance; Imbalance / toxic relationship) | s037 Ariana Grande – eternal sunshine (Acceptance; Betrayal / cheated on) |
| eval_656 | fine trap | 89 | 86 | 93 | s021 Justin Bieber, Drake – Right Here (Love; Union / pursuing) | s056 Kali Uchis – ILYSMIH (Love; Union / found) |
| eval_1434 | broad trap | 80 | 91 | 96 | s055 Beyoncé – Love Drought (Insecurity; Imbalance / taken for granted) | s061 Ariana Grande – needy (Insecurity; Self-Worth / self doubt) |
| eval_633 | fine trap | 98 | 77 | 89 | s021 Justin Bieber, Drake – Right Here (Love; Union / pursuing) | s033 Ariana Grande – Baby I (Love; Union / found) |
| eval_1084 | broad trap | 92 | 85 | 75 | s037 Ariana Grande – eternal sunshine (Acceptance; Betrayal / cheated on) | s042 Daniel Caesar – Loose (Acceptance; Imbalance / manipulated) |
| eval_671 | fine trap | 75 | 79 | 77 | s022 Bruno Mars – Risk It All (Love; Union / pursuing) | s029 Lady Gaga, Bruno Mars – Die With A Smile (Love; Union / found) |

### True matches in the bottom quarter for all three (2)

| pair | type | bge_m3 | qwen3_emo | qwen3_sit | song A | song B |
|---|---|---|---|---|---|---|
| eval_1324 | true match | 3 | 15 | 2 | s047 SZA – Drew Barrymore (Insecurity; Self-Worth / self doubt) | s057 boy pablo – i hope she loves me back (Insecurity; Self-Worth / self doubt) |
| eval_154 | true match | 6 | 10 | 10 | s005 Olivia Rodrigo – cigarette smoke (Regret; Separation / still attached) | s062 Steve Lacy – Infrunami (Regret; Separation / still attached) |

## Songs most often involved in errors

Count of (method, pair) errors a song is part of: a trap in a method's top quarter or a true match in its bottom quarter, over the three embedding methods.

| song | errors |
|---|---|
| s021 Justin Bieber, Drake – Right Here (Love; Union / pursuing) | 18 |
| s062 Steve Lacy – Infrunami (Regret; Separation / still attached) | 11 |
| s020 Marvin Gaye – Just To Keep You Satisfied (Acceptance; Imbalance / toxic relationship) | 9 |
| s037 Ariana Grande – eternal sunshine (Acceptance; Betrayal / cheated on) | 9 |
| s034 Ariana Grande, Big Sean – Right There (Love; Union / found) | 9 |
| s042 Daniel Caesar – Loose (Acceptance; Imbalance / manipulated) | 8 |
| s006 Steve Lacy – the feeling (Longing; Imbalance / partner wont commit) | 8 |
| s035 Daniel Caesar – Let Me Go (Acceptance; Separation / moved on) | 7 |
| s048 SZA – Open Arms (just SZA) (Sadness; Separation / moved on) | 7 |
| s029 Lady Gaga, Bruno Mars – Die With A Smile (Love; Union / found) | 7 |

