import pandas as pd

from src.import_form import convert
from src.validate_annotations import validate_labels

SEP = "Separation (no stated cause) — Still attached [SEPARATION.STILL_ATTACHED]"
BET = "Betrayal & Replacement — Being lied to [BETRAYAL.LIED_TO]"


def form():
    cols = ["Timestamp", "Annotator"]
    for s in ("F001", "F002"):
        cols += [f"{s} · Emotion", f"{s} · Central experience", f"{s} · Note (optional)"]
    rows = [
        ["2026/03/01 10:00:00", "Jocelyn", "Sorrow — Regret", SEP, "first", "Anger", BET, ""],
        ["2026/03/02 09:00:00", "Themis", "Sorrow — Sadness", SEP, "", "Resentment", BET, "n"],
        # later resubmission by Jocelyn wins
        ["2026/03/03 12:00:00", "Jocelyn", "Sorrow — Longing", BET, "second", "Anger", SEP, ""],
    ]
    return pd.DataFrame(rows, columns=cols)


def test_convert_shape_and_values():
    out = convert(form())
    assert set(out) == {"jocelyn", "themis"}
    t = out["themis"].set_index("song_id")
    assert list(out["themis"].columns) == ["song_id", "emotion", "situation_family",
                                          "central_experience", "note"]
    assert t.loc["F001", "emotion"] == "Sadness"
    assert t.loc["F001", "central_experience"] == "SEPARATION.STILL_ATTACHED"
    assert t.loc["F001", "situation_family"] == "SEPARATION"
    assert t.loc["F002", "central_experience"] == "BETRAYAL.LIED_TO"
    assert t.loc["F002", "note"] == "n"


def test_latest_submission_wins():
    j = convert(form())["jocelyn"].set_index("song_id")
    assert j.loc["F001", "emotion"] == "Longing"
    assert j.loc["F001", "central_experience"] == "BETRAYAL.LIED_TO"
    assert j.loc["F001", "note"] == "second"
    assert j.loc["F002", "central_experience"] == "SEPARATION.STILL_ATTACHED"


def test_converted_output_validates(scheme):
    emo, sit = scheme
    for df in convert(form()).values():
        _, errs = validate_labels(df, emo, sit, ["F001", "F002"])
        assert errs == []


def test_missing_answers_become_invalid_not_crash(scheme):
    f = form().iloc[[1]].copy()
    f["F002 · Central experience"] = ""
    out = convert(f)["themis"]
    _, errs = validate_labels(out, *scheme, ["F001", "F002"])
    assert any("F002" in e for e in errs)
