# Annotation Guidelines: Listening Beyond Emotion

**DRAFT v0 (2026-12-08).** This is a template. Blank lines marked `______` are for the annotators (Jocelyn and Themis) to fill in before labeling starts. Record every later change in `guidelines/CHANGELOG.md`.

---

## 1. Ground rules

- **Work independently.** Don't discuss any song or pair until both of you have submitted. Agreement is measured *before* discussion.
- **Judge from the lyrics.** Label what the lyrics say, not what you know about the artist, the backstory, or the music video.
- **Label the narrator.** Emotion is the emotion the narrator expresses, not the mood of the music.
- **Rate pairs without looking at labels.** Pair ratings (Section 6) are your own judgment from reading both songs. They are never computed from the song labels.
- **Never share lyrics.** Use your local lyric files. Paraphrase in notes, never quote.

## 2. What you label for each song

| Field | Choose from | Notes |
|---|---|---|
| Emotion | The 23 emotions in Section 3 | The emotion family follows automatically |
| Central experience | The 18 options in Section 4 | The situation family follows automatically |
| Note (optional) | Free text | Doubts, a second situation, anything unusual. Paraphrase only |

## 3. Emotions (One Stop for Writers Emotion Thesaurus, 5 families)

| Family | Emotions |
|---|---|
| Sorrow | Hurt, Sadness, Longing, Loneliness, Regret, Neglect, Unappreciated |
| Hostility | Resentment, Bitterness, Anger, Jealousy |
| Fragility | Insecurity, Anxiety, Vulnerability, Uncertainty |
| Affection | Love, Adoration, Desire, Giddiness, Hopefulness |
| Release | Relief, Acceptance, Confidence |

If two emotions seem equally strong, pick the one the song keeps coming back to: ______________________________

## 4. Situations

Entries come from the One Stop for Writers Conflict and Character Motivation Thesauruses. Names marked *(adapted)* are not exact thesaurus titles. Codes are used in the form and data files.

### 4.1 Labeling rules

1. **Sorting.** One situation per song. If the relationship has a problem, use a problem-side family. Otherwise, use Union.
2. **Focus.** Use a cause family (Betrayal, Imbalance) only if the lyrics *center on* that cause. Otherwise an ended relationship is Separation.
3. **Arc.** Each family holds its situation from problem through recovery. Whether the narrator has healed is a central experience, never a separate family. Feelings go in the emotion label.
4. **Specific first.** Choose the most specific experience that fits. Fall back to the broader one only if nothing specific fits.
5. **Defined by what happens, not by feeling.** Crossing test: each experience must be able to occur with different emotions (e.g., a "moved on" song can be sad, a "still attached" song can be hopeful).
6. **Unclear rather than forced.** If no situation is readable, or the song is not about a relationship, choose Unclear.
7. **Two situations in one song.** *Proposed, not yet decided:* choose the one the song centers on and mention the other in the note. Tie-break if both are equal: ______________________________

### 4.2 Families and central experiences

**Separation (no stated cause).** The ending and its aftermath when no other family's cause is named: leaving, being left, can't let go, moved on. For this family, the narrator's current stance is the perspective.

| Code | Central experience | Definition |
|---|---|---|
| `SEPARATION.STILL_ATTACHED` | Still attached *(adapted)* | Agreed: wants them back, reaches out, or can't stop thinking about them. ______________________________ |
| `SEPARATION.MOVED_ON` | Moved on *(adapted)* | Agreed: has let go, has a new life, or refuses the ex. ______________________________ |

**Betrayal & Replacement.** Trust broken or the narrator replaced, including breakups and revenge that center on that wrong.

| Code | Central experience | Definition |
|---|---|---|
| `BETRAYAL.CHEATED_ON` | Being cheated on | ______________________________ |
| `BETRAYAL.EX_WITH_SOMEONE_NEW` | Seeing an ex with someone new | ______________________________ |
| `BETRAYAL.LIED_TO` | Being lied to | Agreed: deception or broken trust (not abandonment). ______________________________ |

**Imbalance & Control.** The relationship is ongoing but unequal or manipulative, or the narrator can't leave something harmful.

