"""Tests for src.evaluate. All data here is FAKE toy data; no metric is a result."""
import json

import numpy as np
import pandas as pd
import pytest

from src import evaluate as ev


def test_trap_score_ties_and_empty():
    # traps 1,2 vs matches 2,3: comparisons (1<2,1<3,2==2 ->.5,2<3) = (1+1+.5+1)/4
    assert ev.trap_score([1, 2], [2, 3]) == pytest.approx(3.5 / 4)
    assert ev.trap_score([], [1]) != ev.trap_score([], [1])  # NaN
    assert np.isnan(ev.trap_score([1], []))
    assert ev.trap_score([5], [5]) == 0.5


def toy_frame():
    rows = [  # emotion, situation
        (2, 0), (2, 0), (2, 1), (2, 1), (0, 2), (1, 2), (2, 2), (0, 0), (1, 1), (0, 1)]
    df = pd.DataFrame(rows, columns=["emotion", "situation"])
    df["pair_id"] = [f"p{i}" for i in range(len(df))]
    df["predicted_type"] = "X"
    df["trap_tier"] = ""
    df["m"] = df.situation + 0.01 * np.arange(len(df)) * 0  # ties within a rating
    df["const"] = 1.0
    return df


def test_final_category_and_trap_table_empty():
    df = toy_frame()
    cat = ev.final_category(df)
    assert (cat == "BROAD_TRAP").sum() == 2 and (cat == "FINE_TRAP").sum() == 2
    assert (cat == "TRUE_MATCH").sum() == 3
    t = ev.trap_table(df, ["m"])
    assert t.loc[t.category == "BROAD_TRAP", "share_trap_scored_lower"].iloc[0] == 1.0
    assert t.n_true_matches.iloc[0] == 3
    # no true matches -> unavailable
    df2 = df[df.situation != 2]
    t2 = ev.trap_table(df2, ["m"])
    assert t2.share_trap_scored_lower.isna().all()
    # constant scores -> all ties -> 0.5
    assert ev.trap_table(df, ["const"]).share_trap_scored_lower.eq(0.5).all()


def test_summary_perfect_and_constant():
    df = toy_frame()
    df["perfect"] = df.situation.astype(float)
    s = ev.summary_table(df, ["perfect", "const"]).set_index("method")
    assert s.loc["perfect", "spearman_situation"] == pytest.approx(1.0)
    assert np.isnan(s.loc["const", "spearman_situation"])
    assert np.isnan(s.loc["const", "spearman_situation_p"])
    assert np.isnan(s.loc["const", "pearson_emotion"])


def boot_df():
    """40 pairs among 10 FAKE songs."""
    rng = np.random.default_rng(0)
    songs = [f"s{i}" for i in range(10)]
    pa = [(a, b) for i, a in enumerate(songs) for b in songs[i + 1:]][:40]
    y = rng.integers(0, 3, len(pa))
    return pd.DataFrame({"song_a": [a for a, _ in pa], "song_b": [b for _, b in pa],
                         "situation": y, "emotion": rng.integers(0, 3, len(pa)),
                         "a": y + rng.normal(0, 0.5, len(pa)), "b": rng.normal(0, 1, len(pa))})


def test_bootstrap_reproducible_and_contains_observed():
    df = boot_df()
    r1 = ev.bootstrap_diff(df, "a", "b", "situation", n_boot=300)
    r2 = ev.bootstrap_diff(df, "a", "b", "situation", n_boot=300)
    assert r1 == r2
    assert r1["lo"] <= r1["observed"] <= r1["hi"]
    assert r1["observed"] > 0 and r1["share_pos"] > 0.9


def test_song_bootstrap_weights_full_draw_equals_observed():
    """With every song drawn once, the weighted rho equals the plain rho."""
    df = boot_df()
    w = np.ones(len(df), dtype=int)
    assert ev._spearman_w(df.a.to_numpy(float), df.situation.to_numpy(float), w) == \
        pytest.approx(ev.corr(df.a, df.situation)[0])


def test_bootstrap_undefined_dropped():
    df = pd.DataFrame({"song_a": ["s1", "s1", "s2", "s3"], "song_b": ["s2", "s3", "s3", "s4"],
                       "situation": [0, 1, 2, 0], "emotion": [0, 1, 2, 1],
                       "a": [0, 1, 2, 0.5], "b": [1.0] * 4})
    r = ev.bootstrap_diff(df, "a", "b", "situation", n_boot=100)
    assert np.isnan(r["observed"]) and r["dropped"] == 100


def _labels():
    return pd.DataFrame({
        "song_id": ["s1", "s2", "s3", "s4"],
        "emotion": ["Love", "Love", "Desire", "Anger"],
        "emotion_family": ["Affection", "Affection", "Affection", "Hostility"],
        "situation_family": ["UNION", "UNION", "UNION", "UNCLEAR"],
        "central_experience": ["UNION.FOUND", "UNION.FOUND", "UNION.PURSUING", "UNCLEAR.NONE"]})


