"""TF-IDF baseline (PLAN step 18): no stopwords, one-letter words kept, fit on dev songs only."""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

from src.common import load_splits
from src.methods.base import cosine_scores

CONFIG = dict(lowercase=True, stop_words=None, token_pattern=r"(?u)\b\w+\b",
              fit_on="dev songs only", text_column="lyrics_input")


def _vectorizer() -> TfidfVectorizer:
    return TfidfVectorizer(lowercase=CONFIG["lowercase"], stop_words=CONFIG["stop_words"],
                           token_pattern=CONFIG["token_pattern"])


def _texts(songs_df: pd.DataFrame) -> pd.Series:
    return songs_df.set_index("song_id")["lyrics_input"]


def score_pairs(songs_df: pd.DataFrame, pairs_df: pd.DataFrame, fit_ids=None) -> pd.Series:
    if fit_ids is None:
        fit_ids = load_splits()["dev"]
    texts = _texts(songs_df)
    vec = _vectorizer().fit(texts.loc[list(fit_ids)])
    X = vec.transform(texts)  # rows may be all-zero if no vocabulary overlap
    dense = {sid: X[i].toarray().ravel() for i, sid in enumerate(texts.index)}
    return cosine_scores(dense, pairs_df)


def vocab_coverage(songs_df: pd.DataFrame, fit_ids, eval_ids) -> dict:
    texts = _texts(songs_df)
    vec = _vectorizer().fit(texts.loc[list(fit_ids)])
    vocab = set(vec.vocabulary_)
    analyzer = vec.build_analyzer()
    toks = [t for sid in eval_ids for t in analyzer(texts.loc[sid])]
    types = set(toks)
    return dict(
        vocab_size=len(vocab), n_eval_tokens=len(toks), n_eval_types=len(types),
        token_coverage=(sum(t in vocab for t in toks) / len(toks)) if toks else float("nan"),
        type_coverage=(len(types & vocab) / len(types)) if types else float("nan"),
    )
