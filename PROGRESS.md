# Progress

One line per completed task, newest first.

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
