"""Shared Qwen3-Embedding code for qwen3_emo / qwen3_sit (PLAN step 20)."""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.common import PROMPTS, set_seed
from src.methods.base import cached_embed, cosine_scores

MODEL = "Qwen/Qwen3-Embedding-0.6B"
REVISION = "97b0c614be4d77ee51c0cef4e5f07c00f9eb65b3"
MAX_SEQ_LENGTH = 32768
DTYPE = "float32"  # fixed explicitly; Qwen3 otherwise loads in bfloat16 on CPU
_model = None


def load_instruction(prompt_file: str) -> str:
    return (PROMPTS / prompt_file).read_text(encoding="utf-8").strip()


def prompt_string(instruction: str) -> str:
    return f"Instruct: {instruction}\nQuery:"


def _load():
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer
        set_seed()
        _model = SentenceTransformer(MODEL, revision=REVISION, device="cpu",
                                     model_kwargs={"dtype": DTYPE})
        _model.max_seq_length = MAX_SEQ_LENGTH
    return _model


def embed(songs_df: pd.DataFrame, instruction: str, method: str) -> dict[str, np.ndarray]:
    items = dict(zip(songs_df["song_id"], songs_df["lyrics_input"]))
    prompt = prompt_string(instruction)

    def enc(texts):
        return _load().encode(texts, prompt=prompt, batch_size=1, normalize_embeddings=True,
                              show_progress_bar=False)

    return cached_embed(method, items, MODEL, f"{REVISION}+{DTYPE}", instruction, enc)


def score_with(songs_df, pairs_df, instruction, method) -> pd.Series:
    return cosine_scores(embed(songs_df, instruction, method), pairs_df)