| Code | Central experience | Definition |
|---|---|---|
| `IMBALANCE.TAKEN_FOR_GRANTED` | Being taken for granted | ______________________________ |
| `IMBALANCE.MANIPULATED` | Being manipulated | ______________________________ |
| `IMBALANCE.PARTNER_WONT_COMMIT` | A partner being unwilling to commit | ______________________________ |
| `IMBALANCE.TOXIC_RELATIONSHIP` | Pursuing or staying in a toxic relationship *(adapted from "Pursuing a toxic desire")* | ______________________________ |

**Unattainable Love.** The narrator wants someone they have never been with.

| Code | Central experience | Definition |
|---|---|---|
| `UNATTAINABLE.NOT_CHOSEN` | Not chosen by a love interest *(adapted)* | Agreed: rejected, or the love interest chose someone else. ______________________________ |
| `UNATTAINABLE.FORBIDDEN_FEELINGS` | Having feelings for someone one shouldn't | Agreed: the obstacle is who the person is (e.g., taken). ______________________________ |
| `UNATTAINABLE.STYMIED` | A romance being stymied | Agreed: the obstacle is circumstances (distance, timing, other people). ______________________________ |

**Self-Worth.** The core problem is the narrator's relationship with themself, in a relationship context.

| Code | Central experience | Definition |
|---|---|---|
| `SELF_WORTH.SELF_DOUBT` | Experiencing a crisis of self-doubt | Agreed: includes being unable to forgive oneself. ______________________________ |
| `SELF_WORTH.SELF_RECONCILIATION` | Self-reconciliation *(adapted: Forgiving oneself + Discovering one's true self)* | ______________________________ |
| `SELF_WORTH.ACCEPTED_BY_OTHERS` | Being accepted by others | ______________________________ |

**Union.** A conflict-free relationship, from pursuing someone to commitment.

| Code | Central experience | Definition |
|---|---|---|
| `UNION.PURSUING` | Pursuing a lifelong partner *(adapted)* | Agreed: includes crushes and early dating. Short-term attraction counts? ______ |
| `UNION.FOUND` | Having found a lifelong partner *(adapted)* | Agreed: committed and together. ______________________________ |

**Unclear / Not represented.** `UNCLEAR.NONE`: no readable situation, or not about a relationship (including friendship-only songs).

### 4.3 Tie-breaks

| Boundary | Rule |
|---|---|
| Separation vs. Betrayal / Imbalance | Focus rule (4.1 #2) |
| Feelings one shouldn't vs. stymied | Who the person is → feelings one shouldn't; circumstances → stymied |
| Abandonment | Without deception → Separation |
| Narrator as the one who did wrong (no cheating) | Falls back to Separation (known gap) |
| Accepted by others vs. Union | ______________________________ |
| ______________________________ | ______________________________ |

## 5. Short worked examples

Write 3–5 examples using songs **outside** the 70-song pool (paraphrase, no quotes): song → situation in one sentence → code → why.

1. ______________________________
2. ______________________________
3. ______________________________

## 6. Pair ratings (used later, PLAN Phase 5)

Rate each pair from both songs' lyrics. Don't look at song labels.

**Situation similarity**

| Score | Meaning |
|---|---|
| 0 | Different situation family |
| 1 | Same family, different central experience (includes differences in perspective) |
| 2 | Same central experience |

When one song fits two situations, rate by: ______________________________

**Emotion similarity**

| Score | Meaning |
|---|---|
| 0 | Different emotion families |
| 1 | Same family, different specific emotion (e.g., Regret vs. Longing), or partial overlap |
| 2 | Same or nearly the same emotion |

**Worked example.** Song A: the narrator cheated and regrets it. Song B: the narrator was cheated on and regrets the relationship. Both express Regret, so emotion = 2. Both are in Betrayal & Replacement but have different central experiences, so situation = 1. That makes it a fine trap. Note: this scheme has no "narrator cheated" experience (known gap). Replace with an example that fits the current list: ______________________________

## 7. After labeling

- Merge any central experience with fewer than 2 songs into its nearest neighbor, and log it in `guidelines/CHANGELOG.md`.
- Check the crossing test: cross-tabulate Separation experiences against emotion families and report it.
