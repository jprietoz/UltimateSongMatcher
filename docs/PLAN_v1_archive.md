# PLAN.md — Beyond Mood: Fine-Grained Emotional and Situational Matching in Song Lyrics

> **For Claude Code:** This file is the source of truth for the project. Read it in full before writing code. Work phase by phase. Tasks tagged **[HUMAN]** must be completed by the students. Never fabricate human annotations, pair judgments, agreement scores, or experimental results. Tasks tagged **[CC]** are implementation tasks. After each phase, document completed work, failures, and substitutions in `PROGRESS.md`.

**Team:** Jocelyn Prieto (jap2333), Themis Cabrera (tjc2193)

**Deadline:** Approximately 24 hours from the original planning session.

**Required:** Revised plan, taxonomy, human annotations, runnable pipeline, and draft report with feedback-response table.

**Extra credit:** Preliminary experimental results.

---

## 0. Ground Rules

1. **Never commit lyrics.** Add `data/lyrics/`, `data/songs.csv`, caches, and any files containing copyrighted lyric text to `.gitignore`. Only share song IDs, artist names, titles, human annotations, original paraphrases, and aggregate results, subject to dataset terms.
2. **Never generate or invent gold annotations.** Gold labels and direct pair judgments must come from independent student annotations of the lyrics. LLM predictions must remain separate.
3. Set random seeds (`random`, `numpy`, `torch` = 13). Use deterministic decoding where possible.
4. Record model names, revisions, preprocessing settings, prompt versions, and split information in `results/run_config.json`.
5. Every experiment writes per-pair scores to `results/scores/<method>.csv` and aggregate metrics to `results/summary.csv`.
6. Prefer CPU-friendly methods first. Use GPU resources for LLM experiments where available.
7. If a method cannot run, document the failure and substitute a reasonable alternative where possible.
8. Do not force experimental results to support the hypotheses.
9. Preliminary interpretations of songs in this plan are sampling suggestions, not ground-truth annotations.

---

## 1. Research Question

### 1.1 Primary Research Question

Can NLP methods distinguish songs that express similar emotions but describe different fine-grained personal and interpersonal experiences, and identify songs that share both underlying situational context and emotional conflict?

### 1.2 Secondary Research Questions

- Does incorporating relationship dynamics and situational context improve song similarity judgments compared with emotion-based representations alone?
- Can instruction-based embedding models distinguish different experiences within the same broad situation?
- Does generating an explicit description of a song's situation before embedding improve retrieval?
- Which NLP methods are most susceptible to confusing emotional similarity with situational similarity?

### 1.3 Motivation

Traditional emotion-based music recommendation approaches may identify songs that express similar emotions without distinguishing the underlying experiences that produce those emotions.

For example, two songs may express heartbreak and longing. However, one may describe continued attachment to someone who mistreats the narrator, while another may describe mourning a mutually loving relationship that has ended.

Although both songs express sadness, they represent distinct personal experiences.

Listeners may connect with music through personal relevance and autobiographical memory, rather than mood alone. Juslin and Västfjäll (2008) identify episodic memory as a mechanism through which music produces emotional responses. Janata et al. (2007) demonstrate that music can evoke specific autobiographical memories.

These findings motivate investigating whether NLP models can identify similarities in the circumstances described by song lyrics.

The project focuses primarily on romantic and interpersonal experiences because this provides a controlled thematic domain in which fine-grained situational distinctions can be investigated.

### 1.4 Motivating Example

Consider the following illustrative interpretations:

**Evergreen — Omar Apollo**

A narrator continues to love someone despite recognizing that their affection is not reciprocated equally and that the relationship has caused emotional harm.

**less — Olivia Rodrigo**

A narrator experiences painful attachment and difficulty accepting romantic separation.

**Someone Like You — Adele**

A narrator mourns a past relationship while confronting the reality that a former partner has moved on.

**bye — Ariana Grande**

A narrator moves toward separation and independence after relationship difficulties.

These songs may share romantic loss, sadness, longing, or attachment. However, the specific circumstances, relationship dynamics, emotional conflicts, and stages of resolution differ.

The objective is to investigate whether NLP models recognize these distinctions.

These interpretations must be independently verified through human annotation and must not be treated as predetermined gold labels.

### 1.5 Scope and Limitations

The project investigates lyric-to-lyric similarity rather than building a fully validated personalized music recommendation system.

The following factors are outside the scope:

- Audio features, including tempo, instrumentation, and timbre.
- Musical genre.
- Artist familiarity.
- Release period.
- Individual listening history.
- Personal circumstances of listeners.
- Non-English lyrics.

These factors are excluded from the analysis rather than experimentally held constant.

### 1.6 Hypotheses

**H1:** Situation-instructed embeddings will outperform emotion-focused embeddings on fine-grained situation retrieval.

**H2:** Embedding explicit situational descriptions will improve retrieval relative to embedding raw song lyrics.

**H3:** Situation-aware models will be less susceptible to incorrectly matching songs that share emotions but describe different interpersonal experiences.

**H4:** Generic semantic similarity methods will perform better at distinguishing broad situation families than fine-grained experiences within the same family.

---

## 2. Definition of a Match

### 2.1 Hierarchical Situation Taxonomy

The taxonomy contains broad situation families and fine-grained situation categories.

Broad families identify the general interpersonal domain. Fine-grained categories identify the specific experience.

The taxonomy below is a candidate starting point. Students must assess category coverage during the pilot and merge or clarify categories where necessary before freezing the annotation guidelines.

| Family | Code | Fine-Grained Situation |
|---|---|---|
| AFFECTION | CRUSH | Developing romantic attraction, infatuation, or a crush |
| AFFECTION | MUTUAL | Experiencing mutually reciprocated affection, intimacy, or commitment |
| UNCERTAINTY | UNCERTAIN | Experiencing uncertainty about whether romantic feelings are reciprocated, including mixed signals and fear of disclosure |
| UNCERTAINTY | UNRETURNED | Loving or desiring someone who does not reciprocate those feelings |
| UNEQUAL | UNDERVALUED | Receiving less affection, attention, or investment than desired, including being someone's second choice |
| UNEQUAL | PAINFUL_ATTACH | Remaining emotionally attached despite recognizing mistreatment, emotional harm, or damaging relationship dynamics |
| CONFLICT | DETERIORATION | Experiencing relationship deterioration, recurring conflict, fading connection, or incompatibility |
| CONFLICT | BETRAYAL | Experiencing dishonesty, infidelity, manipulation, or a breach of trust |
| LOSS | PAST_LONGING | Missing a former partner, ended relationship, or unrealized shared future |
| LOSS | REGRET | Regretting one's own actions or contribution to romantic loss |
| RECOVERY | LET_GO | Choosing separation, accepting loss, reclaiming independence, or attempting emotional detachment |
| SELF | INSECURITY | Struggling with romantic self-worth, inadequacy, comparison, or feeling unlovable |
| OTHER | OTHER | Situation outside the taxonomy or insufficient evidence to confidently classify |

### 2.2 Optional Additional Situation

If sufficient examples are identified during the pilot, introduce:

`LOSS_NONBLAME`: Experiencing separation or romantic loss despite continued mutual affection, without mistreatment or betrayal being the central cause.

Examples may include separation caused by timing, distance, incompatibility, or circumstances outside either person's control.

Retain this category only if the dataset contains enough independently supported examples. Otherwise, represent these circumstances using additional attributes.

### 2.3 Important Category Boundaries

**UNDERVALUED vs. PAINFUL_ATTACH**

UNDERVALUED refers primarily to unequal affection or investment.

PAINFUL_ATTACH requires both continued emotional attachment and recognition of emotional harm or damaging relationship dynamics.

**UNRETURNED vs. UNDERVALUED**

UNRETURNED involves affection that is not reciprocated.

UNDERVALUED involves a relationship or connection in which affection or effort is unequal, conditional, or insufficient.

**PAINFUL_ATTACH vs. PAST_LONGING**

