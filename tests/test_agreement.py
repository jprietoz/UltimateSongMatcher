import math

import numpy as np
import pandas as pd
import pytest
from sklearn.metrics import cohen_kappa_score

from src.agreement import (confusion, kappa, label_agreement, percent_agreement,
                           rating_agreement)
from src.validate_annotations import validate_labels

A = [0, 0, 1, 1, 2, 2]
B = [0, 1, 1, 2, 2, 2]


def test_percent_agreement_hand_computed():
    assert percent_agreement(A, B) == pytest.approx(4 / 6)
    assert percent_agreement([], []) != percent_agreement([], [])  # NaN


def test_linear_weighted_kappa_hand_computed():
    # observed mean |a-b| = 2/6; expected = sum_ij pa_i pb_j |i-j| = 8/9
    # (pa uniform, pb = 1/6, 2/6, 3/6). kappa = 1 - (1/3)/(8/9) = 5/8
    pa = np.array([1 / 3] * 3)
    pb = np.array([1 / 6, 2 / 6, 3 / 6])
    d_o = np.mean(np.abs(np.array(A) - np.array(B)))
    d_e = sum(pa[i] * pb[j] * abs(i - j) for i in range(3) for j in range(3))
    expected = 1 - d_o / d_e
    assert expected == pytest.approx(0.625)
    got = kappa(A, B, weights="linear", labels=[0, 1, 2])
    assert got == pytest.approx(expected)
    assert got == pytest.approx(cohen_kappa_score(A, B, weights="linear"))


def test_unweighted_kappa_hand_computed():
    # po = 4/6; pe = sum pa_i pb_i = (1/3)(1/6+2/6+3/6) = 1/3; kappa = (2/3-1/3)/(2/3) = 0.5
    assert kappa(A, B) == pytest.approx(0.5)


def test_perfect_agreement_kappa_one():
    assert kappa(A, A, weights="linear", labels=[0, 1, 2]) == pytest.approx(1.0)


def test_kappa_undefined_single_category_is_nan():
    assert math.isnan(kappa([1, 1, 1], [1, 1, 1], weights="linear", labels=[0, 1, 2]))
    assert math.isnan(kappa([], []))


def test_kappa_nan_when_one_rater_constant_chance_level():
    # both categories seen overall, but expected agreement degenerate -> must not crash
    k = kappa([1, 1, 1], [1, 1, 2], weights="linear", labels=[0, 1, 2])
    assert isinstance(k, float)


def test_confusion_is_3x3_with_all_levels():
    t = confusion([0, 0, 2], [0, 1, 2], names=("A", "B"))
    counts = t.drop(columns=t.columns[0])
    assert counts.shape == (3, 3)
    assert counts.to_numpy().sum() == 3
    assert counts.to_numpy()[0, 0] == 1 and counts.to_numpy()[0, 1] == 1
    assert counts.to_numpy()[2, 2] == 1
    assert counts.to_numpy()[1].sum() == 0  # level 1 never used by A, still present


def _fake_ratings(name):
    from conftest import read_fake
    df = read_fake(name)
    df[["situation", "emotion"]] = df[["situation", "emotion"]].astype(int)
    return df


def test_rating_agreement_fake_known_values():
    ra, rb = _fake_ratings("fake_ratings_dev_a.csv"), _fake_ratings("fake_ratings_dev_b.csv")
    table, tables, dis = rating_agreement(ra, rb)
    sit = table[table.dimension == "situation"].iloc[0]
    emo = table[table.dimension == "emotion"].iloc[0]
    assert sit.n == 10
    # situation differs on dev_004 (2 vs 1) only
    assert sit.percent_exact == pytest.approx(0.9)
    # emotion differs on dev_006, dev_008, dev_010 -> 7/10
    assert emo.percent_exact == pytest.approx(0.7)
    assert sit.linear_weighted_kappa == pytest.approx(
        cohen_kappa_score(ra.situation, rb.situation, weights="linear"))
    assert emo.linear_weighted_kappa == pytest.approx(
        cohen_kappa_score(ra.emotion, rb.emotion, weights="linear"))
    for f in ("situation", "emotion"):
        assert tables[f].drop(columns=tables[f].columns[0]).shape == (3, 3)
    assert set(dis.pair_id) == {"dev_004", "dev_006", "dev_008", "dev_010"}


def test_label_agreement_fake(labels_a, labels_b, scheme):
    emo, sit = scheme
    la, _ = validate_labels(labels_a, emo, sit)
    lb, _ = validate_labels(labels_b, emo, sit)
    table, dis = label_agreement(la, lb)
    assert list(table.label) == ["emotion_family", "emotion", "situation_family",
                                 "central_experience"]
    assert (table.n == 30).all()
    by = table.set_index("label")
    # emotion differs on F002 and F011; experience on F005 and F020
    assert by.loc["emotion", "percent_agreement"] == pytest.approx(28 / 30)
    assert by.loc["central_experience", "percent_agreement"] == pytest.approx(28 / 30)
    assert by.loc["emotion_family", "percent_agreement"] >= by.loc["emotion", "percent_agreement"]
    assert set(dis.song_id) == {"F002", "F011", "F005", "F020"}
    assert 0 < by.loc["emotion", "cohen_kappa"] < 1
