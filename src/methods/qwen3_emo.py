"""qwen3_emo: Qwen3-Embedding-0.6B with the prompts/qwen3_emotion.txt instruction."""
from __future__ import annotations

from src.methods import qwen3emb

METHOD = "qwen3_emo"
PROMPT_FILE = "qwen3_emotion.txt"


def instruction() -> str:
    return qwen3emb.load_instruction(PROMPT_FILE)


def embed(songs_df):
    return qwen3emb.embed(songs_df, instruction(), METHOD)


def score_pairs(songs_df, pairs_df):
    return qwen3emb.score_with(songs_df, pairs_df, instruction(), METHOD)