PAINFUL_ATTACH emphasizes continued attachment despite harm.

PAST_LONGING emphasizes missing a former relationship without emotional mistreatment necessarily being central.

**PAINFUL_ATTACH vs. LET_GO**

PAINFUL_ATTACH emphasizes remaining emotionally attached.

LET_GO emphasizes active movement toward separation, acceptance, or independence.

**DETERIORATION vs. BETRAYAL**

DETERIORATION concerns declining relationship quality or incompatibility.

BETRAYAL requires a central breach of trust or dishonesty.

**INSECURITY vs. UNDERVALUED**

INSECURITY emphasizes the narrator's internal struggles with self-worth.

UNDERVALUED emphasizes the partner's unequal treatment or investment.

### 2.4 Situational Attributes

Each song receives additional attributes that capture differences within the same fine-grained situation.

#### Narrator Role

`role`

- `affected`: Narrator experiences the consequences of another person's actions.
- `initiator`: Narrator initiates the relevant action, separation, or conflict.
- `mutual`: Both parties contribute to the central situation.
- `observer`: Narrator describes another person's experience.
- `mixed`: Multiple perspectives or roles.
- `unknown`: Insufficient evidence.
- `na`: Not applicable.

#### Time Stance

`stance`

- `anticipating`
- `ongoing`
- `aftermath`
- `mixed`
- `unknown`

#### Reciprocation

`reciprocation`

- `mutual`
- `unequal`
- `unreturned`
- `uncertain`
- `changed`
- `unknown`
- `na`

#### Emotional Resolution

`resolution`

- `unresolved`
- `attempting_repair`
- `detaching`
- `accepted`
- `unknown`
- `na`

#### Emotional Target

`target`

- `partner`
- `ex`
- `crush`
- `self`
- `other`
- `unknown`

### 2.5 Circumstance Tags

Annotate up to three circumstance tags per song.

Tags identify the specific conditions producing the narrator's emotional experience.

- `mistreatment`
- `unequal_effort`
- `fading_affection`
- `second_choice`
- `rejection`
- `mixed_signals`
- `fear_of_disclosure`
- `betrayal`
- `incompatibility`
- `distance_timing`
- `ex_moved_on`
- `self_blame`
- `self_comparison`
- `continued_attachment`
- `chosen_separation`
- `mutual_affection`

Additional tags may be introduced during pilot annotation if necessary. Freeze the final vocabulary before test evaluation.

Do not assign tags unless supported by the lyrics.

### 2.6 Emotional Conflict

Emotional conflict describes competing emotions, desires, or motivations within the narrator's experience.

| Code | Description |
|---|---|
| `love_vs_self_respect` | Loving someone while recognizing that one deserves better |
| `attachment_vs_independence` | Wanting someone while wanting freedom from the relationship |
| `hope_vs_acceptance` | Hoping circumstances improve while recognizing that they may not |
| `intimacy_vs_fear` | Desiring emotional closeness while fearing vulnerability |
| `love_vs_resentment` | Caring about someone while resenting their actions |
| `nostalgia_vs_acceptance` | Missing the past while acknowledging that it is over |
| `desire_vs_guilt` | Experiencing desires that conflict with personal commitments or values |
| `other` | Another identifiable emotional conflict |
| `none` | No central emotional conflict |
| `unknown` | Insufficient evidence |

Emotional conflict is not synonymous with having multiple emotions.

For example, sadness and love may coexist in a song. However, continued love may also be the reason the narrator struggles to leave an emotionally damaging relationship. The latter constitutes an emotional conflict.

### 2.7 Emotion Taxonomy

Retain seven primary broad emotion categories for compatibility with the original proposal and baseline experiments.

- `joy`
- `sadness`
- `anger`
- `fear_anxiety`
- `tenderness`
- `confidence_hope`
- `bittersweet`

Additionally, annotate up to three fine-grained emotions.

| Broad Family | Potential Fine-Grained Emotions |
|---|---|
| Sadness | heartbreak, grief, loneliness, regret, disappointment, rejection_hurt |
| Anger | resentment, frustration, jealousy_envy |
| Fear and Anxiety | shame, self_doubt, apprehension, abandonment_fear, vulnerability |
| Tenderness | adoration, infatuation, devotion |
| Joy | contentment, euphoria, relief, gratitude |
| Confidence and Hope | empowerment, optimism |
| Bittersweet or Mixed | yearning, nostalgia, ambivalence, emotional_exhaustion |

Fine-grained emotions may overlap broad families. The table is a guide rather than a universally valid psychological hierarchy.

Annotate the emotion expressed by the narrator, not the perceived musical mood.

### 2.8 Human-Written Situational Summary

Each annotator writes a one- or two-sentence original description answering:

1. What is the narrator experiencing?
2. What circumstances are producing their emotions?
3. What relationship dynamic is present?
4. What emotional conflict or resolution is central?

Illustrative example:

> The narrator continues to love someone despite recognizing that their affection is not reciprocated equally and that the relationship has damaged their self-worth.

Do not quote lyrics or introduce facts about the artist's personal life that are not supported by the song.

These human summaries are part of the annotation record. They must not be supplied as inputs to the primary lyrics-only models.

### 2.9 Situation Match Grades

Expand the original 0–2 situation scale to a 0–3 scale.

| Grade | Definition |
|---|---|
| 0 | Different broad situational families |
| 1 | Same broad situational family, but different fine-grained experiences |
| 2 | Same or overlapping fine-grained situation, with differences or uncertainty in circumstances, perspective, or stage |
| 3 | Same fine-grained experience with compatible circumstances, perspective, relationship dynamics, and emotional resolution |

Example:

A pair of songs about continued attachment despite emotional mistreatment may receive a higher grade than a pair in which one describes mistreatment and another describes uncomplicated post-breakup longing.

### 2.10 Automatically Derived Pair Labels

Use independently annotated song-level labels to construct pair-level proxy judgments.

Define:

- `same_primary_leaf`: Same non-OTHER primary fine-grained situation.
- `secondary_leaf_overlap`: Overlap between primary and secondary fine-grained situations.
- `same_primary_family`: Same broad situation family.
- `shared_tag`: At least one shared circumstance tag.
- `matching_known_attributes`: Number of matching known values across role, stance, reciprocation, and resolution.
- `conflicting_known_attributes`: Number of incompatible known values across these attributes.

Unknown, mixed, and not-applicable values do not count as known agreement.

Conceptual pseudocode:

```python
if (
    same_primary_leaf
    and shared_tag
    and matching_known_attributes >= 2
    and conflicting_known_attributes == 0
):
    situation_grade = 3

elif same_primary_leaf or secondary_leaf_overlap:
    situation_grade = 2

elif same_primary_family:
    situation_grade = 1

else:
    situation_grade = 0
```

Exclude unresolved OTHER or unknown primary situations from primary evaluation and report the resulting coverage.

Calculate emotion similarity separately:

```python
emotion_match = int(
    primary_emotion_A == primary_emotion_B
)
```

Combined relevance:

```python
if situation_grade == 0:
    relevance = 0
else:
    relevance = situation_grade + emotion_match
```

Thus, relevance ranges from 0–4.

Binary evaluation targets:

```python
match_strict = (
    situation_grade == 3
    and emotion_match == 1
)

match_lenient = (
    situation_grade >= 2
    and emotion_match == 1
)

situation_match = (
    situation_grade >= 2
)
```

Calculate fine-grained emotion overlap separately using Jaccard similarity.

```python
fine_emotion_similarity = (
    len(emotions_A & emotions_B)
    / len(emotions_A | emotions_B)
)
```

If both fine-grained emotion sets are empty, mark the similarity undefined.

Report emotional conflict agreement separately.

Do not incorporate emotional conflict directly into the situation-only grade, because the experiment investigates whether situational representations can be distinguished from affective representations.

Automatically derived pair labels are proxy relevance judgments, not independently validated human similarity judgments.

---

## 3. Data

### 3.1 Dataset Scope

Use the students' curated Spotify playlist as the primary song pool.

