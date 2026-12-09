"""End-to-end smoke test on FAKE data (PLAN §9). Metrics here are never reported.

Runs split -> candidates -> draw -> TF-IDF + fake scorers -> evaluate, all in tmp_path.
"""
import json

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from src import evaluate
from src.methods import tfidf
from src.methods.base import write_scores
from src.pairs import assign_ids, candidates, draw
from src.splits import make_split

from tests.conftest import FIX


def _fake_rating(a, b, level, fam):
    return 2 if a[level] == b[level] else (1 if a[fam] == b[fam] else 0)


def test_pipeline_end_to_end(tmp_path, agreed, fake_pool):
    split = make_split(agreed, n_dev=8, n_iter=500)
    assert not set(split["dev"]) & set(split["eval"])

    artist_of = dict(zip(fake_pool.song_id, fake_pool.artist))
    cands = candidates(agreed, split["eval"], artist_of)
    drawn, _ = draw(cands, {t: 6 for t in ["SAME_BOTH", "SAME_SIT_DIFF_EMO", "FINE_TRAP",
                                            "BROAD_TRAP", "DIFF_BOTH"]})
    pairs = assign_ids(drawn, "eval")
    assert len(pairs) >= 10
    pairs_path = tmp_path / "pairs_eval.csv"
    pairs.to_csv(pairs_path, index=False)

    # FAKE gold ratings, derived mechanically from the fake labels (smoke test only).
    lab = agreed.set_index("song_id").to_dict("index")
    gold = pd.DataFrame([dict(pair_id=r.pair_id,
                              situation=_fake_rating(lab[r.song_a], lab[r.song_b],
                                                     "central_experience", "situation_family"),
                              emotion=_fake_rating(lab[r.song_a], lab[r.song_b],
                                                   "emotion", "emotion_family"))
                         for r in pairs.itertuples()])
    gold.loc[0, "situation"] = None  # one unresolved pair
    gold_path = tmp_path / "pair_gold_eval.csv"
    gold.to_csv(gold_path, index=False)

    # FAKE song texts and scores.
    rng = np.random.default_rng(0)
    words = [f"w{i}" for i in range(40)] + ["i", "not", "you"]
    songs = pd.DataFrame(dict(song_id=fake_pool.song_id,
                              lyrics_input=[" ".join(rng.choice(words, 30)) for _ in fake_pool.song_id]))
    scores_dir = tmp_path / "scores"
    s = tfidf.score_pairs(songs, pairs, fit_ids=split["dev"])
    write_scores("tfidf", pairs, s, "eval", scores_dir)
    g = gold.set_index("pair_id").reindex(pairs.pair_id)
    sit = g.situation.fillna(0).to_numpy(float)
    write_scores("qwen3_sit", pairs, pd.Series(sit + rng.normal(0, .5, len(pairs))), "eval", scores_dir)
    write_scores("qwen3_emo", pairs, pd.Series(rng.normal(0, 1, len(pairs))), "eval", scores_dir)

    prompts = {}
    for m in ("qwen3_sit", "qwen3_emo"):
        prompts[m] = tmp_path / f"{m}.txt"
        prompts[m].write_text(f"FAKE instruction {m}")
    cfg = tmp_path / "run_config.json"
    cfg.write_text(json.dumps({"prompts_sha256": {m: evaluate.sha256_file(p)
                                                  for m, p in prompts.items()}}))
    labels_path = tmp_path / "song_labels.csv"
    agreed.drop(columns="emotion_family").to_csv(labels_path, index=False)

    out = tmp_path / "out"
    rc = evaluate.main(["--methods", "tfidf", "qwen3_sit", "qwen3_emo", "--n-boot", "200"],
                       out_dir=out, pairs_path=pairs_path, gold_path=gold_path,
                       scores_dir=scores_dir, pool_path=FIX / "fake_pool.csv",
                       labels_path=labels_path, run_config=cfg, prompt_files=prompts)
    assert rc == 0
    for f in ("summary.csv", "summary.md", "summary_no_same_artist.csv", "bootstrap.md",
              "traps.md", "traps.csv", "rq2.csv", "figures/scores_by_situation.png",
              "figures/scores_by_emotion.png"):
        assert (out / f).exists(), f

    summ = pd.read_csv(out / "summary.csv").set_index("method")
    resolved = g.dropna()
    sc = pd.read_csv(scores_dir / "qwen3_sit.csv").set_index("pair_id").score
    ref = spearmanr(sc.loc[resolved.index], resolved.situation)
    assert summ.loc["qwen3_sit", "n_pairs"] == len(resolved)
    assert np.isclose(summ.loc["qwen3_sit", "spearman_situation"], ref.statistic)
    assert np.isclose(summ.loc["qwen3_sit", "spearman_situation_p"], ref.pvalue)