def test_label_scores_and_unclear_excluded():
    pairs = pd.DataFrame({"pair_id": ["p1", "p2", "p3"], "song_a": ["s1", "s1", "s1"],
                          "song_b": ["s2", "s3", "s4"]})
    s = ev.label_scores(pairs, _labels()).set_index("pair_id")
    assert s.loc["p1"].tolist() == [2, 2]      # same experience, same emotion
    assert s.loc["p2"].tolist() == [1, 1]      # same family, same emotion family
    assert s.loc["p3"].isna().all()            # UNCLEAR song -> excluded


def test_same_artist_collab_and_exclusion_count():
    pool = pd.DataFrame({"song_id": ["s1", "s2", "s3", "s4"],
                         "artist": ["Ariana Grande, Big Sean", "Big Sean", "Adele", "X"]})
    pairs = pd.DataFrame({"pair_id": ["p1", "p2", "p3"], "song_a": ["s1", "s1", "s1"],
                          "song_b": ["s2", "s3", "s4"], "predicted_type": "X", "trap_tier": ""})
    sc = {"m": pd.DataFrame({"pair_id": ["p1", "p2", "p3"], "score": [0.5, 0.2, 0.1]})}
    df, info = ev.build_frame(pairs, _labels(), pool, sc)
    assert df.set_index("pair_id").same_artist.to_dict() == {"p1": True, "p2": False}
    assert info["n_excluded"] == 1 and info["n_songs"] == 3


def test_eval_refuses_on_hash_mismatch(tmp_path):
    prompt = tmp_path / "p.txt"
    prompt.write_text("focus on the situation")
    cfg = tmp_path / "run_config.json"
    cfg.write_text(json.dumps({"prompts_sha256": {"qwen3_sit": "deadbeef"}}))
    with pytest.raises(SystemExit):
        ev.main(["--methods", "qwen3_sit", "--split", "eval"], out_dir=tmp_path / "o",
                run_config=cfg, prompt_files={"qwen3_sit": prompt})
    # missing config also refuses
    with pytest.raises(SystemExit):
        ev.main(["--methods", "qwen3_sit", "--split", "eval"], out_dir=tmp_path / "o",
                run_config=tmp_path / "none.json", prompt_files={"qwen3_sit": prompt})


def test_freeze_hash_matches_run_methods_and_ignores_trailing_newline(tmp_path):
    import hashlib
    f = tmp_path / "p.txt"
    f.write_text("focus on the situation\n")
    frozen = hashlib.sha256("focus on the situation".encode("utf-8")).hexdigest()  # as freeze() writes it
    assert ev.sha256_file(f) == frozen
    f.write_text("focus on the situations\n")
    assert ev.sha256_file(f) != frozen


def test_end_to_end_fake(tmp_path, agreed, fake_pool):
    """FAKE labels and scores through the whole pipeline (dev split needs no freeze)."""
    rng = np.random.default_rng(1)
    from src.pairs import candidates
    ids = sorted(agreed.song_id)[:12]
    pairs = candidates(agreed, ids, dict(zip(fake_pool.song_id, fake_pool.artist)))
    pairs.insert(0, "pair_id", [f"dev_{i:03d}" for i in range(len(pairs))])
    pairs.to_csv(tmp_path / "pairs.csv", index=False)
    agreed.drop(columns="emotion_family").to_csv(tmp_path / "labels.csv", index=False)
    sd = tmp_path / "scores"
    sd.mkdir()
    for m in ("qwen3_sit", "qwen3_emo"):
        pd.DataFrame({"pair_id": pairs.pair_id, "split": "dev", "song_a": pairs.song_a,
                      "song_b": pairs.song_b, "score": rng.random(len(pairs))}).to_csv(sd / f"{m}.csv", index=False)
    out = tmp_path / "out"
    from tests.conftest import FIX
    rc = ev.main(["--methods", "qwen3_sit", "qwen3_emo", "tfidf", "--split", "dev", "--n-boot", "50"],
                 out_dir=out, pairs_path=tmp_path / "pairs.csv", scores_dir=sd,
                 pool_path=FIX / "fake_pool.csv", labels_path=tmp_path / "labels.csv")
    assert rc == 0
    for f in ("summary.csv", "summary.md", "summary_no_same_artist.csv", "bootstrap.md",
              "traps.md", "traps.csv", "rq2.csv", "dev_scores.md",
              "figures/scores_by_situation.png", "figures/scores_by_emotion.png"):
        assert (out / f).exists(), f
    assert "scores derived from agreed song labels" in (out / "summary.md").read_text()
    summ = pd.read_csv(out / "summary.csv")
    assert len(summ) == 2  # tfidf skipped (no file)
    assert summ.situation_ci95_low.notna().all()
