import numpy as np
import pandas as pd

from src.methods import tfidf
from src.methods.base import cached_embed, cosine_scores, l2_normalize, write_scores

SONGS = pd.DataFrame({
    "song_id": ["t1", "t2", "t3", "t4"],
    "lyrics_input": [
        "I do not love you and she knows me",
        "you left me and I am not fine",
        "she sings about zebra stripes",
        "xylophone xylophone I you",
    ],
})
PAIRS = pd.DataFrame({"pair_id": ["p1", "p2", "p3"], "song_a": ["t1", "t3", "t2"],
                      "song_b": ["t2", "t1", "t3"]})


def swapped(p):
    q = p.copy()
    q["song_a"], q["song_b"] = p["song_b"], p["song_a"]
    return q


def test_cosine_symmetric():
    rng = np.random.default_rng(0)
    vecs = {s: rng.normal(size=16) for s in SONGS.song_id}
    assert (cosine_scores(vecs, PAIRS) == cosine_scores(vecs, swapped(PAIRS))).all()
    assert abs(np.linalg.norm(l2_normalize(vecs["t1"])) - 1) < 1e-12


def test_tfidf_symmetric():
    s1 = tfidf.score_pairs(SONGS, PAIRS, fit_ids=["t1", "t2", "t3"])
    s2 = tfidf.score_pairs(SONGS, swapped(PAIRS), fit_ids=["t1", "t2", "t3"])
    assert (s1.values == s2.values).all()
    assert s1.index.equals(PAIRS.index) and s1.name == "score"


def test_tfidf_keeps_function_words():
    vec = tfidf._vectorizer().fit(SONGS["lyrics_input"])
    for w in ["i", "not", "you", "me", "she"]:
        assert w in vec.vocabulary_


def test_tfidf_fit_on_dev_only_and_coverage():
    dev = ["t1", "t2", "t3"]
    vec = tfidf._vectorizer().fit(SONGS.set_index("song_id").loc[dev, "lyrics_input"])
    assert "xylophone" not in vec.vocabulary_
    cov = tfidf.vocab_coverage(SONGS, dev, ["t4"])
    # tokens: xylophone x2, i, you -> 2 of 4 in vocab; types: 3, 2 in vocab
    assert cov["n_eval_tokens"] == 4 and cov["token_coverage"] == 0.5
    assert abs(cov["type_coverage"] - 2 / 3) < 1e-12


def test_cache_recomputes_on_change(tmp_path):
    calls = []

    def enc(texts):
        calls.append(list(texts))
        return np.ones((len(texts), 3))

    kw = dict(model="m", revision="r", encode_fn=enc, cache_dir=tmp_path)
    cached_embed("x", {"a": "one", "b": "two"}, instruction="i", **kw)
    cached_embed("x", {"a": "one", "b": "two"}, instruction="i", **kw)
    assert len(calls) == 1
    cached_embed("x", {"a": "one", "b": "changed"}, instruction="i", **kw)
    assert calls[-1] == ["changed"]
    cached_embed("x", {"a": "one", "b": "changed"}, instruction="j", **kw)
    assert calls[-1] == ["one", "changed"]


def test_write_scores_replaces_split(tmp_path):
    p = PAIRS.copy()
    write_scores("m", p, pd.Series([0.1, 0.2, 0.3]), "dev", out_dir=tmp_path)
    write_scores("m", p, pd.Series([0.4, 0.5, 0.6]), "eval", out_dir=tmp_path)
    write_scores("m", p, pd.Series([0.7, 0.8, 0.9]), "dev", out_dir=tmp_path)
    df = pd.read_csv(tmp_path / "m.csv")
    assert list(df.columns) == ["pair_id", "split", "song_a", "song_b", "score"]
    assert (df[df.split == "dev"].score == [0.7, 0.8, 0.9]).all() and (df.split == "eval").sum() == 3
