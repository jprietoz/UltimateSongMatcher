"""Check song-label files (PLAN §4 step 7).

    python -m src.validate_annotations

Checks data/annotations/labels_<annotator>.csv and, if present, song_labels.csv:
  - every song in data/song_pool.csv is present exactly once (no extra IDs),
  - emotion is one of the 15 emotions (guidelines/emotions.csv),
  - situation_family is a family code and central_experience an experience code
    (guidelines/situations.csv), and the experience belongs to the family.
`emotion_family` is derived from the emotion; files are never rewritten.

Expected columns: song_id, emotion, situation_family, central_experience[, note].
Codes look like SEPARATION and SEPARATION.STILL_ATTACHED. To convert a Google
Form export, use `python -m src.import_form`.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

from src.common import ANN, ANNOTATORS, load_pool, load_scheme

REQUIRED = ["song_id", "emotion", "situation_family", "central_experience"]


class LabelError(ValueError):
    pass


def validate_labels(
    df: pd.DataFrame,
    emotions: pd.DataFrame,
    situations: pd.DataFrame,
    song_ids: list[str] | None = None,
) -> tuple[pd.DataFrame, list[str]]:
    """Return (labels with emotion_family added, list of error messages)."""
    errors: list[str] = []
    missing_cols = [c for c in REQUIRED if c not in df.columns]
    if missing_cols:
        return df, [f"missing columns: {missing_cols}"]
    df = df.copy()
    for c in REQUIRED:
        df[c] = df[c].fillna("").astype(str).str.strip()
    if "note" not in df.columns:
        df["note"] = ""

    emo_lookup = {e.casefold(): (e, f) for e, f in zip(emotions.emotion, emotions.emotion_family)}
    fam_codes = set(situations.family_code)
    exp_family = dict(zip(situations.experience_code, situations.family_code))

    dup = df.song_id[df.song_id.duplicated()].unique()
    if len(dup):
        errors.append(f"duplicate song_id: {sorted(dup)}")
    if song_ids is not None:
        want, have = set(song_ids), set(df.song_id)
        if want - have:
            errors.append(f"missing songs: {sorted(want - have)}")
        if have - want:
            errors.append(f"unknown song_id: {sorted(have - want)}")

    fams = []
    for _, r in df.iterrows():
        sid = r.song_id
        hit = emo_lookup.get(r.emotion.casefold())
        if hit is None:
            errors.append(f"{sid}: unknown emotion {r.emotion!r}")
            fams.append("")
        else:
            df.loc[_, "emotion"] = hit[0]
            fams.append(hit[1])
        if r.situation_family not in fam_codes:
            errors.append(f"{sid}: unknown situation_family {r.situation_family!r}")
        if r.central_experience not in exp_family:
            errors.append(f"{sid}: unknown central_experience {r.central_experience!r}")
        elif r.situation_family in fam_codes and exp_family[r.central_experience] != r.situation_family:
            errors.append(
                f"{sid}: experience {r.central_experience} is not in family {r.situation_family}"
            )
    df["emotion_family"] = fams
    return df, errors


def load_labels(path: Path, song_ids: list[str] | None = None) -> pd.DataFrame:
    """Load and validate a label file; raise LabelError if anything is wrong."""
    emo, sit = load_scheme()
    df = pd.read_csv(path, dtype=str, keep_default_na=False)
    df, errors = validate_labels(df, emo, sit, song_ids)
    if errors:
        raise LabelError(f"{path.name}: " + "; ".join(errors[:20]))
    return df


def main() -> int:
    emo, sit = load_scheme()
    ids = list(load_pool().song_id)
    files = [ANN / f"labels_{a}.csv" for a in ANNOTATORS] + [ANN / "song_labels.csv"]
    found, bad = 0, 0
    for p in files:
        if not p.exists():
            print(f"-  {p.relative_to(ANN.parent.parent)}: not present yet")
            continue
        found += 1
        df = pd.read_csv(p, dtype=str, keep_default_na=False)
        _, errors = validate_labels(df, emo, sit, ids)
        if errors:
            bad += 1
            print(f"X  {p.name}: {len(errors)} problem(s)")
            for e in errors:
                print(f"     {e}")
        else:
            print(f"OK {p.name}: {len(df)} songs valid")
    if not found:
        print("No label files yet (PLAN step 6 is [HUMAN]).")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
