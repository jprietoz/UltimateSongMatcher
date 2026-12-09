"""Token counts and length check (PLAN §4 steps 2-3).

    python -m src.length_check

Counts tokens with both models' tokenizers before and after dedup, checks every
song (plus the longer Qwen3 instruction) against both input limits, and sets
lyrics_input in data/songs.csv: lyrics_dedup if it fits both, else the longest
opening passage of whole lines that fits both (same passage for every method).
Writes results/length_check.md and results/length_check.json (IDs and counts only).
"""
from __future__ import annotations

import json

import pandas as pd
from transformers import AutoTokenizer

from src.common import DATA, PROMPTS, RESULTS, load_songs, md_table
from src.data import clean_lines

BGE = ("BAAI/bge-m3", "5617a9f61b028005a4858fdac845db406aefb181")
QWEN = ("Qwen/Qwen3-Embedding-0.6B", "97b0c614be4d77ee51c0cef4e5f07c00f9eb65b3")
LIMITS = {
    "bge_m3": (8192, "BAAI/bge-m3 model card (max input 8192 tokens)"),
    "qwen3": (32768, "Qwen3-Embedding-0.6B config.json max_position_embeddings"),
}
PROMPT_FILES = ("qwen3_emotion.txt", "qwen3_situation.txt")


def qwen_prefix(instruction: str) -> str:
    return f"Instruct: {instruction}\nQuery:"


def main() -> None:
    songs = load_songs()
    tok_b = AutoTokenizer.from_pretrained(BGE[0], revision=BGE[1])
    tok_q = AutoTokenizer.from_pretrained(QWEN[0], revision=QWEN[1])

    def n_b(t: str) -> int:
        return len(tok_b(t, add_special_tokens=True)["input_ids"])

    def n_q(t: str) -> int:
        return len(tok_q(t, add_special_tokens=True)["input_ids"])

    special_b = n_b("")
    special_q = n_q("")
    prefixes = [qwen_prefix((PROMPTS / f).read_text().strip()) for f in PROMPT_FILES]
    prompt_tok = max(len(tok_q(p, add_special_tokens=False)["input_ids"]) for p in prefixes)
    # +2 safety for tokenization at the prefix/text boundary
    budget_b = LIMITS["bge_m3"][0] - special_b
    budget_q = LIMITS["qwen3"][0] - special_q - prompt_tok - 2
    budget = min(budget_b, budget_q)

    def fits(text: str) -> bool:
        full_q = max(n_q(p + text) for p in prefixes)
        return n_b(text) <= LIMITS["bge_m3"][0] and full_q <= LIMITS["qwen3"][0]

    rows, shortened, new_input = [], [], []
    for _, r in songs.iterrows():
        raw_clean, _ = clean_lines(r.lyrics_raw)
        before = "\n".join(raw_clean)
        dedup = r.lyrics_dedup
        row = dict(song_id=r.song_id, bge_before=n_b(before), bge_after=n_b(dedup),
                   qwen_before=n_q(before), qwen_after=n_q(dedup))
        if fits(dedup):
            inp = dedup
        else:
            lines = dedup.split("\n")
            k = 0
            for i in range(1, len(lines) + 1):
                if fits("\n".join(lines[:i])):
                    k = i
                else:
                    break
            inp = "\n".join(lines[:k])
            shortened.append(r.song_id)
        row["bge_input"], row["qwen_input"] = n_b(inp), n_q(inp)
        rows.append(row)
        new_input.append(inp)

    songs["lyrics_input"] = new_input
    songs.to_csv(DATA / "songs.csv", index=False)
    df = pd.DataFrame(rows)

    summary = {
        "limits": {"bge_m3": LIMITS["bge_m3"][0], "qwen3": LIMITS["qwen3"][0]},
        "limit_sources": {k: v[1] for k, v in LIMITS.items()},
        "special_tokens": {"bge_m3": special_b, "qwen3": special_q},
        "longest_instruction_prompt_tokens": prompt_tok,
        "budget_tokens": {"bge_m3": budget_b, "qwen3": budget_q, "shared": budget},
        "n_songs": len(df),
        "mean_tokens": {c: round(float(df[c].mean()), 1) for c in
                        ["bge_before", "bge_after", "qwen_before", "qwen_after"]},
        "max_tokens": {c: int(df[c].max()) for c in
                       ["bge_before", "bge_after", "qwen_before", "qwen_after"]},
        "shortened_song_ids": shortened,
        "n_shortened": len(shortened),
    }
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "length_check.json").write_text(json.dumps(summary, indent=2) + "\n")

    m = summary["mean_tokens"]
    md = [
        "# Length check (PLAN steps 2-3)", "",
        "Counts are tokens including special tokens. No lyrics here, only IDs and counts.", "",
        "## Limits used", "",
        f"- bge-m3: {LIMITS['bge_m3'][0]} tokens ({LIMITS['bge_m3'][1]}); special tokens {special_b}; budget {budget_b}.",
        f"- Qwen3-Embedding-0.6B: {LIMITS['qwen3'][0]} tokens ({LIMITS['qwen3'][1]}); special tokens {special_q}; "
        f"longest instruction prefix {prompt_tok} tokens (+2 boundary margin); budget {budget_q}.",
        "", "## Mean tokens per song", "",
        "| tokenizer | before dedup | after dedup |", "|---|---|---|",
        f"| bge-m3 | {m['bge_before']} | {m['bge_after']} |",
        f"| qwen3 | {m['qwen_before']} | {m['qwen_after']} |",
        "", f"Max tokens: {summary['max_tokens']}", "",
        "## Shortened songs", "",
        ", ".join(shortened) if shortened else "none", "",
        "## Per-song token counts", "", md_table(df),
    ]
    (RESULTS / "length_check.md").write_text("\n".join(md) + "\n")
    print(f"{len(df)} songs; shortened: {shortened or 'none'}; means {m}; max {summary['max_tokens']}")


if __name__ == "__main__":
    main()
