# PLAN.md — Listening Beyond Emotion: Evaluating Emotional and Situational Similarity in Song Lyrics

> **For Claude Code:** This file is the source of truth. It follows the submitted **Mid Project Proposal (MP Proposal)**, plus a few additions the team agreed on (marked *[addition]*). Work phase by phase (§4). Tasks tagged **[HUMAN]** are done by the students; tasks tagged **[CC]** are implementation. Never fabricate labels, pair ratings, agreement scores, or results. Log completed work, failures, and substitutions in `PROGRESS.md`, one line each, newest first.
>
> The previous, larger plan is archived at `docs/PLAN_v1_archive.md`. Ideas from it that are not in this plan are listed as stretch goals or future work in §7.

**Team:** Jocelyn Prieto (jap2333), Themis Cabrera (tjc2193)

---

## 0. Ground Rules

1. **Never commit or print lyrics.** `data/lyrics/`, `data/songs.csv`, and caches stay gitignored. Shareable: song IDs, artists, titles, human labels and ratings, original paraphrases, and aggregate results.
2. **Never create, guess, or generate human data.** Song labels and pair ratings come only from the students, in `data/annotations/`. Model outputs stay in `results/`.
3. **Models never see human data.** All methods receive only cleaned lyrics: no titles, artists, labels, or ratings.
4. **Dev decides, eval reports.** Instruction wording and any settings are chosen on the dev set only and frozen before eval results are computed.
5. Seed = 13 everywhere (`random`, `numpy`, `torch`, sampling, bootstrap).
6. Record models, revisions, settings, instruction text, and split information in `results/run_config.json`.
7. Each method writes per-pair scores to `results/scores/<method>.csv` and one row to `results/summary.csv`.
8. If a method cannot run, log it in `PROGRESS.md` and continue with the rest.
9. Don't force results to support the hypotheses. Report undefined metrics as unavailable.
10. Synthetic or fake data is for smoke tests only: store it separately and never report its metrics.

---

## 1. Research Questions and Hypotheses

**Motivation.** A song can match a listener's emotion while describing an experience that doesn't fit. Sadness about unreturned affection differs from sadness about an ended relationship. We test whether NLP methods can tell these experiences apart, rather than matching songs on emotion alone.

**Research questions**

- **RQ1:** Do situation-focused instructions improve agreement with human judgments of situational similarity, compared with emotion-focused instructions?
- **RQ2:** Can instruction-based embedders separate experiences within the same broad emotion family?
- **RQ3:** Which methods most confuse emotional similarity with situational similarity?

**Hypotheses**

- **H1:** Situation-focused embeddings agree more closely with human situation ratings than emotion-focused embeddings.
- **H2:** Situation-focused embeddings rank emotion traps (strong emotional similarity, different situations) below pairs with strongly similar situations.

**Scope.** Lyrics only: no audio, genre, artist, or listener history. English, romantic and interpersonal relationships. This is a method-comparison experiment, not a recommender. Given the small dataset, findings are exploratory.

---

## 2. Definitions

### 2.1 Song labels

Each annotator gives every song three labels:

| Label | Chosen from | Notes |
|---|---|---|
| `emotion` | The 14 emotions below | The emotion family follows automatically |
| `situation_family` | The situation list built in step 4 | The broad kind of relationship event |
| `central_experience` | The experiences listed under that family | The specific version, **including the narrator's perspective** |

There is no separate narrator-role label. Perspective is built into each central experience.

**Emotions** (One Stop for Writers Emotion Thesaurus, grouped into 5 families):

| Family | Emotions |
|---|---|
| Sorrow | Sadness, Longing, Regret, Neglect |
| Hostility | Bitterness, Anger, Jealousy |
| Fragility | Insecurity, Uncertainty |
| Affection | Love, Desire, Hopefulness |
| Release | Acceptance, Confidence |

Label the emotion the narrator expresses, not the mood of the music. The list was reduced from 23 to 14 emotions on 2026-12-08: Hurt → Sadness, Loneliness → Longing, Unappreciated → Neglect, Resentment → Bitterness, Anxiety and Vulnerability → Insecurity, Adoration and Giddiness → Love, Relief → Acceptance (see `guidelines/CHANGELOG.md`).

