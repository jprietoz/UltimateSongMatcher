# CLAUDE.md

NLP course project ("Listening Beyond Emotion"): can models tell whether two songs describe the **same relationship situation**, not just the same emotion? Domain: romantic/interpersonal lyrics. This is a method-comparison experiment, not a recommender product.
Team: Jocelyn Prieto, Themis Cabrera.

**`PLAN.md` is the spec** and follows the submitted Mid Project Proposal ("MP Proposal"). Sections: ground rules §0, research questions §1, definitions §2, workflow §3, step-by-step phases §4, analysis notes §5, open decisions §6, stretch/future work §7, report §8, layout/tests §9. The old, larger plan is archived at `docs/PLAN_v1_archive.md`; don't follow it. Log work, failures, and substitutions in `PROGRESS.md`, one line each, newest first.

**At the start of every session, read `PROGRESS.md` before doing anything else.** It has the latest finished work and any `IN PROGRESS:` handoff notes (newest first). Continue from there and PLAN §4.

## Hard rules
- **Never commit or print lyrics in full.** `data/lyrics/`, `data/songs.csv`, and caches are gitignored. Shareable: song IDs, artist, title, human labels and ratings, original paraphrases, aggregate results.
- **Never create, guess, or LLM-generate song labels.** All human data lives in `data/annotations/` and is written by the students. [HUMAN] tasks are not yours. Keep model outputs separate in `results/`.
- Models get only `lyrics_input` (cleaned lyrics): never titles, artists, labels, or ratings.
- `data/song_pool.csv` belongs to the students (currently the 70-song playlist). Use whatever songs are in it.
- Synthetic/fake data is for smoke tests only; store it in `tests/fixtures/` and never report its metrics.
- Instruction wording and settings are chosen on **dev only** and frozen before eval.
- Seed = 13 everywhere. Log models, revisions, instructions, and settings to `results/run_config.json`.
- Don't force results to support the hypotheses. Report undefined metrics as unavailable.
- **Handoff when usage runs low.** Stop starting new work when about 10% of usage is left: when a usage/limit warning appears, when the user says so, or when you otherwise know you're near the limit. Then, before the session ends:
  1. Add `PROGRESS.md` lines for everything finished this session, plus an `IN PROGRESS:` line for anything half-finished (which step, what's done, what's left, any known bugs).
  2. Commit the changed files (never lyrics, `data/songs.csv`, or `.vibe-wise/`) with a message starting `handoff:`, and push to GitHub. The team pre-authorizes this commit and push.
  3. Tell the user it's pushed, so their partner can `git pull` and continue from `PROGRESS.md` and PLAN §4.
  Also commit and push after each completed PLAN §4 step, so little is lost if a session ends without warning.

## Key definitions (PLAN §2)
- Song labels (per song, per annotator): `emotion` (14 emotions; `emotion_family` derived: Sorrow, Hostility, Fragility, Affection, Release), `situation_family`, `central_experience` (perspective is built into the experience; there is no separate narrator-role label).
- Pair scores (since 2026-12-14, no hand ratings): computed from the agreed song labels. Situation 0 = different family, 1 = same family but different central experience, 2 = same central experience. Emotion 0 = different family, 1 = same family but different emotion, 2 = same emotion. Pairs with an UNCLEAR song are excluded.
- Predicted pair types (from agreed labels, counts only): `SAME_BOTH`, `SAME_SIT_DIFF_EMO`, `FINE_TRAP`, `BROAD_TRAP`, `DIFF_BOTH`.
- Final categories (from label-derived scores): true match = situation 2; broad trap = emotion 2 and situation 0; fine trap = emotion 2 and situation 1.
- Pairs: 15 dev / 55 eval songs (`data/splits.json`); every pair within a split is evaluated (105 / 1,485).

## Code conventions
- Python 3.10+, pandas/numpy/sklearn/scipy. Small scripts runnable as `python -m src.<module>`.
- Each method: `src/methods/<name>.py` exposing `score_pairs(songs_df, pairs_df) -> pd.Series` (symmetric, higher = more similar, cosine on L2-normalized vectors). Writes `results/scores/<method>.csv` and a row in `results/summary.csv`.
- Core methods: `tfidf`, `bge_m3` (Jocelyn); `qwen3_emo`, `qwen3_sit` (Themis). Stretch methods only if PLAN §4 step 22 is reached, and labeled as extra.
- Input text is `lyrics_input`: the deduplicated lyrics, or the same shortened opening passage for every method if a song exceeds a model's limit. Don't strip negations or pronouns.
- TF-IDF: no stopword list, keep one-letter words, fit on dev songs only, report vocabulary coverage.
- Qwen3 instructions live in `prompts/*.txt`; both songs in a pair get the same instruction.
- Main metric: Spearman with label-derived situation scores (emotion reported separately); song-level bootstrap (resample songs) for intervals and for `qwen3_sit` vs `qwen3_emo`; rerun excluding same-artist pairs.
- Agreement: only combined labels exist, so pre-discussion label agreement is unavailable.
- Frozen 2026-12-14 (`results/run_config.json`): don't edit `prompts/qwen3_*.txt`.
- Required unit tests are listed in PLAN §9.
- Don't add dependencies beyond `requirements.txt` without noting why in PROGRESS.md. If a model fails, log it and continue. Don't stall.

## Common commands
```bash
pip install -r requirements.txt
python -m src.data                      # clean lyrics -> data/songs.csv
python -m src.length_check              # token counts + lyrics_input (step 3)
python -m src.run_methods --embed-only  # cache bge_m3 / qwen3 embeddings for all songs
python -m src.import_form responses.csv # Google Form export -> labels_<name>.csv
python -m src.validate_annotations      # check song-label files
python -m src.agreement --labels        # song-label agreement
python -m src.splits                    # data/splits.json
python -m src.pairs                     # all within-split pairs + type counts
python -m src.run_methods               # score all pairs -> results/scores/
python -m src.evaluate --methods tfidf bge_m3 qwen3_emo qwen3_sit --split dev   # dev check
python -m src.tune_prompts [--adopt]    # dev check of prompts/candidates -> results/dev_tuning.md
python -m src.run_methods --freeze      # write results/run_config.json (after dev check)
python -m src.embedding_map             # eval embedding map + silhouette (after freeze)
python -m src.error_analysis            # step 29 lists -> results/error_analysis.md
python -m src.figures                   # report figures -> results/figures/findings_*.png
python -m src.evaluate --methods tfidf bge_m3 qwen3_emo qwen3_sit
```

## Writing
- Report drafts go in `reports/`. Keep the feedback-response table (PLAN §8) matched to what was actually done.
- Paraphrase lyrics, never quote them. Mark unchecked citations `[VERIFY]`. The situation scheme is project-designed; don't present it as externally validated.