Playlist:

https://open.spotify.com/playlist/5ryhoCen8tDEXaBhYj7DdF

The playlist contains 63 tracks and 62 unique songs. Second Best by Laufey appears twice.

Remove the duplicate.

Target dataset:

- 60–70 unique songs.
- Approximately 8–12 sufficiently represented fine-grained situations.
- Approximately 5–7 broad situation families.
- Preferably at least 4–5 songs per retained fine-grained category.
- Multiple emotions within the same situation.
- Similar emotions across different situations.
- Contrasting narrator perspectives and stages.
- Sufficient lyric availability.

Minimum acceptable dataset for the initial submission: 50 usable unique songs.

The exact distribution must be verified through human annotation.

### 3.2 Original Playlist Inventory

| ID | Title | Artist(s) |
|---|---|---|
| s001 | begged | Olivia Rodrigo |
| s002 | less | Olivia Rodrigo |
| s003 | what's wrong with me | Olivia Rodrigo, Robert Smith |
| s004 | Evergreen (You Didn't Deserve Me At All) | Omar Apollo |
| s005 | cigarette smoke | Olivia Rodrigo |
| s006 | the feeling | Steve Lacy |
| s007 | the cure | Olivia Rodrigo |
| s008 | lacy | Olivia Rodrigo |
| s009 | Back To Me | The Marías |
| s010 | expectations | Olivia Rodrigo |
| s011 | Original | Malcolm Todd |
| s012 | UNDERSTAND | keshi |
| s013 | Always | Daniel Caesar |
| s014 | Let You Break My Heart Again | Laufey, Philharmonia Orchestra |
| s015 | Second Best | Laufey |
| s016 | Promise | Laufey |
| s017 | the way things go | beabadoobee |
| s018 | Melting | Kali Uchis |
| s019 | Glue Song (feat. Clairo) | beabadoobee, Clairo |
| s020 | Just To Keep You Satisfied | Marvin Gaye |
| s021 | Right Here | Justin Bieber, Drake |
| s022 | Risk It All | Bruno Mars |
| s023 | butterflies. | Brent Faiyaz |
| s024 | Soft Spot | keshi |
| s025 | I Don't Fuck With You | Big Sean, E-40 |
| s026 | Walk to Class | Malcolm Todd |
| s027 | In A Good Way | Faye Webster |
| s028 | Must Be Love | Laufey |
| s029 | Die With A Smile | Lady Gaga, Bruno Mars |
| s030 | Dreamer | Laufey |
| s031 | everytime | Ariana Grande |
| s032 | Best Mistake | Ariana Grande, Big Sean |
| s033 | Baby I | Ariana Grande |
| s034 | Right There | Ariana Grande, Big Sean |
| s035 | Let Me Go | Daniel Caesar |
| s036 | No.1 (feat. Tems) | Tyla, Tems |
| s037 | eternal sunshine | Ariana Grande |
| s038 | bye | Ariana Grande |
| s039 | we can't be friends (wait for your love) | Ariana Grande |
| s040 | don't wanna break up again | Ariana Grande |
| s041 | intro (end of the world) | Ariana Grande |
| s042 | Loose | Daniel Caesar |
| s043 | Mr. Incorrect | Malcolm Todd |
| s044 | Fragile | Laufey |
| s045 | CHIHIRO | Billie Eilish |
| s046 | Normal Girl | SZA |
| s047 | Drew Barrymore | SZA |
| s048 | Open Arms (just SZA) | SZA |
| s049 | Thinkin Bout You | Frank Ocean |
| s050 | 4EVER | Clairo |
| s051 | Get You (feat. Kali Uchis) | Daniel Caesar, Kali Uchis |
| s052 | Best Part (feat. H.E.R.) | Daniel Caesar, H.E.R. |
| s053 | Done for Me (feat. Kehlani) | Charlie Puth, Kehlani |
| s054 | Been Like This | Doja Cat |
| s055 | Love Drought | Beyoncé |
| s056 | ILYSMIH | Kali Uchis |
| s057 | i hope she loves me back | boy pablo |
| s058 | Bags | Clairo |
| s059 | Give You the World | Steve Lacy |
| s060 | Do You Like Me? | Daniel Caesar |
| s061 | needy | Ariana Grande |
| s062 | Infrunami | Steve Lacy |

### 3.3 Recommended Supplemental Songs

The original playlist contains substantial representation of romantic uncertainty, unequal attachment, romantic affection, and heartbreak.

The following additions are intended to strengthen potentially underrepresented perspectives and situations.

| ID | Title | Artist | Potential Contribution |
|---|---|---|---|
| s063 | I Can't Make You Love Me | Bonnie Raitt | Recognizing unreciprocated affection |
| s064 | Someone Like You | Adele | Mourning a past relationship after an ex moves on |
| s065 | happiness | Taylor Swift | Grieving a relationship while acknowledging its positive and negative aspects |
| s066 | All I Ask | Adele | Anticipating separation while remaining emotionally attached |
| s067 | Back to December | Taylor Swift | Regretting one's own contribution to romantic loss |
| s068 | Sorry | Halsey | Inability to reciprocate another person's affection |
| s069 | Take a Bow | Rihanna | Recognizing dishonesty and rejecting reconciliation |
| s070 | New Rules | Dua Lipa | Attempting to break a cycle of continued attachment |

These interpretations are preliminary sampling hypotheses, not gold annotations.

### 3.4 Optional Supplemental Songs

Use the following if initial screening reveals underrepresented categories or insufficient examples.

| Title | Artist | Potential Contribution |
|---|---|---|
| Without Me | Halsey | Unequal investment and resentment |
| Love on the Brain | Rihanna | Continued attachment despite harmful dynamics |
| enough for you | Olivia Rodrigo | Changing oneself to earn affection |
| logical | Olivia Rodrigo | Emotional manipulation |
| Dancing On My Own | Robyn | Watching someone choose another person |
| Somebody That I Used to Know | Gotye, Kimbra | Opposing perspectives on a breakup |
| Too Good at Goodbyes | Sam Smith | Defensive detachment and emotional self-protection |
| Slow Dancing in a Burning Room | John Mayer | Relationship deterioration and incompatibility |
| The Night We Met | Lord Huron | Longing for the past and romantic regret |
| Go Your Own Way | Fleetwood Mac | Separation and conflicting romantic desires |

Prefer supplemental songs from artists not already heavily represented in the dataset.

If the TA requires generalization beyond romantic situations, construct a separate optional contrast set containing songs about grief, homesickness, or other non-romantic experiences. Do not present this small contrast set as a comprehensive general-life benchmark.

### 3.5 Song Pool Requirements

**[HUMAN]**

Review the playlist and supplemental songs. Confirm:

1. The lyrics are accessible.
2. The songs fit the research scope.
3. Multiple songs represent each retained fine-grained situation.
4. The dataset contains difficult contrastive examples.
5. No duplicates remain.

**[CC]**

Create `data/playlist_inventory.csv` and `data/song_pool.csv`.

Columns:

```csv
song_id,artist,title,source,intended_situation,intended_emotion,edge_case_note
```

The intended columns are optional sampling metadata. Never copy them into the gold annotation file.

### 3.6 Lyrics Acquisition

Primary source: DALI (Meseguer-Brocal et al., 2018), if available and suitable.

**[CC]**

Create `scripts/load_dali.py` to:

- Normalize artist names and song titles.
- Match songs against available metadata.
- Extract lyric text.
- Save lyrics locally to `data/lyrics/<song_id>.txt`.
- Report missing songs.

**[HUMAN]**

If DALI coverage is insufficient, obtain lyrics manually through accessible sources, respecting applicable terms and permissions.

Record lyric sources.

Do not commit or publicly distribute lyrics.

Time-box acquisition. If 50 songs are available and further acquisition is taking too long, proceed with the available dataset.

### 3.7 Preprocessing

**[CC]**

Implement `src/data.py`.

Create:

- `lyrics_full`: Cleaned full lyrics.
- `lyrics_dedup`: Remove repeated identical lines while preserving first occurrence order.
- `lyrics_llm`: Model-compatible version with documented truncation.

Remove:

- Section markers.
- Non-lyric credits.
- Empty lines.
- Formatting artifacts.

Do not remove negation words or other meaningful linguistic information from contextual model inputs.

Use `lyrics_dedup` as the default representation.

Where computationally feasible, compare `lyrics_full` against `lyrics_dedup` as an ablation.

Record truncation statistics. Truncating lyrics can remove important changes in perspective or emotional resolution near the end of a song.

Output:

```csv
song_id,artist,title,lyrics_full,lyrics_dedup,lyrics_llm,n_words
```

Save as `data/songs.csv`, which must be gitignored.

### 3.8 Development and Test Splits

No training split is necessary because the project evaluates pretrained models.

- Development: approximately 20% of songs.
- Test: approximately 80% of songs.

Development is used for:

1. Selecting classification thresholds.
2. Selecting few-shot examples.
3. Checking prompt functionality.
4. Finalizing match-rule parameters before test evaluation.

Test is used for final reported results.

Split by song, not pair.

No song may appear in both development and test.

Where feasible, stratify by intended situation or broad situation family. Document any deviations caused by sparse categories.

Use seed 13.

Generate pairs only within each split.

**[CC]**

Implement `src/splits.py`.

Output `data/splits.json`.

### 3.9 Artist Bias

The playlist contains multiple songs from several artists, particularly Ariana Grande, Olivia Rodrigo, Daniel Caesar, and Laufey.

Models may exploit similarities in an artist's lyrical vocabulary rather than the underlying situation.

Report:

- Number of unique artists.
- Songs per artist.
- Proportion of same-artist pairs.
- Main retrieval metrics with all candidates.
- Cross-artist retrieval metrics excluding candidates that share an artist with the query.

Keep collaboration handling consistent when identifying shared artists.

If feasible, add an artist-disjoint sensitivity analysis. Do not sacrifice essential category coverage to force an artist-disjoint split.

---

## 4. Human Annotation

### 4.1 Annotation Files

**[CC]**

Create:

- `guidelines/annotation_guidelines.md`
- `guidelines/CHANGELOG.md`
- `data/annotations/template.csv`
- `src/validate_annotations.py`

Annotation columns:

```csv
song_id,artist,title,situation_family,situation_primary,situation_secondary,role,stance,reciprocation,resolution,target,circumstance_tags,emotion_primary,emotions_secondary,emotional_conflict,situation_summary,confidence,notes
```

Use semicolon-separated values for multiple tags and secondary emotions.

Confidence:

- `1`: Low confidence or substantial ambiguity.
- `2`: Reasonably confident.
- `3`: Strongly supported interpretation.

### 4.2 Annotation Guidelines

**[HUMAN]**

1. Annotate the narrator's experience, not the artist's biography.
2. Read the complete lyrics before assigning labels.
3. Identify the main situation rather than relying on an isolated lyric.
4. Consider both recurring themes and changes in perspective across the song.
5. Assign a secondary situation only when supported by substantial evidence.
6. Distinguish an external circumstance from the emotion it produces.
7. Distinguish the narrator's relationship dynamics from their emotional reaction.
8. Do not assume that every sad relationship song involves mistreatment.
9. Do not assume that every song about an ex involves continued attachment.
10. Do not infer emotional conflict merely from the presence of multiple emotions.
11. When multiple interpretations are reasonable, lower confidence and record the ambiguity.
12. Write original situational summaries rather than quoting lyrics.
13. Do not consult LLM-generated labels or model predictions before annotation.
14. Use the OTHER category when a song does not fit the taxonomy.

### 4.3 Illustrative Annotation Structure

For a song describing continued love despite emotional harm, the annotation structure could contain:

```text
Situation family: UNEQUAL
Primary situation: PAINFUL_ATTACH
Secondary situation: UNDERVALUED
Role: affected
Stance: ongoing
Reciprocation: unequal
Resolution: unresolved
Target: partner
Circumstance tags:
  mistreatment
  unequal_effort
  continued_attachment
Primary emotion: sadness
Secondary emotions:
  yearning
  rejection_hurt
  self_doubt
Emotional conflict:
  love_vs_self_respect
```

This is a hypothetical annotation example. It must not be automatically assigned to a specific song.

### 4.4 Pilot Annotation

**[HUMAN]**

Both students independently annotate the same 20 songs.

Select songs covering:

- Different broad situation families.
- Difficult boundaries between fine-grained situations.
- Multiple emotional categories.
- Contrasting relationship dynamics.
- Ambiguous examples.

Annotators must not discuss individual labels until both complete their pilot annotations.

Files:

- `data/annotations/annotator_A.csv`
- `data/annotations/annotator_B.csv`

### 4.5 Inter-Annotator Agreement

**[CC]**

Implement `src/agreement.py`.

Report:

- Cohen's kappa for broad situation family.
- Cohen's kappa for fine-grained primary situation.
- Cohen's kappa for primary emotion.
- Cohen's kappa for role, stance, reciprocation, and resolution.
- Cohen's kappa for emotional conflict where sufficient support exists.
- Percent agreement.
- Mean Jaccard similarity for multi-label circumstance tags.
- Mean Jaccard similarity for secondary emotions.
- Confusion matrices for situation disagreements.
- Weighted kappa for derived 0–3 situation grades.

Output `results/agreement.md`.

**[HUMAN]**

Discuss disagreements.

Revise ambiguous definitions.

Merge categories with insufficient support where appropriate.

Document all guideline changes in `guidelines/CHANGELOG.md`.

Reannotate affected pilot songs under the final rules when necessary.

Report initial agreement separately from any post-revision agreement.

### 4.6 Remaining Annotation

Both students should independently annotate all remaining songs if time allows.

If not:

- Divide remaining songs between students.
- Adjudicate uncertain annotations.
- Clearly report that agreement estimates come from the double-annotated subset.

Create:

```text
data/annotations/gold.csv
```

Never substitute model-generated labels for incomplete human annotations.

### 4.7 Pair Generation

**[CC]**

Implement `src/pairs.py`.

Generate all unordered, nonduplicate song pairs within each split.

Store:

```csv
song_a,song_b,situation_grade,emotion_match,fine_emotion_similarity,conflict_match,relevance,match_strict,match_lenient,situation_match,pair_type
```

Output:

- `data/pairs_dev.csv`
- `data/pairs_test.csv`

Report:

- Number of pairs per grade.
- Number of strict and lenient matches.
- Number of pairs by diagnostic type.
- Category coverage.
- Queries without relevant candidates.
- Number of excluded pairs.

If strict positives are sparse, particularly fewer than approximately 30, prioritize lenient matching, ranking metrics, and descriptive results.

Document class imbalance and uncertainty.

---

## 5. NLP Methods

All primary methods receive song lyrics rather than human-written summaries or gold annotations.

Every method should produce a symmetric similarity score for a song pair.

Code structure:

```text
src/methods/<method>.py
```

Standard interface:

```python
score_pairs(songs_df, pairs_df) -> pd.Series
```

### 5.1 Tier 1: Lexical and Embedding Baselines

| Method ID | Method | Description |
|---|---|---|
| `random` | Random similarity | Seeded random scores |
| `always_no` | Non-match baseline | Always predicts no match |
| `bow` | Bag-of-words | Raw count-vector cosine similarity |
| `tfidf` | TF-IDF | TF-IDF cosine similarity |
| `glove` | GloVe | Mean pretrained word embeddings |
| `bge_m3` | BGE-M3 | Generic contextual lyric embeddings |
| `bge_m3_sit` | BGE-M3 with prefix | Tests whether a simple situation-oriented prefix helps |
| `qwen3emb_none` | Qwen3 Embedding | Generic embedding without instruction |
| `qwen3emb_emo` | Emotion instruction | Embeddings focused on expressed emotion |
| `qwen3emb_broad` | Broad situation instruction | Embeddings focused on the general event |
| `qwen3emb_fine` | Fine-grained situation instruction | Embeddings focused on specific circumstances and relationship dynamics |
| `qwen3emb_joint` | Joint emotion and situation instruction | Embeddings focused on the complete emotional experience |

### 5.2 Lexical Methods

TF-IDF configuration:

```python
TfidfVectorizer(
    lowercase=True,
    stop_words="english",
    sublinear_tf=True,
    min_df=1
)
```

For the primary inductive protocol, fit vocabulary and IDF on development lyrics and transform test lyrics.

If fitting TF-IDF on the complete retrieval corpus is used as a secondary transductive protocol, label it explicitly.

Use cosine similarity.

For GloVe:

```python
gensim.downloader.load(
    "glove-wiki-gigaword-100"
)
```

Tokenize lyrics, remove out-of-vocabulary tokens, and average word embeddings.

Consider a stopword-retaining variant because pronouns and negation can convey interpersonal relationships.

### 5.3 Embedding Models

BGE-M3:

```python
SentenceTransformer("BAAI/bge-m3")
```

Qwen3 Embedding:

```python
SentenceTransformer(
    "Qwen/Qwen3-Embedding-0.6B"
)
```

Verify compatible package versions and model-specific input formatting.

Normalize embeddings where appropriate.

Use cosine similarity between song representations.

Because Qwen3 Embedding instructions are generally designed for query encoding, explicitly document the chosen symmetric song-to-song encoding protocol. Apply it consistently across conditions.

### 5.4 Embedding Instructions

#### Emotion-Focused

```text
Represent the emotions expressed by the narrator
of these song lyrics. Focus on what the narrator
feels rather than the circumstances producing
those emotions.
```

#### Broad Situation-Focused

```text
Represent the general real-life situation or
event described by the narrator of these song
lyrics. Focus on what is happening rather than
the narrator's emotional mood.
```

#### Fine-Grained Situation-Focused

```text
Represent the specific personal or interpersonal
experience described in these song lyrics.

Focus on the circumstances producing the
narrator's emotional experience, the relationship
dynamics, the narrator's perspective, the degree
of reciprocation, and the stage or resolution of
the experience.

Distinguish different experiences within the
same broad life event.

For example, remaining emotionally attached to
someone who mistreats you is different from
mourning a mutually loving relationship that
has ended, even when both situations produce
sadness.

Do not rely solely on emotional mood.
```

#### Joint Emotion and Situation

```text
Represent the narrator's complete emotional
experience, including the underlying situation,
relationship dynamics, emotional response,
competing emotional motivations, and stage of
resolution.

Songs should be considered similar when they
describe comparable experiences and emotional
responses, rather than merely sharing a broad
theme or mood.
```

### 5.5 Central Embedding Experiment

Compare:

```text
qwen3emb_none
qwen3emb_emo
qwen3emb_broad
qwen3emb_fine
qwen3emb_joint
```

Hypotheses:

- Emotion-focused embeddings will retrieve emotionally similar songs even when the situations differ.
- Broad situation embeddings will distinguish broad families but may confuse different experiences within those families.
- Fine-grained situation embeddings will better distinguish interpersonal dynamics and circumstances.
- Joint embeddings may perform best on combined relevance.

Treat these as empirical questions.

### 5.6 Tier 2: Describe-Then-Embed

This is a priority method because song lyrics often communicate experiences through metaphor, imagery, repetition, and indirect references.

Implement:

```text
src/methods/describe_embed.py
```

Pipeline:

```text
Song lyrics
    ↓
LLM-generated situational description
    ↓
Semantic embedding
    ↓
Cosine similarity
```

Use an available instruction-tuned LLM, preferably Qwen2.5-1.5B-Instruct or an appropriate substitute.

Prompt:

```text
Read the following song lyrics.

Describe the specific personal or interpersonal
experience of the narrator in one or two
sentences.

Identify:

- The central circumstances.
- The relationship dynamic.
- The narrator's perspective.
- What the narrator wants.
- Any important emotional conflict.
- Whether the situation is unresolved,
  deteriorating, ending, or being accepted.

Distinguish the situation from general emotional
mood.

Do not quote lyrics, invent circumstances, or
include information about the songwriter that
is not supported by the lyrics.

If the circumstances are ambiguous, preserve
that uncertainty.

Lyrics:
{lyrics}

Situation description:
```

Generate descriptions independently for each song.

Embed descriptions using Qwen3 Embedding or the strongest feasible generic embedding baseline.

Evaluate the following variants if time allows:

- `describe_embed_sit`: Circumstances and relationship dynamics only.
- `describe_embed_joint`: Circumstances plus emotional response and conflict.

Compare these against raw-lyrics embeddings.

Human-written gold summaries must not be used as primary model input.

An optional oracle experiment may embed human summaries, provided it is clearly identified as using human-provided information unavailable to ordinary lyrics-only models.

Do not interpret oracle performance as an automatically achievable result.

### 5.7 Tier 2: LLM Pairwise Judgment

Use Qwen2.5-1.5B-Instruct or a feasible alternative.

Where possible, use next-token logit scoring instead of unconstrained generation.

#### Situation Grade Prompt

```text
You will read the lyrics of two songs.

Determine whether their narrators are
experiencing the same specific personal or
interpersonal situation.

Consider the circumstances, relationship
dynamics, narrator perspective, reciprocation,
and stage of resolution.

Do not treat two songs as a strong match merely
because they share sadness, anger, love, or
another emotion.

Use the following scale:

0 = Different broad situations.

1 = Same broad situation family, but different
    specific experiences.

2 = Closely related specific experiences, with
    differences or uncertainty in circumstances,
    perspective, or resolution.

3 = Same specific experience with compatible
    circumstances, perspective, relationship
    dynamics, and stage.

{definitions}

Song A:
{lyrics_a}

Song B:
{lyrics_b}

Situation match score (0, 1, 2, or 3):
```

Compute expected grade:

```python
score = (
    0 * p0
    + 1 * p1
    + 2 * p2
    + 3 * p3
)
```

Verify that candidate output labels are scored correctly under the tokenizer. Handle multi-token outputs if necessary.

Evaluate emotion similarity separately.

Emotion prompt:

```text
Do the narrators express the same primary
emotion?

Consider their emotional responses rather than
whether the circumstances are identical.

Answer Yes or No:
```

Where feasible, score both song orders and average the results.

### 5.8 LLM Label-Then-Compare

Prompt the model to predict:

- Primary situation family.
- Fine-grained situation.
- Narrator role.
- Time stance.
- Reciprocation.
- Resolution.
- Circumstance tags.
- Primary emotion.
- Emotional conflict.

Derive pair grades from predicted labels using the same predefined rules used for human annotations.

Evaluate:

- Song-level label accuracy.
- Situation-family accuracy.
- Fine-grained situation accuracy.
- Pair-level retrieval and classification performance.

Keep predicted labels separate from gold annotations.

### 5.9 Prompt Sensitivity

If computational resources allow, compare:

- Zero-shot with taxonomy definitions.
- Zero-shot without definitions.
- Few-shot using development examples.
- Situation-description reasoning followed by a grade.

Use two or three prompt paraphrases per primary variant.

Report mean and standard deviation across paraphrases.

Select and freeze prompts on development data before final test evaluation.

Prioritize the principal fine-grained situation experiments over an excessive number of prompt variations.

### 5.10 Optional Tier 3

If time and computing resources remain:

- Larger instruction-tuned model.
- Full lyrics versus deduplicated lyrics.
- Human-summary oracle.
- Additional prompt paraphrases.
- Alternative embedding models.
- Artist-disjoint split.
- Combined situation and emotion similarity weighting.

For combined similarity:

```python
joint_score = (
    alpha * situation_similarity
    + (1 - alpha) * emotion_similarity
)
```

Select alpha using development data only.

If separate similarity scores have different numerical distributions, normalize them using development-set statistics before combining them.

---

## 6. Evaluation

### 6.1 Pair-Level Classification

Evaluate:

- `match_strict`
- `match_lenient`
- `situation_match`

Select thresholds maximizing F1 on development pairs.

Apply thresholds unchanged to test pairs.

Report:

- Accuracy.
- Precision.
- Recall.
- F1.
- ROC-AUC.
- Average precision.

Use average precision to help interpret performance under class imbalance.

If a metric is undefined because a subset contains only one class, report it as unavailable rather than inventing a value.

### 6.2 Ranking Evaluation

Treat each test song as a query.

Rank all other test songs by similarity.

Report:

- nDCG@5.
- nDCG@10.
- Mean reciprocal rank.
- Precision@5.
- Spearman correlation between model scores and situation grades.

Calculate:

- Situation-only nDCG using grades 0–3.
- Joint relevance nDCG using grades 0–4.

Report how queries with no relevant candidate are handled.

Repeat ranking evaluation with same-artist candidates excluded.

### 6.3 Diagnostic Pair Types

Retain the original emotion-trap concept but extend it to fine-grained experiences.

Define mutually exclusive diagnostic categories:

```python
if situation_grade >= 2 and emotion_match == 1:
    pair_type = "SS_SE"

elif situation_grade >= 2 and emotion_match == 0:
    pair_type = "SS_DE"

elif situation_grade == 1 and emotion_match == 1:
    pair_type = "FINE_TRAP"

elif situation_grade == 0 and emotion_match == 1:
    pair_type = "BROAD_TRAP"

elif situation_grade == 1 and emotion_match == 0:
    pair_type = "BROAD_RELATED_DE"

else:
    pair_type = "DS_DE"
```

| Pair Type | Definition |
|---|---|
| SS_SE | Same or closely related fine-grained situation, same primary emotion |
| SS_DE | Same or closely related fine-grained situation, different primary emotion |
| FINE_TRAP | Same broad family, different fine-grained experiences, same primary emotion |
| BROAD_TRAP | Different broad families, same primary emotion |
| BROAD_RELATED_DE | Same broad family, different fine-grained experiences and emotions |
| DS_DE | Different broad situations and different emotions |

Report full situation-grade distributions within these categories.

### 6.4 Broad Emotion Trap

The broad emotion trap occurs when two songs express the same emotion but describe different broad situations.

Example:

- Sadness associated with romantic rejection.
- Sadness associated with personal insecurity.

A situation-aware model should avoid treating these songs as strong matches solely because they share sadness.

Metric:

```text
Broad Trap@5 = proportion of top-five retrieved
songs classified as BROAD_TRAP.
```

### 6.5 Fine-Grained Situation Trap

This is a central experiment.

A fine-grained situation trap occurs when songs share a broad situation family and primary emotion but describe different specific experiences.

For example, within unequal romantic attachment:

- Feeling undervalued or treated as a second choice.
- Remaining attached despite recognized emotional mistreatment.

Both may involve sadness and longing, but their circumstances may differ.

Also examine cross-family romantic contrasts, such as:

- Continued attachment despite mistreatment.
- Mourning a past relationship without mistreatment being central.

The latter is classified as a broad-family trap under the formal taxonomy, but remains a substantively important comparison within the overall romantic domain.

Metric:

```text
Fine Trap@5 = proportion of top-five retrieved
songs classified as FINE_TRAP.
```

Report diagnostic availability and candidate base rates so trap rates are interpreted relative to the number of possible traps.

### 6.6 Separation Metrics

Broad separation:

```python
broad_separation = (
    mean_score_SS_DE
    - mean_score_BROAD_TRAP
)
```

Fine-grained separation:

```python
fine_separation = (
    mean_score_SS_DE
    - mean_score_FINE_TRAP
)
```

Positive separation suggests that the model assigns higher similarity to shared situations than shared emotion alone.

Standardize similarity scores within each method when comparing separation magnitudes across methods.

### 6.7 Figures

**[CC]**

Generate:

1. Mean standardized similarity by diagnostic pair type.

```text
results/fig_pairtype_scores.png
```

2. Fine Trap@5 versus situation nDCG@5.

```text
results/fig_finetrap_vs_ndcg.png
```

3. Broad and fine trap rates by method.

```text
results/fig_trap_rates.png
```

4. Situation annotation confusion matrix.

```text
results/fig_annotation_confusion.png
```

5. Optional cross-artist versus unrestricted retrieval comparison.

### 6.8 Statistical Analysis

Calculate 95% bootstrap confidence intervals where feasible.

For ranking metrics, resample query songs rather than treating all pairs as independent.

Use paired query-level bootstrap comparisons for:

- Fine-grained versus generic embeddings.
- Fine-grained versus emotion embeddings.
- Describe-then-embed versus raw-lyrics embeddings.
- Strongest lexical baseline versus strongest contextual embedding.

Acknowledge that query rankings share candidate songs and that the dataset is small.

Do not interpret every generated pair as an independent observation.

### 6.9 Error Analysis

**[CC]**

Export:

- Highest-scoring broad emotion traps.
- Highest-scoring fine-grained situation traps.
- Lowest-scoring grade-3 matches.
- Disagreements between raw-lyrics and describe-then-embed methods.
- High-scoring same-artist false matches.

Output:

```text
results/errors_<method>.csv
```

**[HUMAN]**

Categorize errors:

- `metaphor`
- `perspective`
- `emotional_conflict`
- `relationship_dynamic`
- `stage_resolution`
- `ambiguity`
- `repetition`
- `artist_style`
- `taxonomy_boundary`
- `other`

Select three to five meaningful examples for the report.

Use original paraphrases rather than reproducing lyrics.

### 6.10 Compute Fallbacks

If GPU resources are unavailable:

1. Run lexical baselines.
2. Run feasible contextual embedding models.
3. Prioritize Qwen3 generic, emotion, and fine-grained situation instructions.
4. Run describe-then-embed using one generation per song if feasible.
5. Evaluate LLM pairwise judgment on a smaller stratified sample.

For sampled LLM evaluation, compare methods on identical subsets.

Do not directly compare subset-based retrieval metrics against unrestricted full-corpus rankings.

Document skipped methods and computational limitations.

---

## 7. Direct Human Pair Judgments

### 7.1 Motivation

Automatically deriving pair relevance from song-level annotations is efficient, but it assumes the taxonomy accurately captures human perceptions of situational similarity.

Two songs assigned different fine-grained categories may still describe closely related experiences.

Conversely, two songs sharing a category may differ in important relationship dynamics.

Direct human judgments provide an independent way to evaluate the validity of the taxonomy-derived labels.

This is a priority validation experiment rather than merely an optional methodological extension.

### 7.2 Pair Selection

**[CC]**

Select approximately 40–80 test pairs, depending on time.

Include:

- Strong matches predicted by the taxonomy.
- Broad emotion traps.
- Fine-grained situation traps.
- Same situation but different emotions.
- Disagreements between models.
- Same-artist and cross-artist pairs.
- Randomly selected comparison pairs.

Where feasible, pool top-ranked results from several methods.

Remove duplicates.

Randomize presentation order.

Do not reveal model scores or automatically derived grades to annotators.

Output:

```text
data/direct_pairs_to_judge.csv
```

### 7.3 Direct Judgment Instructions

**[HUMAN]**

Read both songs and independently answer:

1. How similar are the specific situations?
2. How similar are their primary emotional experiences?
3. How similar are their relationship dynamics?
4. Do their emotional conflicts meaningfully overlap?
5. Would someone experiencing the circumstances of one song plausibly relate to the circumstances described by the other?

Assign a direct situational similarity grade:

| Grade | Definition |
|---|---|
| 0 | Unrelated circumstances |
| 1 | Broadly related experiences with important differences |
| 2 | Closely related experiences |
| 3 | Highly similar specific experiences |

Record a short original explanation.

### 7.4 Evaluation

**[CC]**

Compare direct judgments against taxonomy-derived pair grades.

Report:

- Weighted Cohen's kappa between direct human annotators.
- Weighted agreement between adjudicated direct judgments and taxonomy-derived grades.
- Correlation between model similarity and direct human judgments.
- Examples where the taxonomy overestimates similarity.
- Examples where the taxonomy underestimates similarity.

Because the pair sample is deliberately selected rather than necessarily representative of every possible pair, report its sampling procedure and limitations.

Output:

```text
results/direct_judgment_validation.md
```

If time prevents direct pair judgments, explicitly identify the absence of independent pair-level validation as a major limitation.

---

## 8. Report

**[CC] drafts → [HUMAN] reviews and verifies.**

Output:

```text
reports/midterm_draft.md
```

Follow the required course headings if supplied.

### 8.1 Introduction

Explain:

- Limitations of broad mood-based matching.
- Importance of underlying interpersonal experiences.
- Motivating distinction between different forms of heartbreak.
- Primary research question.
- Secondary research questions.
- Hypotheses.

### 8.2 Related Work

Discuss:

- Music and autobiographical memory.
- Lyric-based emotion classification.
- Computational analysis of creative language.
- Content and affect disentanglement.
- Semantic text embeddings.
- Instruction-based retrieval.
- LLM prompt sensitivity.

Do not claim that situation and emotion are completely independent.

Frame their distinction as an empirical question.

### 8.3 Data and Annotation

Include:

- Playlist selection and supplemental songs.
- Dataset size.
- Situation-family distribution.
- Fine-grained category distribution.
- Emotion distributions.
- Circumstance tags.
- Emotional conflicts.
- Annotation procedure.
- Inter-annotator agreement.
- Pilot revisions.
- Derived match definitions.
- Direct pair judgments.
- Artist distribution and potential bias.

### 8.4 Methods

Explain:

- Lexical baselines.
- Pretrained contextual embeddings.
- Emotion versus situation instructions.
- Broad versus fine-grained situation instructions.
- Describe-then-embed.
- LLM pairwise judgments.
- Label-then-compare.
- Prompt variants.

### 8.5 Experimental Setup

Explain:

- Song-disjoint development and test splits.
- Threshold selection.
- Prompt selection.
- Classification metrics.
- Ranking metrics.
- Broad emotion traps.
- Fine-grained situation traps.
- Cross-artist retrieval.
- Direct human pair judgments.
- Statistical limitations.

### 8.6 Results

Include only completed experiments.

Suggested main table:

| Method | F1 | Average Precision | Situation nDCG@5 | Joint nDCG@5 | Broad Trap@5 | Fine Trap@5 |
|---|---|---|---|---|---|---|

Discuss whether the results support each hypothesis.

Do not claim improved listener satisfaction or personalized recommendation quality without evaluating those outcomes.

### 8.7 Error Analysis

Discuss representative cases where models:

- Recognize broad heartbreak but miss the specific experience.
- Confuse continued attachment with emotional recovery.
- Confuse mistreatment with ordinary romantic loss.
- Miss differences in narrator perspective.
- Over-rely on emotion or artist vocabulary.
- Misinterpret metaphorical lyrics.

### 8.8 Response to Proposal Feedback

| TA Feedback | Planned Response |
|---|---|
| Why situation? Other factors? | Motivate situational matching through personal relevance and autobiographical memory. Clearly define excluded factors. |
| Consider creative-language analysis and content/style disentanglement | Incorporate related work on poetic language and representations of content and affect. |
| Define what counts as the same situation | Introduce a hierarchical taxonomy with fine-grained experiences, relationship attributes, and a graded match scale. |
| Address partial matches | Distinguish broad family overlap, specific situation overlap, and compatible relationship circumstances. |
| Training split is unnecessary | Use development and test splits for pretrained-model evaluation. |
| Prompting is noisy | Compare prompt paraphrases and zero-shot versus few-shot variants where feasible. |
| Try retrieval embedders with situation instructions | Compare BGE-M3 and Qwen3 Embedding under generic, emotion, broad situation, and fine-grained situation conditions. |
| Get data early and prepare a backup | Use the curated Spotify playlist, targeted additions, and alternative lyric acquisition methods. |
| Compare manual pair judgments against model retrievals | Derive scalable proxy labels from song annotations and validate using blinded direct pair judgments. |
| Use two students to conduct more experiments | Parallelize embedding and LLM implementation while independently annotating a shared pilot. |

Update this table before submission to reflect what was actually completed.

### 8.9 Limitations

Discuss:

- Small dataset.
- Focus on romantic and interpersonal experiences.
- Subjectivity of lyric interpretation.
- Sparse fine-grained categories.
- Potential artist bias.
- Lack of audio features.
- English-language restriction.
- Imperfect proxy relevance labels.
- Partial double annotation, if applicable.
- Limited model size or computing resources.
- Prompt sensitivity.
- Potential pretrained-model familiarity with songs.
- Lack of evaluation with actual listener experiences.

### 8.10 Future Work

Potential extensions:

- Larger and more diverse datasets.
- More annotators.
- More comprehensive pair-level judgments.
- Listener-provided descriptions of personal experiences.
- Retrieval using both lyrics and audio.
- Cross-language situational matching.
- Personalized relevance evaluations.

### 8.11 References to Verify

**[HUMAN]**

Verify all bibliographic details and claims before citing.

Candidate references:

- Juslin, P. N., & Västfjäll, D. (2008). Emotional responses to music: The need to consider underlying mechanisms. Behavioral and Brain Sciences.
- Janata, P., Tomic, S. T., & Rakowski, S. K. (2007). Characterisation of music-evoked autobiographical memories. Memory.
- Hu & Downie (2010). Research on lyric-based music mood classification.
- Mihalcea, R., & Strapparava, C. (2012). Lyrics, music, and emotions.
- Fell, M., & Sporleder, C. (2014). Lyrics-based analysis and classification of music.
- Shen, T., et al. (2017). Style transfer from non-parallel text by cross-alignment.
- John, V., et al. (2019). Disentangled representation learning for non-parallel text style transfer.
- Kao, J., & Jurafsky, D. (2012). A computational analysis of style, affect, and imagery in contemporary poetry.
- Meseguer-Brocal et al. (2018). DALI dataset.
- Chen, J., et al. (2024). BGE M3-Embedding. arXiv:2402.03216.
- Zhang, Y., et al. (2025). Qwen3 Embedding. arXiv:2506.05176.
- Sclar, M., et al. (2024). Quantifying language models' sensitivity to spurious features in prompt design.
- Wei, J., et al. (2022). Chain-of-thought prompting elicits reasoning in large language models.
- Cohen, J. (1960). A coefficient of agreement for nominal scales.
- Järvelin, K., & Kekäläinen, J. (2002). Cumulated gain-based evaluation of IR techniques.

The original plan also references One Stop for Writers thesauri and ToMStories (arXiv:2610.22632). Verify the existence, bibliographic details, and relevance of these sources before citing them.

The revised taxonomy is project-designed. Do not represent it as an externally validated taxonomy.

---

## 9. Repository Layout

**[CC]**

Create:

```text
.
├── PLAN.md
├── PROGRESS.md
├── README.md
├── requirements.txt
├── .gitignore
│
├── data/
│   ├── playlist_inventory.csv
│   ├── song_pool.csv
│   ├── lyrics/
│   ├── songs.csv
│   ├── splits.json
│   ├── annotations/
│   │   ├── template.csv
│   │   ├── annotator_A.csv
│   │   ├── annotator_B.csv
│   │   └── gold.csv
│   ├── pairs_dev.csv
│   ├── pairs_test.csv
│   ├── direct_pairs_to_judge.csv
│   └── direct_gold.csv
│
├── guidelines/
│   ├── annotation_guidelines.md
│   └── CHANGELOG.md
│
├── prompts/
│   ├── embedding_emotion.txt
│   ├── embedding_broad.txt
│   ├── embedding_fine.txt
│   ├── embedding_joint.txt
│   ├── describe_situation.txt
│   └── llm_pair/
│
├── scripts/
│   └── load_dali.py
│
├── src/
│   ├── data.py
│   ├── splits.py
│   ├── validate_annotations.py
│   ├── agreement.py
│   ├── pairs.py
│   ├── evaluate.py
│   ├── analysis.py
│   ├── pool.py
│   ├── direct_judgments.py
│   └── methods/
│       ├── random_.py
│       ├── bow.py
│       ├── tfidf.py
│       ├── glove.py
│       ├── embedders.py
│       ├── describe_embed.py
│       ├── llm_pair.py
│       └── llm_label.py
│
├── tests/
│
├── results/
│   ├── scores/
│   ├── summary.csv
│   ├── main_table.md
│   ├── agreement.md
│   ├── direct_judgment_validation.md
│   ├── run_config.json
│   └── figs/
│
└── reports/
    └── midterm_draft.md
```

### 9.1 Dependencies

```text
pandas
numpy
scikit-learn
scipy
gensim
sentence-transformers
transformers
torch
accelerate
matplotlib
tqdm
```

Verify model requirements and pin compatible versions.

### 9.2 Synthetic Smoke Test

Before human annotations are available, create explicitly fake synthetic annotations to test pipeline functionality.

Store synthetic data and results separately.

Never include synthetic metrics in the report.

### 9.3 Required Unit Tests

Test:

- Pair-score symmetry.
- Duplicate song exclusion.
- Unknown attribute handling.
- Secondary situation overlap.
- Situation grade bounds.
- Relevance grade bounds.
- Development/test isolation.
- Threshold selection.
- Undefined metric handling.
- Same-artist exclusion.
- Multi-label annotation validation.

---

## 10. Execution Order

Students and Claude Code work in parallel.

### Phase A: Dataset and Repository

**Approximate planning allocation: 0–1.5 hours**

**[HUMAN]**

- Confirm original playlist.
- Screen supplemental songs.
- Confirm song titles and artists.
- Start collecting lyrics.

**[CC]**

- Create repository.
- Create `.gitignore`.
- Create song inventory.
- Create annotation schema.
- Create initial guidelines.
- Implement lyric acquisition and preprocessing.

### Phase B: Pilot Annotation and Baselines

**Approximate planning allocation: 1.5–3 hours**

**[HUMAN]**

- Complete lyric collection.
- Independently annotate 20 pilot songs.

**[CC]**

- Implement splits.
- Implement pair-generation rules.
- Run synthetic smoke tests.
- Implement lexical methods.
- Implement contextual embedding methods.

### Phase C: Taxonomy Revision

**Approximate planning allocation: 3–4 hours**

**[HUMAN]**

- Review disagreements.
- Clarify category boundaries.
- Merge insufficiently represented categories.
- Freeze annotation guidelines.

**[CC]**

- Generate agreement report.
- Update validation rules.
- Finalize pair-generation code.
- Test prompts on development examples.

### Phase D: Complete Gold Annotations

**Approximate planning allocation: 4–7 hours**

**[HUMAN]**

- Annotate remaining songs.
- Adjudicate ambiguous examples.
- Finalize gold annotations.

**[CC]**

- Implement evaluation pipeline.
- Implement describe-then-embed.
- Draft report introduction, data, methods, experimental setup, and feedback-response table.

### Phase E: Preliminary Results and Direct Judgments

**Approximate planning allocation: 7–9 hours**

**[HUMAN]**

- Independently judge selected song pairs.
- Review report draft.

**[CC]**

- Generate actual pair labels.
- Run lexical and embedding baselines.
- Compute ranking and classification metrics.
- Generate trap-rate figures.
- Export direct judgment pairs.

### Phase F: Additional Experiments

**Approximate planning allocation: 9–12 hours**

**[HUMAN]**

- Adjudicate direct pair judgments.
- Conduct qualitative error analysis.

**[CC]**

- Run describe-then-embed.
- Run feasible LLM pairwise methods.
- Evaluate prompt sensitivity if resources allow.
- Compute bootstrap intervals and matched-subset comparisons.
- Analyze direct human judgments.

### Phase G: Final Integration

**[HUMAN]**

- Verify citations.
- Review conclusions.
- Finalize report.
- Verify that all reported results are real.

**[CC]**

- Integrate results and figures.
- Update feedback-response table.
- Document limitations and failed experiments.
- Confirm reproducibility.

### Priority if Time Runs Short

Complete Phases A–D and the required report draft first.

Then prioritize:

1. Lexical and contextual embedding results.
2. Emotion versus fine-grained situation instruction comparison.
3. Broad and fine-grained trap evaluation.
4. Direct human pair judgments.
5. Describe-then-embed.
6. Additional LLM variants and prompt paraphrases.

Reduce computational experiments before compromising the integrity of the human annotation process.

---

## 11. Definition of Done

### Required

- [ ] Dataset contains at least 50 usable unique songs.
- [ ] Original playlist and supplemental selections documented.
- [ ] Duplicate songs removed.
- [ ] Hierarchical taxonomy frozen.
- [ ] Annotation guidelines completed.
- [ ] At least 20 songs independently double-annotated.
- [ ] Inter-annotator agreement reported.
- [ ] Human gold annotations completed.
- [ ] Development and test splits created.
- [ ] Pair labels generated and validated.
- [ ] Broad and fine-grained diagnostic pair counts reported.
- [ ] Pipeline runs end to end.
- [ ] Report draft completed.
- [ ] Feedback-response table updated.
- [ ] References independently verified.
- [ ] Limitations explicitly documented.

### Priority Validation

- [ ] Direct human pair judgments completed or omission documented.
- [ ] Taxonomy-derived grades compared against independent judgments.
- [ ] Cross-artist retrieval evaluated or omission documented.

### Preliminary Results / Extra Credit

- [ ] Lexical baseline results.
- [ ] Generic embedding results.
- [ ] Emotion-focused embedding results.
- [ ] Broad situation embedding results.
- [ ] Fine-grained situation embedding results.
- [ ] Broad and fine-grained trap figures.
- [ ] Describe-then-embed results.
- [ ] LLM pairwise results.
- [ ] Prompt sensitivity results.
- [ ] Qualitative error analysis.

---

## Appendix A: Candidate Contrastive Examples

The following examples motivate dataset screening. They are not gold annotations or predetermined similarity judgments.

| Query Song | Comparison Song | Potential Contrast |
|---|---|---|
| Evergreen | less | Continued attachment and emotional pain |
| Evergreen | begged | Attachment despite difficult relationship dynamics |
| Evergreen | everytime | Difficulty escaping repeated attachment |
| Evergreen | Someone Like You | Continued painful attachment versus mourning a former relationship |
| Evergreen | happiness | Emotional mistreatment versus complex acceptance of romantic loss |
| Evergreen | New Rules | Continued attachment versus deliberate detachment |
| Evergreen | bye | Unresolved attachment versus movement toward independence |
| Second Best | I Can't Make You Love Me | Feeling undervalued versus recognizing unreciprocated affection |
| Infrunami | Back to December | Potential regret and longing |
| Bags | Best Part | Romantic uncertainty versus mutually reciprocated intimacy |
| Normal Girl | Drew Barrymore | Romantic self-worth and inadequacy |
| Let Me Go | Sorry | Narrator perspective and inability to sustain affection |

These comparisons must be evaluated through the same independent human annotation protocol as all other songs.

Do not insert expected grades into annotation templates.

---

## Appendix B: Central Project Principle

The project is not simply attempting to determine whether two songs express sadness, happiness, anger, or heartbreak.

It investigates whether NLP models can identify the specific human experiences underlying those emotions.

A successful method should distinguish between:

- Loving someone who does not love you back.
- Loving someone who treats you poorly.
- Missing a loving relationship that ended.
- Regretting one's own contribution to a breakup.
- Knowing one should leave while remaining emotionally attached.
- Finally accepting that a relationship is over.

These experiences may produce overlapping emotions while representing meaningfully different situations.

The central objective of Beyond Mood is to determine whether NLP methods can recognize not only that two songs describe heartbreak, but whether they describe the same kind of heartbreak.