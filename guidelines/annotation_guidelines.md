# Annotation Guidelines: Listening Beyond Emotion

**DRAFT v1 (2026-12-14).** Blank lines marked `______` are for the annotators (Jocelyn and Themis) to fill in. Record every later change in `guidelines/CHANGELOG.md`.

> **Review note (v1).** Sections 3.1–3.4 and 4.4, and the rows marked *Proposed* in 4.3, were drafted with Claude's help on 2026-12-14 at Jocelyn's request, **after** song labeling. Both annotators should review them before using them to resolve disagreements (step 9). Delete or edit anything you don't agree with. They define boundaries only; they don't decide any song's label.

---

## 1. Ground rules

- **Work independently.** Don't discuss any song or pair until both of you have submitted. Agreement is measured *before* discussion.
- **Judge from the lyrics.** Label what the lyrics say, not what you know about the artist, the backstory, or the music video.
- **Label the narrator.** Emotion is the emotion the narrator expresses, not the mood of the music.
- **No hand pair ratings.** Decided 2026-12-14: pair scores are computed from the agreed song labels (Section 6). The models never see the labels, so label-defined traps are a fair test. This makes the song labels the whole answer key, so label carefully.
- **Never share lyrics.** Use your local lyric files. Paraphrase in notes, never quote.

## 2. What you label for each song

| Field | Choose from | Notes |
|---|---|---|
| Emotion | The 14 emotions in Section 3 | The emotion family follows automatically |
| Central experience | The 18 options in Section 4 | The situation family follows automatically |
| Note (optional) | Free text | Doubts, a second situation, anything unusual. Paraphrase only |

## 3. Emotions (One Stop for Writers Emotion Thesaurus, 5 families)

| Family | Emotions |
|---|---|
| Sorrow | Sadness, Longing, Regret, Neglect |
| Hostility | Bitterness, Anger, Jealousy |
| Fragility | Insecurity, Uncertainty |
| Affection | Love, Desire, Hopefulness |
| Release | Acceptance, Confidence |

If two emotions seem equally strong, pick the one the song keeps coming back to: ______________________________
*Proposed:* the emotion of the chorus or refrain, since that is what the song repeats; if there is no clear refrain, the emotion of the final verse.

### 3.1 One-line definitions

Each emotion is what the **narrator** feels, toward the other person or about themself.

| Emotion | The narrator mainly… | Typical signs (paraphrased) |
|---|---|---|
| **Sadness** | hurts over something that happened | crying, heartbreak, pain, "it's over" |
| **Longing** | misses or yearns for someone absent or lost | wishing they were here, wanting back what was |
| **Regret** | wishes they had acted differently (their own actions) | "I should have," apologizing, blaming themself |
| **Neglect** | feels unseen, ignored, unvalued by the other person | giving more than they get, being an afterthought |
| **Bitterness** | holds a lasting grudge; cold, sour, sarcastic | "you'll get what's coming," dismissive mockery |
| **Anger** | is hot and confrontational right now | shouting, accusing, demanding, "how dare you" |
| **Jealousy** | resents a rival or the other person's attention elsewhere | comparing to someone else, possessiveness |
| **Insecurity** | doubts their own worth or fears being left or replaced | "not enough," "why would you stay" |
| **Uncertainty** | doesn't know where things stand or what to do | mixed signals, "what are we," indecision |
| **Love** | is attached to the person and cherishes them | devotion, "you're the one," care, gratitude |
| **Desire** | wants the person: attraction, craving | touch, temptation, "tonight," "I need you" |
| **Hopefulness** | expects something good ahead | "maybe," "someday," it can still work, new start |
| **Acceptance** | has made peace with how things are | letting go calmly, "it is what it is," closure |
| **Confidence** | feels strong, self-assured, empowered | "I'm better off," self-worth, defiance with no grudge |

### 3.2 Confusable emotions

