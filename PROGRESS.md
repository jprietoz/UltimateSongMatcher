# Progress

One line per completed task, newest first.

- 2026-12-05: CLAUDE.md hard rule added: at ~10% usage left, stop, log done/in-progress work here, commit + push with a `handoff:` message; also commit + push after each PLAN §4 step.

- 2026-12-05: PLAN §2.3/step 13: traps drawn from same-specific-emotion candidates first, then same-family to fill (`trap_tier` column); removed that item from §6 open decisions.

- 2026-12-05: PLAN.md rewritten to follow the MP Proposal plus agreed additions (8-phase step-by-step; labels = emotion, situation family, perspective-specific central experience; two 0/1/2 pair ratings; 10 dev + 50 eval drawn pairs; Spearman main metric). Old plan archived at docs/PLAN_v1_archive.md. CLAUDE.md updated to match.

- 2026-12-05: data/song_pool.csv and data/playlist_inventory.csv now match the updated Spotify playlist (70 songs, all `source=playlist`): dropped supplemental s063–s070 (Raitt, Adele ×2, Swift ×2, Halsey, Rihanna, Dua Lipa), added Sienna, ARE WE STILL FRIENDS?, Endlessly, Hootie Frutti, Too Good, When I Was Your Man, What More Can I Say, Roommates as s063–s070. PLAN.md §3.2–3.4 still describe the old supplemental songs.

- 2026-11-25: Regenerated data/song_pool.csv (70 songs: 62 playlist + 8 supplemental, new `source` column) and created data/playlist_inventory.csv (62) from revised PLAN §3.2–3.3. Intended columns left blank (not gold). Old pool from previous PLAN discarded.
- 2026-11-25: Substitution: lyrics will be pasted manually by students (PLAN §3.6 fallback); scripts/load_dali.py not implemented.
- 2026-11-25: CLAUDE.md rewritten to match revised PLAN.md.
- 2026-11-24: Tooling: reasoning-log Stop hook moved to user level (~/.claude/hooks/log_reasoning.py); logs VibeWise checkpoint Q&A to reasonings.md in any project with .vibe-wise/.
- 2026-11-24: Phase A skeleton: .gitignore (lyrics, songs.csv), folders, requirements.txt, data/song_pool.csv (60 songs from PLAN §3.1).
