# Qwen3 instruction prompts

`qwen3_emotion.txt` and `qwen3_situation.txt` hold the dev-check winners (2026-12-14,
`python -m src.tune_prompts --adopt`; see `candidates/` and `results/dev_tuning.md`). They are
chosen on the dev pairs only (PLAN step 21); the final text and its sha256 are
then frozen in `results/run_config.json` before any eval scoring. No changes after that.

Each file is a single line. It is inserted as `Instruct: <line>\nQuery:` before the lyrics
(Qwen3-Embedding model-card format). Both songs in a pair get the same instruction.
