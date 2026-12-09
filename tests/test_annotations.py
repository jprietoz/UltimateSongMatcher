import pandas as pd

from src.validate_annotations import validate_labels

IDS = [f"F{i:03d}" for i in range(1, 31)]


def check(df, scheme, ids=IDS):
    emo, sit = scheme
    return validate_labels(df, emo, sit, ids)


def test_valid_file_accepted_and_family_derived(labels_a, scheme):
    out, errs = check(labels_a, scheme)
    assert errs == []
    emo, _ = scheme
    fam = dict(zip(emo.emotion, emo.emotion_family))
    assert all(out.emotion_family == out.emotion.map(fam))
    assert out.loc[out.song_id == "F001", "emotion_family"].iloc[0] == "Sorrow"


def test_both_fake_annotators_valid(labels_a, labels_b, scheme):
    for df in (labels_a, labels_b):
        assert check(df, scheme)[1] == []


def test_emotion_case_insensitive_and_normalized(labels_a, scheme):
    labels_a.loc[0, "emotion"] = "  lONGING "
    out, errs = check(labels_a, scheme)
    assert errs == []
    assert out.loc[0, "emotion"] == "Longing"
    assert out.loc[0, "emotion_family"] == "Sorrow"


def test_unknown_emotion_rejected(labels_a, scheme):
    labels_a.loc[0, "emotion"] = "Euphoria"
    _, errs = check(labels_a, scheme)
    assert any("unknown emotion" in e and "F001" in e for e in errs)


def test_unknown_family_rejected(labels_a, scheme):
    labels_a.loc[0, "situation_family"] = "NOPE"
    _, errs = check(labels_a, scheme)
    assert any("unknown situation_family" in e for e in errs)


def test_unknown_experience_rejected(labels_a, scheme):
    labels_a.loc[0, "central_experience"] = "SEPARATION.NOPE"
    _, errs = check(labels_a, scheme)
    assert any("unknown central_experience" in e for e in errs)


def test_experience_not_in_family_rejected(labels_a, scheme):
    labels_a.loc[0, "situation_family"] = "BETRAYAL"
    labels_a.loc[0, "central_experience"] = "SEPARATION.MOVED_ON"
    _, errs = check(labels_a, scheme)
    assert any("is not in family" in e for e in errs)


def test_missing_song_rejected(labels_a, scheme):
    _, errs = check(labels_a.iloc[1:], scheme)
    assert any("missing songs" in e and "F001" in e for e in errs)


def test_extra_song_rejected(labels_a, scheme):
    extra = labels_a.iloc[[0]].assign(song_id="F999")
    _, errs = check(pd.concat([labels_a, extra]), scheme)
    assert any("unknown song_id" in e and "F999" in e for e in errs)


def test_duplicate_song_rejected(labels_a, scheme):
    _, errs = check(pd.concat([labels_a, labels_a.iloc[[3]]]), scheme)
    assert any("duplicate" in e and "F004" in e for e in errs)


def test_missing_columns_reported(labels_a, scheme):
    _, errs = check(labels_a.drop(columns=["emotion"]), scheme)
    assert errs and "missing columns" in errs[0]


def test_blank_values_rejected(labels_a, scheme):
    labels_a.loc[0, ["emotion", "central_experience"]] = ""
    _, errs = check(labels_a, scheme)
    assert len(errs) >= 2


def test_input_not_mutated(labels_a, scheme):
    before = labels_a.copy()
    labels_a.loc[0, "emotion"] = "hurt"
    before = labels_a.copy()
    check(labels_a, scheme)
    pd.testing.assert_frame_equal(labels_a, before)
