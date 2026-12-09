"""BGE-M3 dense embeddings (PLAN step 19): CLS pooling, no instruction, lyrics_input only."""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.common import set_seed
from src.methods.base import cached_embed, cosine_scores

METHOD = "bge_m3"
MODEL = "BAAI/bge-m3"
REVISION = "5617a9f61b028005a4858fdac845db406aefb181"
MAX_SEQ_LENGTH = 8192
DTYPE = "float32"  # fixed explicitly; Qwen3 otherwise loads in bfloat16 on CPU
_model = None


def _load():
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer
        set_seed()
        _model = SentenceTransformer(MODEL, revision=REVISION, device="cpu",
                                     model_kwargs={"dtype": DTYPE})
        _model.max_seq_length = MAX_SEQ_LENGTH
    return _model


def embed(songs_df: pd.DataFrame) -> dict[str, np.ndarray]:
    items = dict(zip(songs_df["song_id"], songs_df["lyrics_input"]))

    def enc(texts):
        return _load().encode(texts, batch_size=1, normalize_embeddings=True, show_progress_bar=False)

    return cached_embed(METHOD, items, MODEL, f"{REVISION}+{DTYPE}", "", enc)


def score_pairs(songs_df: pd.DataFrame, pairs_df: pd.DataFrame) -> pd.Series:
    return cosine_scores(embed(songs_df), pairs_df)
