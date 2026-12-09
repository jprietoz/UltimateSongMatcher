"""PRELIMINARY test run on partially labeled songs (not a study result).

    python -m src.preliminary [--labels data/annotations/labels_jocelyn_partial.csv]

There are no hand pair ratings yet, so this uses a LABEL PROXY on every pair
of the labeled songs: situation proxy 2 = same central experience, 1 = same
family, 0 = different family; emotion proxy 2 = same emotion, 1 = same
emotion family, 0 = different family. The real study uses hand ratings judged
from the lyrics (PLAN §2.2), so these numbers are only a sanity check.
Labels come from one annotator. TF-IDF is fit on the labeled songs themselves
(there is no dev split yet). Prompts are the DRAFT wordings and must not be
tuned on these songs unless they become the dev set.

Writes everything to results/preliminary/ (never to data/annotations/).
"""
from __future__ import annotations

import argparse
import itertools
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from src import evaluate
from src.common import ANN, RESULTS, load_pool, load_songs, md_table, pair_id
from src.methods import bge_m3, qwen3_emo, qwen3_sit, tfidf
from src.methods.base import write_scores
from src.pairs import candidates
from src.validate_annotations import load_labels

OUT = RESULTS / "preliminary"
METHODS = ["tfidf", "bge_m3", "qwen3_emo", "qwen3_sit"]
BANNER = ("> **PRELIMINARY.** {n} songs labeled by one annotator; ratings are a LABEL PROXY, "
          "not hand ratings; not a study result.")


def proxy(a: dict, b: dict, fine: str, broad: str) -> int:
    return 2 if a[fine] == b[fine] else (1 if a[broad] == b[broad] else 0)


def retrieval(vecs: dict[str, np.ndarray], lab: pd.DataFrame) -> dict:
    """Top-1 nearest neighbour hit rates vs chance (random other song)."""
    ids = list(lab.index)
    X = np.stack([vecs[i] for i in ids])
    S = X @ X.T
    np.fill_diagonal(S, -np.inf)
    nn = [ids[j] for j in S.argmax(1)]
    out = {}
    for col in ("central_experience", "situation_family", "emotion", "emotion_family"):
        v = lab[col].to_numpy()
        hit = np.mean([lab.at[i, col] == lab.at[n, col] for i, n in zip(ids, nn)])
        chance = np.mean([(v == v[k]).sum() - 1 for k in range(len(v))]) / (len(v) - 1)
        out[col] = (hit, chance)
    return out


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--labels", default=str(ANN / "labels_jocelyn_partial.csv"))
    p.add_argument("--n-boot", type=int, default=10000)
    args = p.parse_args(argv)

    lab = load_labels(Path(args.labels))
    ids = sorted(lab.song_id)
    songs = load_songs()
    songs = songs[songs.song_id.isin(ids)].reset_index(drop=True)
    pool = load_pool()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "scores").mkdir(exist_ok=True)

    # all pairs + predicted types (for the trap cross-tab)
    pairs = candidates(lab, ids, dict(zip(pool.song_id, pool.artist)))
    pairs.insert(0, "pair_id", [pair_id("prelim", i + 1) for i in range(len(pairs))])
    pairs["predicted_type"] = pairs.predicted_type.replace("NONE", "")
    pairs_path = OUT / "pairs.csv"
    pairs.drop(columns="same_artist").to_csv(pairs_path, index=False)

    L = lab.set_index("song_id").to_dict("index")
    gold = pd.DataFrame([dict(
        pair_id=r.pair_id,
        situation=proxy(L[r.song_a], L[r.song_b], "central_experience", "situation_family"),
        emotion=proxy(L[r.song_a], L[r.song_b], "emotion", "emotion_family"))
        for r in pairs.itertuples()])
    gold_path = OUT / "proxy_ratings.csv"
    gold.to_csv(gold_path, index=False)

    vecs = {}
    scorers = {"tfidf": lambda: tfidf.score_pairs(songs, pairs, fit_ids=ids),
               "bge_m3": lambda: bge_m3.score_pairs(songs, pairs),
               "qwen3_emo": lambda: qwen3_emo.score_pairs(songs, pairs),
               "qwen3_sit": lambda: qwen3_sit.score_pairs(songs, pairs)}
    for m in METHODS:
        write_scores(m, pairs, scorers[m](), "dev", OUT / "scores")
    vecs["bge_m3"] = bge_m3.embed(songs)
    vecs["qwen3_emo"] = qwen3_emo.embed(songs)
    vecs["qwen3_sit"] = qwen3_sit.embed(songs)
    from sklearn.preprocessing import normalize
    v = tfidf._vectorizer().fit(songs.lyrics_input)
    T = normalize(v.transform(songs.lyrics_input)).toarray()
    vecs["tfidf"] = dict(zip(songs.song_id, T))

    evaluate.main(["--methods", *METHODS, "--split", "dev", "--n-boot", str(args.n_boot)],
                  out_dir=OUT, pairs_path=pairs_path, gold_path=gold_path,
                  scores_dir=OUT / "scores", labels_path=Path(args.labels))

    # nearest-neighbour retrieval view (song level)
    labi = lab.set_index("song_id").loc[ids]
    rows = []
    for m in METHODS:
        r = retrieval(vecs[m], labi)
        rows.append({"method": m, **{f"{k}": f"{h:.2f} (chance {c:.2f})" for k, (h, c) in r.items()}})
    dist = [f"- {c}: " + ", ".join(f"{k} {n}" for k, n in labi[c].value_counts().items())
            for c in ("situation_family", "emotion_family")]
    md = ["# Preliminary run", "", BANNER.format(n=len(ids)), "",
          f"Songs: {', '.join(ids)}. Pairs: {len(pairs)} (all pairs of these songs).", "",
          "## Label distribution", "", *dist, "",
          "## Top-1 nearest neighbour: share of songs whose most similar song shares the label",
          "", md_table(pd.DataFrame(rows)), "",
          "Chance = expected share if the neighbour were a random other song.", "",
          "See summary.md (Spearman vs proxy ratings), bootstrap.md, traps.md, figures/."]
    (OUT / "README.md").write_text("\n".join(md) + "\n")
    for f in OUT.glob("*.md"):
        if f.name != "README.md":
            t = f.read_text()
            t = (t.replace("(each song appears in up to 3 pairs)",
                           f"(here each song appears in {len(ids) - 1} pairs)")
                  .replace("probably somewhat too narrow", "too narrow, likely by a lot")
                  .replace("agreed ratings", "label-proxy ratings"))
            if not t.startswith("> **PRELIMINARY"):
                t = BANNER.format(n=len(ids)) + "\n\n" + t
            f.write_text(t)
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    sys.exit(main())