**Situations** (built by the students in step 4, agreed by both on 2026-12-08). Entries come from the One Stop for Writers Conflict and Character Motivation Thesauruses; names marked *(adapted)* are not exact thesaurus titles. One-line definitions and short codes live in `guidelines/annotation_guidelines.md`.

| Situation family | Central experiences |
|---|---|
| Separation (no stated cause) | Still attached *(adapted)*; Moved on *(adapted)* |
| Betrayal & Replacement | Being cheated on; Seeing an ex with someone new; Being lied to (deception or broken trust) |
| Imbalance & Control | Being taken for granted; Being manipulated; A partner being unwilling to commit; Pursuing or staying in a toxic relationship *(adapted from "Pursuing a toxic desire")* |
| Unattainable Love | Not chosen by a love interest *(adapted: merges "Being rejected by a potential love interest" and "A love interest taking up with someone else")*; Having feelings for someone one shouldn't; A romance being stymied |
| Self-Worth | Experiencing a crisis of self-doubt (includes being unable to forgive oneself); Self-reconciliation *(adapted: merges "Forgiving oneself" and "Discovering one's true self")*; Being accepted by others |
| Union | Pursuing a lifelong partner *(adapted)*; Having found a lifelong partner *(adapted; both from "Finding a lifelong partner")* |
| Unclear / Not represented | (none) |

