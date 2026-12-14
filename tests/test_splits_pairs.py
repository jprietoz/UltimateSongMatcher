import itertools

import pandas as pd
import pytest

from src.common import PAIR_TYPES, same_artist
from src.pairs import candidates, predicted_type, trap_tier
from src.splits import make_split


# ---------------------------------------------------------------- splits
def test_split_sizes_and_disjoint(agreed):
    s = make_split(agreed, n_dev=10, n_iter=300)
    assert len(s["dev"]) == 10 and len(s["eval"]) == 20
    assert s["n_dev"] == 10 and s["n_eval"] == 20
    assert not set(s["dev"]) & set(s["eval"])
    assert set(s["dev"]) | set(s["eval"]) == set(agreed.song_id)


def test_split_reproducible_seed13(agreed):
    a = make_split(agreed, n_dev=10, n_iter=200)
    b = make_split(agreed, n_dev=10, n_iter=200)
    assert a == b and a["seed"] == 13
    c = make_split(agreed, n_dev=10, n_iter=200, seed=14)
    assert c["dev"] != a["dev"]


def test_split_row_order_independent(agreed):
    a = make_split(agreed, n_dev=10, n_iter=200)
    b = make_split(agreed.sample(frac=1, random_state=0), n_dev=10, n_iter=200)
    assert a["dev"] == b["dev"]


def test_split_spreads_families(agreed):
    s = make_split(agreed, n_dev=10, n_iter=3000)
    lab = agreed.set_index("song_id")
    for col in ("emotion_family", "situation_family"):
        for v, n in lab[col].value_counts().items():
            d = int((lab.loc[s["dev"], col] == v).sum())
            assert abs(d - n * 10 / 30) <= 1.5, (col, v, d, n)


# ------------------------------------------------------- predicted types
def L(emo_fam, sit_fam, exp, emo="X"):
    return dict(emotion=emo, emotion_family=emo_fam, situation_family=sit_fam,
                central_experience=exp)


S1 = ("SEPARATION", "SEPARATION.STILL_ATTACHED")
S2 = ("SEPARATION", "SEPARATION.MOVED_ON")
B1 = ("BETRAYAL", "BETRAYAL.LIED_TO")


@pytest.mark.parametrize("a,b,expected", [
    (L("Sorrow", *S1), L("Sorrow", *S1), "SAME_BOTH"),
    (L("Sorrow", *S1), L("Hostility", *S1), "SAME_SIT_DIFF_EMO"),
    (L("Sorrow", *S1), L("Sorrow", *S2), "FINE_TRAP"),
    (L("Sorrow", *S1), L("Sorrow", *B1), "BROAD_TRAP"),
    (L("Sorrow", *S1), L("Hostility", *B1), "DIFF_BOTH"),
    (L("Sorrow", *S1), L("Hostility", *S2), None),  # NONE case
])
def test_predicted_type(a, b, expected):
    assert predicted_type(a, b) == expected
    assert predicted_type(b, a) == expected  # symmetric


def test_all_five_types_covered():
    got = {predicted_type(L("Sorrow", *S1), L("Sorrow", *S1)),
           predicted_type(L("Sorrow", *S1), L("Hostility", *S1)),
           predicted_type(L("Sorrow", *S1), L("Sorrow", *S2)),
           predicted_type(L("Sorrow", *S1), L("Sorrow", *B1)),
           predicted_type(L("Sorrow", *S1), L("Hostility", *B1))}
    assert got == set(PAIR_TYPES)


def test_unclear_songs_get_no_type():
    u = L("Sorrow", "UNCLEAR", "UNCLEAR.NONE")
    for other in (L("Sorrow", *S1), L("Hostility", *B1), u):
        assert predicted_type(u, other) is None
        assert predicted_type(other, u) is None


def test_trap_tier():
    a = L("Sorrow", *S1, emo="Longing")
    same_emo = L("Sorrow", *S2, emo="Longing")
    same_fam = L("Sorrow", *S2, emo="Sadness")
    assert trap_tier(a, same_emo, "FINE_TRAP") == "emotion"
    assert trap_tier(a, same_fam, "FINE_TRAP") == "family"
    assert trap_tier(a, L("Sorrow", *B1, emo="Longing"), "BROAD_TRAP") == "emotion"
    assert trap_tier(a, L("Sorrow", *B1, emo="Sadness"), "BROAD_TRAP") == "family"
    assert trap_tier(a, a, "SAME_BOTH") == ""
    assert trap_tier(a, a, None) == ""


# ------------------------------------------------------------ same artist
def test_same_artist_collaborations():
    assert same_artist("Ariana Grande, Big Sean", "Big Sean")
    assert same_artist("Big Sean", "Ariana Grande, Big Sean")
    assert same_artist("big sean ", "BIG SEAN")
    assert not same_artist("Ariana Grande", "Big Sean")
    assert not same_artist("", "")


# ------------------------------------------------------------- candidates
def test_candidates_within_ids_and_count(agreed, fake_pool):
    artist_of = dict(zip(fake_pool.song_id, fake_pool.artist))
    ids = list(agreed.song_id)
    c = candidates(agreed, ids, artist_of)
    assert len(c) == 30 * 29 // 2
    assert set(c.song_a) | set(c.song_b) <= set(ids)
    assert not (c.song_a == c.song_b).any()
    assert not c.duplicated(["song_a", "song_b"]).any()
    sub = ids[:10]
    c2 = candidates(agreed, sub, artist_of)
    assert len(c2) == 45
    assert set(c2.song_a) | set(c2.song_b) <= set(sub)
    assert set(c.predicted_type) <= set(PAIR_TYPES) | {"NONE"}
    # pairs with the UNCLEAR song F030 are NONE
    assert (c[(c.song_a == "F030") | (c.song_b == "F030")].predicted_type == "NONE").all()


def test_candidates_same_artist_flag_collab(agreed, fake_pool):
    artist_of = dict(zip(fake_pool.song_id, fake_pool.artist))
    c = candidates(agreed, ["F002", "F007", "F008", "F003"], artist_of)
    flag = {(r.song_a, r.song_b): r.same_artist for r in c.itertuples()}
    assert flag[("F002", "F007")]   # B vs "A, B"
    assert flag[("F007", "F008")]   # "A, B" vs B
    assert flag[("F002", "F008")]   # B vs B
    assert not flag[("F003", "F008")]