| Boundary | How to decide |
|---|---|
| **Love vs. Desire vs. Hopefulness** | Love = "I have this and I cherish you" (present, about who they are). Desire = "I want you" (present, about what the narrator wants from them). Hopefulness = "it will happen / could still work" (future; may not involve a specific person). Test: would the feeling remain if the narrator never got the person? Yes → Love. Mainly the pull to have them → Desire. |
| Early crush | Dwells on the possibility → Hopefulness. Dwells on the attraction → Desire. |
| **Longing vs. Desire** | Longing (Sorrow): someone lost or absent, sad tone. Desire (Affection): someone present or attainable, charged or excited tone. |
| **Longing vs. Hopefulness** | Wants an ex back and is sad it's over → Longing. Believes it can happen → Hopefulness. |
| **Sadness vs. Longing** | Pain about what happened → Sadness. Pull toward the absent person → Longing. |
| **Sadness vs. Regret** | Regret needs the narrator's own choices as the cause ("I ruined it"). Pain about what someone else did → Sadness. |
| **Neglect vs. Sadness** | Neglect is specifically about being unvalued by the other person. General heartbreak → Sadness. |
| **Bitterness vs. Anger** | Anger = hot, in the moment, confrontational. Bitterness = cooled, lasting, sarcastic or scornful. |
| **Jealousy vs. Insecurity** | Jealousy points at a rival or at attention going elsewhere. Insecurity points at the narrator's own worth. "She's prettier than me" → whichever the song dwells on: the rival (Jealousy) or the narrator's lack (Insecurity). |
| **Insecurity vs. Uncertainty** | Fear about themselves → Insecurity. Not knowing (the relationship, the other's feelings, what to do) → Uncertainty. |
| **Acceptance vs. Confidence** | Acceptance = calm peace, sometimes wistful. Confidence = strength and self-assurance ("I'm better off"). |
| **Confidence vs. Bitterness** | Empowered with no grudge → Confidence. Empowerment mixed with scorn for the ex → whichever the song dwells on. |
| **Hopefulness vs. Acceptance / Confidence** (after a breakup) | Looking forward to something good → Hopefulness. Just being okay → Acceptance. Feeling strong → Confidence. |

### 3.3 Songs first labeled "Vulnerability"

Vulnerability was merged into Insecurity on 2026-12-08 (it fit almost every song). Default: **Insecurity**. But check what the narrator is exposing first:

| If the narrator is mainly… | Label |
|---|---|
| Doubting their worth, afraid of not being enough, left or replaced | Insecurity (default) |
| Unsure where things stand or what to do | Uncertainty |
| Openly confessing love or letting someone in, warm tone | Love |
| Admitting they want someone | Desire |
| Laying their pain bare | Sadness |
| Admitting they still need someone who is gone | Longing |
| Admitting they did wrong | Regret |

Relabel independently, compare afterward, and list the relabeled song IDs in the note column so the change can be reported.

### 3.4 Emotion: other nuanced cases

- **Narrator, not the music.** An upbeat song with sad lyrics is labeled from the lyrics.
- **Narrator, not the addressee.** "You must feel lonely" describes the other person; label what the narrator feels.
- **Irony and sarcasm.** Label the feeling behind the sarcasm (often Bitterness), not the literal words ("I'm so happy for you").
- **Shift during the song.** Use the dominant emotion (Section 3 rule). Mention a strong shift in the note.
- **Independent of situation.** Don't let the situation pick the emotion: a "moved on" song can be Sadness, a "cheated on" song can be Confidence.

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

**Union.** A conflict-free relationship, from pursuing someone to commitment. Pursuing is romantic; Found also covers lifelong non-romantic bonds (see below).

| Code | Central experience | Definition |
|---|---|---|
| `UNION.PURSUING` | Pursuing a lifelong partner *(adapted)* | Agreed: includes crushes and early dating. Short-term attraction counts? ______ |
| `UNION.FOUND` | Having found a lifelong partner *(adapted)* | Agreed: committed and together. Also (2026-12-14): the narrator has found a connection they treat as lifelong (soulmate, "the one", a bond meant to last forever), even if the lyrics never state a formal commitment. **It doesn't have to be romantic:** a lifelong friend, sibling, or other person counts. The test is that the bond is already there and felt as lasting. Still seeking or winning someone over → Pursuing. |

**Unclear / Not represented.** `UNCLEAR.NONE`: no readable situation, or not about a relationship. Friendship-only songs are Unclear **unless** they celebrate a lifelong bond (→ `UNION.FOUND`).

### 4.3 Tie-breaks

| Boundary | Rule |
|---|---|
| Separation vs. Betrayal / Imbalance | Focus rule (4.1 #2) |
| Feelings one shouldn't vs. stymied | Who the person is → feelings one shouldn't; circumstances → stymied |
| Abandonment | Without deception → Separation |
| Narrator as the one who did wrong (no cheating) | Falls back to Separation (known gap) |
| Accepted by others vs. Union | ______________________________ *Proposed:* the song centers on the narrator's worth being affirmed (by a partner, friends, or people generally) → Accepted by others; centers on the relationship itself → Union. |
| Cheated on vs. Ex with someone new | *Proposed:* the new person appeared **during** the relationship → Cheated on; **after** it ended → Ex with someone new. Unclear timing → Ex with someone new, with a note. |
| Cheated on vs. Lied to | *Proposed:* infidelity is the betrayal → Cheated on; any other deception or broken promise → Lied to. |
| Manipulated vs. Toxic relationship | *Proposed:* the partner's tactics (gaslighting, guilt, control) are the focus → Manipulated; the narrator's own pull to stay or return despite harm is the focus → Toxic relationship. |
| Taken for granted vs. Won't commit | *Proposed:* together but unvalued → Taken for granted; partner avoids labels, exclusivity, or a future → Won't commit. |
| Won't commit vs. Stymied | *Proposed:* the other person's choice is the obstacle → Won't commit (Imbalance). Outside circumstances are the obstacle → Stymied (Unattainable). |
| Not chosen vs. Still attached | *Proposed:* never actually together → Not chosen (Unattainable). Were together and it ended → Still attached (Separation). |
| Still attached vs. Moved on (mixed) | *Proposed:* the stance at the end of the song wins if it clearly resolves; otherwise the stance the song spends most time in. |
| Self-doubt vs. Taken for granted | *Proposed:* the narrator blames their own worth → Self-doubt; the narrator blames the partner's treatment → Taken for granted. |
| Union pursuing vs. short-term attraction | Short-term attraction counts? ______ (open; see 4.2). If yes → Pursuing; if no → Unclear. Emotion is usually Desire either way. |

### 4.4 Situation: other nuanced cases

- **Narrator as the wrongdoer** (cheated, lied, left badly). Known gap: falls back to Separation (still attached / moved on by current stance). Emotion is often Regret. Add "narrator wrongdoer" in the note so these songs can be counted.
- **Hypothetical or future events** ("if you ever leave," "one day you'll miss me"). Label the situation the narrator is actually in now, not the imagined one.
- **Addressed to a new partner about an old one.** Label the relationship the song centers on. If it is mostly about being healed by the new person → Union (found) or Self-reconciliation, whichever it centers on.
- **Narrator speaking to themself** (no partner addressed). Self-Worth if the song is about their own worth or healing in a relationship context; otherwise Unclear.
- **Unknown relationship type.** If you can't tell whether it is romantic, but it reads as romantic on a plain reading, label it as romantic. Friendship stated outright → Unclear, unless it is a lifelong bond (→ `UNION.FOUND`).
- **Metaphor-heavy songs.** Label only what is readable. If two readings are equally plausible → Unclear, with both readings in the note.
- **Use the note.** Whenever you hesitate between two codes, write the runner-up in the note. It speeds up the disagreement discussion.

## 5. Short worked examples

Write 3–5 examples using songs **outside** the 70-song pool (paraphrase, no quotes): song → situation in one sentence → code → why.

1. ______________________________
2. ______________________________
3. ______________________________

## 6. Pair scores (computed from agreed labels)

Decided 2026-12-14: no hand pair ratings. Each pair's scores are computed from the two songs' **agreed** labels. Nobody rates pairs.

| Score | Situation | Emotion |
|---|---|---|
| 2 | Same central experience | Same emotion |
| 1 | Same family, different central experience | Same family, different emotion |
| 0 | Different family | Different family |

**Categories:** true match = situation 2. Broad trap = emotion 2 and situation 0. Fine trap = emotion 2 and situation 1.

Consequences: the old "partial overlap" case for emotion 1 no longer exists, and nothing checks the labels against a second judgment, so the song-label agreement (before discussion) is the reliability number. Songs labeled Unclear: ______ (decide whether their pairs are kept or dropped).

**Worked example (fits the current list).** Song A: the narrator's partner cheated and the narrator regrets ever trusting them (Betrayal, Cheated on; Regret). Song B: the narrator was lied to about where the partner was and regrets staying (Betrayal, Lied to; Regret). Emotion = 2, situation = 1 → **fine trap**. A true match would be two "Cheated on" songs, whatever their emotions.

## 7. After labeling

- No merges (decided 2026-12-14): central experiences with only 1 song are kept. They can't form a true match, but they still form fine traps with other experiences in their family, which is what the study tests. Report the single-song and empty experiences.
- Check the crossing test: cross-tabulate Separation experiences against emotion families and report it.