**Labeling rules** (students' decisions):
- **Sorting:** one situation per song. If the relationship has a problem, use a problem-side family; otherwise, Union.
- **Focus:** use a cause family (Betrayal, Imbalance) only if the lyrics center on that cause. Otherwise an ended relationship is Separation.
- **Arc:** each family holds its situation from problem through recovery. Whether the narrator has healed is a central experience, never a separate family. Feelings go in the emotion label.
- **Specific first:** choose the most specific experience that fits; fall back to the broader one otherwise.
- **Defined by what happens, not by feeling.** Check: an experience must be able to occur with different emotions (e.g., a "moved on" song can be sad).
- **Tie-breaks:** "feelings for someone one shouldn't" if the obstacle is who the person is, "stymied" if it is circumstances. Abandonment without deception → Separation. Friendship-only songs → Unclear, unless they celebrate a lifelong bond → Union / Having found a lifelong partner (any relationship type, added 2026-12-14).
- **Perspective:** built into experiences where it applies. For Separation, the narrator's current stance (still attached / moved on) is the perspective. Known gap: no experience for the narrator as wrongdoer in Betrayal (such songs fall back to Separation).
- **After agreed labels:** No merges (decided 2026-12-14): central experiences with only 1 song are kept. They can't form a true match, but they still form fine traps with other experiences in their family, which is what the study tests. Report the single-song and empty experiences.

### 2.2 Pair scores (the answer key)

**Changed 2026-12-14: no hand pair ratings.** Each pair's two scores are computed from the two songs' **agreed** labels with the tables below (same 0/1/2 meanings). Models never see the labels, so label-defined traps are a fair test. Emotion 1 no longer includes "partial overlap". Pairs with an UNCLEAR song are left out. Nothing checks the labels against a second judgment, so this is a limitation (§8).

**Situation similarity**

| Score | Meaning |
|---|---|
| 0 | Different situation family |
| 1 | Same family, different central experience (this includes differences in perspective) |
| 2 | Same central experience |

**Emotion similarity** (guide; the final wording lives in the guidelines)

| Score | Meaning |
|---|---|
| 0 | Different emotion families |
| 1 | Same family, different specific emotion (e.g., Regret vs. Longing), or partial overlap |
| 2 | Same or nearly the same emotion |

### 2.3 Predicted pair types (counts only since 2026-12-14)

Code compares the two songs' **agreed** labels to predict what kind of pair they make. With no draw, predicted types are only reported as counts (`results/pair_candidates.md`); the trap-drawing rule below is no longer used.

| Predicted type | Situation labels | Emotion labels | Purpose |
|---|---|---|---|
| `SAME_BOTH` | Same central experience | Same emotion family | Expected strong matches |
| `SAME_SIT_DIFF_EMO` | Same central experience | Different emotion family | Situation match despite a different mood |
| `FINE_TRAP` | Same family, different central experience | Same emotion family | The harder trap |
| `BROAD_TRAP` | Different family | Same emotion family | The MP Proposal's emotion trap |
| `DIFF_BOTH` | Different family | Different emotion family | Easy negatives |

Pairs with the same family, a different central experience, and a different emotion family fit no type and are never drawn.

**Drawing traps (middle option).** For `FINE_TRAP` and `BROAD_TRAP`, draw first from candidates whose songs share the **same specific emotion** (e.g., Regret + Regret), since these are most likely to be rated emotion = 2. Only if there are fewer such candidates than the target, fill the rest from candidates that share just the emotion family (e.g., Regret + Longing). Record which tier each drawn trap came from (`trap_tier = emotion | family`) and report the counts.

### 2.4 Final categories (based on the label-derived scores)

| Category | Agreed ratings |
|---|---|
| True match | situation = 2 |
| Broad trap | emotion = 2, situation = 0 |
| Fine trap | emotion = 2, situation = 1 |

A pair drawn as a predicted `FINE_TRAP` only counts as a fine trap if its agreed ratings are emotion 2 and situation 1. Report how many of each final category you actually got.

**Worked example.** Song A: the narrator cheated and regrets it. Song B: the narrator was cheated on and regrets the relationship. Both express Regret, so emotion = 2. Same family (infidelity), different central experience, so situation = 1. That makes it a **fine trap**. A true match would be two songs where both narrators were cheated on (situation = 2).

---

## 3. Workflow at a Glance

1. We label all 70 songs.
2. The script splits them into 15 dev and 55 eval songs.
3. It makes every pair within each split: 105 dev pairs and 1,485 eval pairs.
4. It assigns each pair a predicted type from our agreed labels.
5. It computes each pair's situation and emotion score from our agreed labels (no hand ratings, since 2026-12-14).
6. The models score every pair, and we compare their scores with the label-derived scores.

Results are computed on all eval pairs without an UNCLEAR song (1,326 of 1,485).

---

## 4. Step-by-Step Plan

### Phase 1: Lyrics

1. **[HUMAN]** Paste the lyrics shown on Spotify for each song in `data/song_pool.csv` into `data/lyrics/<song_id>.txt` (s001–s070).
2. **[CC]** `src/data.py` produces `data/songs.csv` with `song_id, artist, title, lyrics_raw, lyrics_dedup, lyrics_input`:
   - Remove section markers (e.g., `[Chorus]`), credits, and blank lines.
   - `lyrics_dedup` keeps only the first occurrence of each repeated line.
   - Keep pronouns and negations, and don't lowercase here.
   - Report average words and tokens per song (with both models' tokenizers) before and after deduplication: `results/lyrics_stats.md`.
3. **[CC] Done 2026-12-08** (`src/length_check.py`, no song shortened). Length check: does each song, plus the longer instruction, fit both models' input limits? Check the limits on the model cards **[VERIFY]**.
   - If a song is too long, `lyrics_input` is the longest opening passage that fits both models, and every method uses that same passage.
   - Otherwise `lyrics_input = lyrics_dedup`.
   - Report any shortened songs.

### Phase 2: Labeling scheme

4. **[HUMAN] Done 2026-12-08.** Situation list in §2.1, agreed by both students. How it was built:
   - Filtered the Conflict Thesaurus by its "relationship friction" tag, and added Character Motivation Thesaurus entries to cover conflict-free (positive) songs.
   - Drafted candidate families with LLM help (Fable 5.1) from four public Spotify playlists, **not** the project playlist, using titles and artists only. The students then chose, merged, renamed, and dropped every family and experience themselves. The LLM never labeled project songs, and its rough counts are not reported as data.
   - Short codes done (`guidelines/situations.csv`). Still to do: verify the thesaurus titles against the site.
5. **[HUMAN]** Write `guidelines/annotation_guidelines.md`, containing:
   - The emotion table.
   - The situation list, with a one-line definition of each central experience.
   - The 0/1/2 definitions for situation and emotion (§2.2), and the worked fine-trap example (§2.4).
   - The rule: rate pairs from the lyrics, without looking at the labels.

   Record later changes in `guidelines/CHANGELOG.md`.

### Phase 3: Song labels

6. **[HUMAN]** Each student labels all 70 songs independently: `emotion`, `situation_family`, `central_experience`, and optional `note`. Files: `data/annotations/labels_jocelyn.csv` and `data/annotations/labels_themis.csv`.
7. **[CC]** `src/validate_annotations.py` checks:
   - All 70 songs are present.
   - Every value is on the lists.
   - Each central experience belongs to the chosen family.
   - It also derives `emotion_family`.
8. **[CC]** *[addition]* Song-label agreement: percent agreement and Cohen's kappa for emotion family, emotion, situation family, and central experience. Output: `results/label_agreement.md`.
9. **[HUMAN]** Discuss disagreements and agree on one set of labels: `data/annotations/song_labels.csv`.

### Phase 4: Split and pairs

10. **[CC]** `src/splits.py` assigns 15 dev and 55 eval songs (seed 13).
    - Spread emotion families and situation families across both sets where feasible, and document any deviations.
    - No song may be in both.
    - Output: `data/splits.json`.
11. **[CC] Done 2026-12-14.** `src/pairs.py` lists every unordered pair within each split (105 dev, 1,485 eval) and assigns each a predicted type (§2.3) from `song_labels.csv`. Outputs: `data/pairs_<split>.csv` (all pairs) and `results/pair_candidates.md`, with counts per type and split, and per type with same-artist pairs removed.
12. ~~Choose target counts per type.~~ **Dropped 2026-12-14** (no draw).
13. ~~Randomly draw pairs from each type.~~ **Dropped 2026-12-14**: every pair is evaluated. Original design, for the record:
    - No song may appear in more than 3 pairs within a split.
    - Traps: same-specific-emotion candidates first, then fill from same-family candidates (§2.3).
    - If a type has fewer candidates than its target, take all of them and document it.
    - Outputs: `data/pairs_dev.csv` and `data/pairs_eval.csv` (`pair_id, song_a, song_b, predicted_type, trap_tier`).
    - Blind rating sheets in `data/annotations/`: shuffled order, songs only, no predicted type.

### Phase 5: Pair ratings (dropped 2026-12-14)

Hand pair ratings were dropped: pair scores come from the agreed labels (§2.2). Steps 14–17 are kept for the record only. `src/agreement.py --ratings` is unused.


14. **[HUMAN]** Each student rates the 10 dev pairs independently (`emotion` 0–2, `situation` 0–2, optional `note`). Compare, then clarify the guidelines. Files: `data/annotations/ratings_dev_<name>.csv`.
15. **[HUMAN]** Each student rates the 50 eval pairs independently and blind: no labels, no predicted types, no model scores. Files: `data/annotations/ratings_eval_<name>.csv`.
16. **[CC]** `src/agreement.py`, computed **before** discussion, separately for emotion and situation:
    - Percent exact agreement.
    - *[addition]* Linear-weighted Cohen's kappa (`sklearn.metrics.cohen_kappa_score(a, b, weights="linear")`).
    - Confusion tables.
    - Output: `results/agreement.md`.
17. **[HUMAN]** Discuss disagreements using the lyrics and agree on one rating per pair: `data/annotations/pair_gold_dev.csv` and `data/annotations/pair_gold_eval.csv`. Unresolved pairs are excluded from scored evaluation, and the count is reported.

### Phase 6: Methods (can start during Phase 5; models never see human data)

Every method lives in `src/methods/<name>.py`, exposes `score_pairs(songs_df, pairs_df) -> pd.Series` (symmetric, higher = more similar), uses `lyrics_input`, L2-normalizes its vectors, and scores pairs with cosine similarity.

| Method ID | Owner | Description |
|---|---|---|
| `tfidf` | Jocelyn | Lexical baseline |
| `bge_m3` | Jocelyn | `BAAI/bge-m3` dense embeddings (1,024 dimensions), no instruction |
| `qwen3_emo` | Themis | `Qwen/Qwen3-Embedding-0.6B`, last-token pooling, emotion instruction |
| `qwen3_sit` | Themis | Same model, situation instruction |

18. **[CC] Jocelyn — `tfidf`:**
    - `TfidfVectorizer(lowercase=True, stop_words=None, token_pattern=r"(?u)\b\w+\b")`. This keeps pronouns, negations, and one-letter words such as "i".
    - Fit the vocabulary and IDF on the 15 dev songs only, then transform eval songs unchanged. Out-of-vocabulary words are ignored.
    - *[addition]* Report vocabulary coverage: the share of eval-song word tokens found in the dev vocabulary.
19. **[CC] Jocelyn — `bge_m3`:** dense vectors only, encoded without any instruction.
20. **[CC] Themis — `qwen3_emo` and `qwen3_sit`:**
    - Instruction text lives in `prompts/qwen3_emotion.txt` and `prompts/qwen3_situation.txt`.
    - Emotion instruction: focus on the dominant feelings expressed in the lyrics.
    - Situation instruction: focus on what happens, the narrator's role, and the relationship's status.
    - Both songs in a pair get the same instruction (symmetric encoding).
    - Use the model card's instruction format **[VERIFY]**.
21. **[HUMAN + CC] Dev check:**
    - Run all methods on the 10 dev pairs, check scores look sensible, and finalize the instruction wording.
    - *Done 2026-12-14 (`src/tune_prompts.py`, `results/dev_tuning.md`):* 5 candidates per target in `prompts/candidates/` (original draft; short and detailed INSTRUCTOR-template wordings, Su et al. 2023 [VERIFY]; a Qwen-style paraphrase of each), written before any run. Each scored on all 105 dev pairs by Spearman with its own label-derived target. Pre-registered rule: among candidates whose song-level bootstrap difference from the best includes 0, take the fewest words. Winners adopted into `prompts/qwen3_*.txt`; freezing still to do. Report every candidate's dev score (Dodge et al. 2019 [VERIFY]); one instruction for both songs, since pairs are symmetric (INSTRUCTOR splits instructions only for asymmetric query/document tasks).
    - Then freeze: write `results/run_config.json` with model names, revisions, instruction text, TF-IDF settings, seed, split, and truncation stats.
    - No changes after this point.
22. **Stretch** (only if time allows; label clearly as extra):
    - `random`: seeded random scores, to show what chance looks like.
    - `qwen3_none`: Qwen3 with no instruction, to show whether *any* instruction changes the results.
    - `tfidf_all`: a TF-IDF variant whose vocabulary is fit on all 70 songs' lyrics (no labels used). Label it as transductive.

### Phase 7: Evaluation (Jocelyn owns the pipeline)

All metrics use the label-derived scores (§2.2) on every eval pair without an UNCLEAR song, the same pairs for every method. Pairs share songs, so every interval comes from a **song-level bootstrap**: resample songs with replacement (10,000 times, seed 13) and keep every pair between two drawn songs. Pair-level p-values assume independent pairs and are not reported.

23. **[CC]** `src/evaluate.py` → `results/summary.csv`, one row per method:
    - Spearman correlation (and p-value) between method scores and **situation** ratings: the main result.
    - Spearman correlation with **emotion** ratings, reported separately.
    - *[addition]* Pearson as a secondary number.
24. **[CC]** *[addition]* Paired bootstrap for the main comparison:
    - Resample the eval **songs** with replacement 10,000 times (seed 13) and recompute ρ(`qwen3_sit`) − ρ(`qwen3_emo`) for situation (and for emotion). Each method's own ρ also gets a song-level 95% interval in `summary.md`.
    - Report the 95% interval in `results/bootstrap.md`.
    - Resampling songs accounts for pairs sharing songs; with 52 songs the intervals are wide.
25. **[CC]** *[addition]* Same-artist check: rerun steps 23–24 excluding pairs whose songs share any artist (split collaborations on ", ").
26. **[CC]** Emotion traps → `results/traps.md`:
    - For each method and each trap category (broad, fine; §2.4), compare every trap with every true match.
    - Report the share of those comparisons where the method scores the trap lower (ties count 0.5). 0.5 = can't tell them apart; 1.0 = always ranks the trap lower.
    - Report the number of traps and true matches. If a category is empty, report it as unavailable.
27. **[CC]** RQ2 subset:
    - Count eval pairs whose songs share an emotion family (from agreed labels).
    - Report each method's Spearman with situation ratings within that subset, if it has enough pairs to be meaningful.
28. **[CC]** Figures in `results/figures/`: each method's scores grouped by situation rating (strip or box plot), and the same by emotion rating.
    - *[addition]* `python -m src.embedding_map` (eval, only after freezing): t-SNE of eval songs per embedding method, colored by situation family, marker by emotion family, plus cosine silhouette by each family (after INSTRUCTOR's Figure 7). Illustration; the silhouette table is the number to cite.

### Phase 8: Analysis and report

29. **[HUMAN]** Error analysis: for each method, read the trap pairs it scored highest and the true matches it scored lowest. Explain in your own words (paraphrase, never quote lyrics) what likely fooled it.
30. **[HUMAN]** Write the report (`reports/`) following §8. Interpret results as exploratory.

---

## 5. Analysis Notes

- **Why Spearman:** pair scores are ordered categories (0/1/2), and each method's cosine values sit on a different range. Spearman only compares order. Many pairs share few songs, so the effective sample size is the number of songs, not pairs: use the song-level intervals, not pair-level p-values.
- **Cosine scores are not comparable across methods.** Compare each method's ordering, never raw score levels between methods.
- **All pairs, not a designed sample** (since 2026-12-14). Most pairs differ in both situation and emotion; traps and true matches are a minority, so `traps.md` reports them separately.
- **Agreement before discussion is the reliability number.** Discussion produces the answer key but inflates agreement, so report the pre-discussion numbers.

---

## 6. Open Decisions [HUMAN]

| Decision | When needed |
|---|---|
| How to rate the situation of a pair when one song fits two situations | Step 5 (guidelines) |
| Target count per predicted type for the 50 eval pairs | Step 12, after seeing candidate counts |
| Whether to add a small set of triplet judgments (anchor + two candidates) for emotion traps | Before Phase 5 |
| Which stretch methods to run | After step 21 |

---

## 7. Stretch Goals and Future Work

From the archived plan (`docs/PLAN_v1_archive.md`), not part of the core study:

- More baselines: bag-of-words, GloVe, BGE-M3 with a situation prefix.
- More Qwen3 instructions: broad situation, fine situation, joint emotion + situation.
- Describe-then-embed (generate a situation description, then embed it), LLM pairwise judgments, LLM label-then-compare.
- Ranking metrics (nDCG, MRR) over all pairs, which would need labels for every pair.
- Larger song pool (also improves the TF-IDF vocabulary), more annotators, triplet-based judgments, listener-provided descriptions.

---

## 8. Report

Sections: Introduction · Related Work · Data and Annotation · Methods · Experimental Setup · Results · Error Analysis · Limitations · Future Work · Team Contributions.

**Limitations to discuss:**
- Few songs (55 eval): many pairs, but they share songs, so intervals are wide.
- Two annotators.
- Subjective lyric interpretation.
- A project-designed situation scheme (don't present it as externally validated). Candidate categories were drafted with LLM help from four emotion-framed public playlists, using model recall rather than lyrics; the thesaurus was written for fiction writers and covers some situations unevenly.
- Label-derived answer key: labels follow pre-registered rules (§2.1), so the answer key is reproducible and fixed before modeling. Each song carries one situation, so secondary themes don't count toward similarity.
- Artist overlap.
- Lyrics only.
- English only.
- Possible model familiarity with popular songs.
- A small TF-IDF vocabulary from 15 dev songs.

**References.** Mark every unchecked citation `[VERIFY]`.
- From the MP Proposal: Janata et al. (2007); Hu & Downie (2010); Akella & Moh (2019); Subbiah et al. (2026, ToMStories); John et al. (2019); Chen et al. (2024, BGE-M3); Zhang et al. (2025, Qwen3 Embedding).
- Candidates from the literature search:
  - LyricSIM (2023), human similarity ratings for lyric pairs.
  - Shen et al. (2023), EmpathicStories: separate event/emotion ratings for story pairs; low chance-corrected agreement.
- Instruction tuning on dev (Methods / Experimental Setup):
  - Su et al. (2023, ACL Findings), INSTRUCTOR: one embedder steered by task instructions; template "Represent the (domain) (text type) for (task objective)"; more detailed instructions help; wording sensitivity measured with paraphrases; largest gains on unseen domains. Motivation only: it tests INSTRUCTOR, not Qwen3.
  - Perez, Kiela & Cho (2021), true few-shot prompt selection [VERIFY]; Dodge et al. (2019), Show Your Work [VERIFY]; Sclar et al. (2024) prompt-format sensitivity [VERIFY]; Weller et al. (2024), FollowIR, embedders often ignore instructions [VERIFY].

**Response to proposal feedback** (update before submission to match what was actually done):

| Feedback | Response |
|---|---|
| Why situation? | Motivated by autobiographical memory and personal relevance (Janata et al.) |
| Creative language / content–style disentanglement | Related work on separating content from style (John et al. 2019) |
| Define what counts as the same situation | Situation families with perspective-specific central experiences; 0/1/2 situation scale |
| Address partial matches | Situation 1 = same family, different central experience; emotion rated separately |
| Training split unnecessary | Dev/eval only (15/55 songs), no training |
| Prompting is noisy | No LLM prompting in the core study; instructions fixed on dev before eval. An LLM only helped draft candidate situation categories from external playlists; all labels and ratings are human |
| Try retrieval embedders with situation instructions | BGE-M3 baseline; Qwen3 with emotion vs. situation instructions |
| Get data early | Fixed 70-song playlist; lyrics collected manually |
| Compare manual pair judgments with model outputs | Changed: pair scores derived from both students' agreed song labels for all within-split pairs (hand pair ratings dropped 2026-12-14) |
| Use two students | Song labels agreed by both; methods split by owner |

---

## 9. Repository Layout

```text
data/
  song_pool.csv            70 songs (students' file)
  playlist_inventory.csv
  lyrics/                  gitignored
  songs.csv                gitignored
  splits.json
  pairs_dev.csv, pairs_eval.csv
  annotations/             all human data: song_labels (agreed), labels_* if any
guidelines/                annotation_guidelines.md, CHANGELOG.md
prompts/                   qwen3_emotion.txt, qwen3_situation.txt
src/
  data.py, splits.py, validate_annotations.py, agreement.py, pairs.py, evaluate.py
  methods/ tfidf.py, bge_m3.py, qwen3emb.py (+ stretch methods)
results/                   summary.csv, scores/, figures/, *.md, run_config.json
reports/                   report drafts
docs/PLAN_v1_archive.md    previous plan
tests/
```

**Commands**

```bash
pip install -r requirements.txt
python -m src.data                      # clean lyrics -> data/songs.csv
python -m src.length_check              # token counts + lyrics_input (step 3)
python -m src.run_methods --embed-only  # cache bge_m3 / qwen3 embeddings for all songs
python -m src.import_form responses.csv # Google Form export -> labels_<name>.csv
python -m src.validate_annotations      # check song-label files
python -m src.agreement --labels        # song-label agreement
python -m src.splits                    # data/splits.json
python -m src.pairs                     # candidate counts + pair draw (eval needs data/pair_targets.json)
python -m src.run_methods               # score drawn pairs -> results/scores/
python -m src.evaluate --methods tfidf bge_m3 qwen3_emo qwen3_sit --split dev   # dev check
python -m src.run_methods --freeze      # write results/run_config.json (after dev check)
python -m src.evaluate --methods tfidf bge_m3 qwen3_emo qwen3_sit
pytest
```

**Dependencies:** `requirements.txt` (pandas, numpy, scikit-learn, scipy, sentence-transformers, transformers, torch, accelerate, matplotlib, tqdm). Note any additions and why in `PROGRESS.md`. `gensim` is only needed for the GloVe stretch method.

**Compute:** Qwen3-Embedding-0.6B and BGE-M3 should run on CPU for 70 songs. If a model fails, log it and continue with the others.

**Smoke test:** before human data exists, test the pipeline with clearly fake labels and ratings stored in `tests/fixtures/`. Never report their metrics.

**Required unit tests**
- Pair scores are symmetric.
- No song appears in both dev and eval; pairs stay within a split.
- Predicted-type assignment on hand-made label cases, including pairs that fit no type.
- Label-derived pair scores (including UNCLEAR exclusion) and the song-level bootstrap are reproducible with seed 13.
- Annotation validation rejects unknown values and experiences that don't belong to the chosen family.
- Agreement and weighted kappa on a small known example.
- TF-IDF keeps "i", "not", and pronouns.
- Trap metric on toy data, including ties and empty categories (reported as unavailable).
- Same-artist detection handles collaborations ("Ariana Grande, Big Sean").
