# Progress

One line per completed task, newest first.

- 2026-12-09: Presentation deck (Google Slides, Prieto_Cabrera_Presentation) updated via Apps Script: 3 previous-research slides (citations in speaker notes marked [VERIFY]), Dataset slide updated to 14 emotions / 6 families / 17 experiences, Metrics typos fixed, 3 PRELIMINARY slides (setup, native bar chart, meaning), Current Progress filled. 14 slides total.
- 2026-12-08: PRELIMINARY run for presentation (src/preliminary.py): Jocelyn's labels for s001–s015 (one annotator) and a LABEL PROXY on all 105 pairs instead of hand ratings (not a study result). Spearman vs situation proxy: tfidf -0.14, bge_m3 0.02, qwen3_emo 0.07, qwen3_sit 0.11; vs emotion proxy: -0.04, 0.42, 0.47, 0.40. qwen3_sit − qwen3_emo (situation) 0.04, 95% CI [-0.17, 0.25]. Labels and results/preliminary/ are gitignored so Themis can still label independently. Prompts not tuned on these songs.
- 2026-12-08: Vulnerability merged into Insecurity (Jocelyn; Themis to confirm): 14 emotions; Fragility = Insecurity, Uncertainty. Form, PDF, fixtures regenerated; 67 tests pass.
- 2026-12-08: Emotion list reduced again 20 → 15 (Jocelyn's decision; Themis to confirm): Resentment → Bitterness, Anxiety → Insecurity, Adoration + Giddiness → Love, Relief → Acceptance; Uncertainty and Vulnerability kept. Final: Sorrow (Sadness, Longing, Regret, Neglect), Hostility (Bitterness, Anger, Jealousy), Fragility (Insecurity, Vulnerability, Uncertainty), Affection (Love, Desire, Hopefulness), Release (Acceptance, Confidence). Form, PDF, fixtures regenerated. Bug fix: src/pairs.py draw crashed on read-only index arrays under pandas 3 (copy before permuting).
- 2026-12-08: Emotion list reduced 23 → 20 (Jocelyn's decision; Themis to confirm): Sorrow = Sadness, Longing, Regret, Neglect (Hurt → Sadness, Loneliness → Longing, Unappreciated → Neglect). Updated guidelines/emotions.csv, PLAN §2.1, CLAUDE.md, annotation_guidelines.md + PDF, CHANGELOG (reason left blank), regenerated scripts/make_label_form.gs and fake fixtures. 67 tests pass.
- 2026-12-08: Both embedding models now load in float32 explicitly (Qwen3 had defaulted to bfloat16 on CPU); dtype is part of the cache key and of run_config.json. All 70 songs re-embedded (~1 min on CPU); results/embedding_check.md updated (aggregate cosines nearly unchanged).
- 2026-12-08: All [CC] code that doesn't need human data is written and tested (67 tests incl. an end-to-end smoke test on FAKE fixtures in tests/fixtures/): src/common.py, validate_annotations.py, import_form.py (Google Form CSV -> labels_<name>.csv), agreement.py (steps 8, 16), splits.py (10), pairs.py (11, 13 + blind rating sheets), length_check.py (3), methods/{tfidf,bge_m3,qwen3emb,qwen3_emo,qwen3_sit}.py (18–20), run_methods.py (scoring + `--freeze` for run_config.json), evaluate.py (23–28; refuses eval unless prompts match frozen run_config). Every CLI exits cleanly with a "[HUMAN] step needed" message while labels/ratings are missing.
- 2026-12-08: Step 3 done: limits bge-m3 8192 (card/config), Qwen3-0.6B 32768 (config max_position_embeddings); mean tokens after dedup 318 (bge) / 304 (qwen), max 1297; no song shortened, lyrics_input = lyrics_dedup (results/length_check.md). Step 2 token counts now in that file.
- 2026-12-08: Embeddings for all 70 songs cached (cache/, gitignored) for bge_m3, qwen3_emo, qwen3_sit; aggregate cosine ranges in results/embedding_check.md. Pinned revisions: bge-m3 5617a9f6, Qwen3-Embedding-0.6B 97b0c614. Runs on CPU in a project .venv (gitignored).
- 2026-12-08: Defaults chosen by Claude for the team to review: (a) songs labeled UNCLEAR are left out of every predicted type, so never drawn; (b) draw order SAME_BOTH → SAME_SIT_DIFF_EMO → FINE_TRAP → BROAD_TRAP → DIFF_BOTH (rarest first) under the 3-per-song cap; (c) split = best of 20,000 seeded random 15-song subsets for proportional emotion- and situation-family counts; (d) prompts/qwen3_*.txt are DRAFT wordings, to finalize on dev (step 21); (e) RQ2 subset reported only if n ≥ 10.
- 2026-12-08: Dependency: added pytest to requirements.txt (needed to run the PLAN §9 unit tests).
- 2026-12-08: Next for humans: fill guideline blanks (step 5), run the label form (step 6), `python -m src.import_form <export.csv>`, agree labels (step 9) → then `src.splits`, `src.pairs`, write data/pair_targets.json (step 12).

- 2026-12-08: Step 5 scaffolding: guidelines/annotation_guidelines.md (DRAFT v0 template, definitions blank for annotators) + .pdf (scripts/build_guidelines_pdf.py, headless Chrome + `markdown`, already installed), guidelines/situations.csv (18 options with codes), emotions.csv, CHANGELOG.md. scripts/build_label_form.py generates scripts/make_label_form.gs (Apps Script: 70 song pages, emotion + experience dropdowns, note; no lyrics). Dry-run with stubs only; not yet run in Google. Step 5 itself still [HUMAN].

- 2026-12-08: PLAN step 4 done [HUMAN]: situation scheme agreed by Jocelyn and Themis (6 families, 17 central experiences + Unclear, labeling rules). PLAN §2.1 table/rules, step 4 method note (thesaurus filter + LLM-assisted drafting from 4 external playlists, never project songs), §6 (new open item: pair rating when a song fits two situations), §8 feedback row and limitations updated. Still to do: short codes, verify thesaurus titles.

- 2026-12-06: All 70 lyric files in data/lyrics/ (s001–s070, cleaned to partner's format: no section tags/blank lines, repeats kept). Renumbered local files to match song_pool IDs; deleted duplicate Second Best (partner zip s042). src/data.py rerun on 70 songs -> data/songs.csv, results/lyrics_stats.md. Originals of s001–s035 in data/lyrics/_original/ (gitignored; old 0-based names).

- 2026-12-06: src/data.py written and run: 35 songs (s001–s035) -> data/songs.csv + results/lyrics_stats.md (words only; tokenizer counts and length check = PLAN step 3 still to do). Removes section markers, Genius links/junk, blank lines; dedups repeated lines. Flag: s025 has 1 line containing an artist name (probably lyric; human check). Lyrics s036–s070 not pasted yet.

- 2026-12-06: Created 35 empty data/lyrics/s001–s035.txt templates and data/lyrics_links.csv (best-guess Genius URLs, unverified: site returns 403 to scripts). Lyrics for s001–s035 to be pasted by student; Drive upload not done (no Drive connector).
- 2026-12-06: Removed all 25 `(→ genius.com)` suffix markers from data/lyrics/s001.txt.
- 2026-12-06: Scanned all 35 lyric files in data/lyrics/; no remaining Genius/source-marker text was found.
- 2026-12-06: Split the 35 lyric batches in data/lyrics/s001.txt on `\\next` markers into s001.txt-s035.txt; verified no `\\next` markers remain in the lyric files.

- 2026-12-05: CLAUDE.md hard rule added: at ~10% usage left, stop, log done/in-progress work here, commit + push with a `handoff:` message; also commit + push after each PLAN §4 step.

- 2026-12-05: PLAN §2.3/step 13: traps drawn from same-specific-emotion candidates first, then same-family to fill (`trap_tier` column); removed that item from §6 open decisions.

- 2026-12-05: PLAN.md rewritten to follow the MP Proposal plus agreed additions (8-phase step-by-step; labels = emotion, situation family, perspective-specific central experience; two 0/1/2 pair ratings; 10 dev + 50 eval drawn pairs; Spearman main metric). Old plan archived at docs/PLAN_v1_archive.md. CLAUDE.md updated to match.

- 2026-12-05: data/song_pool.csv and data/playlist_inventory.csv now match the updated Spotify playlist (70 songs, all `source=playlist`): dropped supplemental s063–s070 (Raitt, Adele ×2, Swift ×2, Halsey, Rihanna, Dua Lipa), added Sienna, ARE WE STILL FRIENDS?, Endlessly, Hootie Frutti, Too Good, When I Was Your Man, What More Can I Say, Roommates as s063–s070. PLAN.md §3.2–3.4 still describe the old supplemental songs.

- 2026-11-25: Regenerated data/song_pool.csv (70 songs: 62 playlist + 8 supplemental, new `source` column) and created data/playlist_inventory.csv (62) from revised PLAN §3.2–3.3. Intended columns left blank (not gold). Old pool from previous PLAN discarded.
- 2026-11-25: Substitution: lyrics will be pasted manually by students (PLAN §3.6 fallback); scripts/load_dali.py not implemented.
- 2026-11-25: CLAUDE.md rewritten to match revised PLAN.md.
- 2026-11-24: Tooling: reasoning-log Stop hook moved to user level (~/.claude/hooks/log_reasoning.py); logs VibeWise checkpoint Q&A to reasonings.md in any project with .vibe-wise/.
- 2026-11-24: Phase A skeleton: .gitignore (lyrics, songs.csv), folders, requirements.txt, data/song_pool.csv (60 songs from PLAN §3.1).
