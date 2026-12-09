"""Inter-annotator agreement, computed before discussion (PLAN steps 8 and 16).

    python -m src.agreement --labels    # song labels  -> results/label_agreement.md
    python -m src.agreement --ratings   # pair ratings -> results/agreement.md

Song labels: percent agreement and (unweighted) Cohen's kappa for emotion family,
emotion, situation family and central experience.
Pair ratings: per split and per dimension (emotion, situation), percent exact
agreement, linear-weighted Cohen's kappa and a 3x3 confusion table.
Disagreement lists go to results/*_disagreements.csv to help the discussion.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import cohen_kappa_score

from src.common import ANN, ANNOTATORS, RESULTS, load_pool, md_table
from src.validate_annotations import load_labels

LABEL_FIELDS = ["emotion_family", "emotion", "situation_family", "central_experience"]
RATING_FIELDS = ["situation", "emotion"]
SCALE = [0, 1, 2]


def percent_agreement(a, b) -> float:
    a, b = np.asarray(a), np.asarray(b)
    return float(np.mean(a == b)) if len(a) else float("nan")


def kappa(a, b, weights: str | None = None, labels=None) -> float:
    """Cohen's kappa; NaN (reported as unavailable) when it is undefined."""
    a, b = list(a), list(b)
    if not a or len(set(a) | set(b)) < 2:
        return float("nan")
    with np.errstate(divide="ignore", invalid="ignore"):
        k = cohen_kappa_score(a, b, weights=weights, labels=labels)
    return float(k)


def confusion(a, b, names=("A", "B")) -> pd.DataFrame:
    t = pd.crosstab(pd.Series(a, name=names[0]), pd.Series(b, name=names[1]))
    t = t.reindex(index=SCALE, columns=SCALE, fill_value=0)
    t.index = [f"{names[0]}={i}" for i in t.index]
    return t.reset_index().rename(columns={"index": f"{names[0]} \\ {names[1]}"})


def label_agreement(la: pd.DataFrame, lb: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    m = la.merge(lb, on="song_id", suffixes=("_a", "_b"))
    rows = []
    for f in LABEL_FIELDS:
        rows.append(
            dict(
                label=f,
                n=len(m),
                percent_agreement=percent_agreement(m[f + "_a"], m[f + "_b"]),
                cohen_kappa=kappa(m[f + "_a"], m[f + "_b"]),
            )
        )
    dis = m[
        (m.emotion_a != m.emotion_b) | (m.central_experience_a != m.central_experience_b)
    ][["song_id"] + [f + s for f in LABEL_FIELDS[1:] for s in ("_a", "_b")]]
    return pd.DataFrame(rows), dis


def rating_agreement(ra: pd.DataFrame, rb: pd.DataFrame) -> tuple[pd.DataFrame, dict, pd.DataFrame]:
    m = ra.merge(rb, on="pair_id", suffixes=("_a", "_b"))
    rows, tables = [], {}
    for f in RATING_FIELDS:
        a, b = m[f + "_a"].astype(int), m[f + "_b"].astype(int)
        rows.append(
            dict(
                dimension=f,
                n=len(m),
                percent_exact=percent_agreement(a, b),
                linear_weighted_kappa=kappa(a, b, weights="linear", labels=SCALE),
            )
        )
        tables[f] = confusion(a, b)
    dis = m[(m.situation_a != m.situation_b) | (m.emotion_a != m.emotion_b)][
        ["pair_id", "situation_a", "situation_b", "emotion_a", "emotion_b"]
    ]
    return pd.DataFrame(rows), tables, dis


def load_ratings(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, dtype=str, keep_default_na=False)
    for c in ("pair_id", "emotion", "situation"):
        if c not in df.columns:
            raise SystemExit(f"{path.name}: missing column {c}")
    for c in RATING_FIELDS:
        bad = ~df[c].str.strip().isin(["0", "1", "2"])
        if bad.any():
            raise SystemExit(f"{path.name}: {c} must be 0/1/2; bad rows {list(df.pair_id[bad])}")
        df[c] = df[c].astype(int)
    if df.pair_id.duplicated().any():
        raise SystemExit(f"{path.name}: duplicate pair_id")
    return df


def run_labels(out_dir: Path = RESULTS) -> None:
    a, b = ANNOTATORS
    ids = list(load_pool().song_id)
    paths = [ANN / f"labels_{x}.csv" for x in (a, b)]
    if not all(p.exists() for p in paths):
        print("Need both label files (PLAN step 6 [HUMAN]):", *[p.name for p in paths])
        return
    la, lb = (load_labels(p, ids) for p in paths)
    table, dis = label_agreement(la, lb)
    md = [
        "# Song-label agreement (before discussion)",
        "",
        f"Annotators: {a} (_a) vs {b} (_b). Cohen's kappa is unweighted (nominal labels).",
        "",
        md_table(table),
        "",
        f"Songs with a different emotion or central experience: {len(dis)} "
        "(listed in results/label_disagreements.csv).",
    ]
    out_dir.mkdir(exist_ok=True)
    (out_dir / "label_agreement.md").write_text("\n".join(md) + "\n")
    dis.to_csv(out_dir / "label_disagreements.csv", index=False)
    print("\n".join(md))


def run_ratings(out_dir: Path = RESULTS) -> None:
    a, b = ANNOTATORS
    md = ["# Pair-rating agreement (before discussion)", ""]
    any_split = False
    all_dis = []
    for split in ("dev", "eval"):
        paths = [ANN / f"ratings_{split}_{x}.csv" for x in (a, b)]
        if not all(p.exists() for p in paths):
            md += [f"## {split}", "", "Not available yet: need " + ", ".join(p.name for p in paths), ""]
            continue
        any_split = True
        table, tables, dis = rating_agreement(*(load_ratings(p) for p in paths))
        md += [f"## {split}", "", md_table(table), ""]
        for f, t in tables.items():
            md += [f"Confusion, {f} (rows {a}, columns {b}):", "", md_table(t), ""]
        all_dis.append(dis.assign(split=split))
    out_dir.mkdir(exist_ok=True)
    (out_dir / "agreement.md").write_text("\n".join(md) + "\n")
    if all_dis:
        pd.concat(all_dis).to_csv(out_dir / "rating_disagreements.csv", index=False)
    print("\n".join(md))
    if not any_split:
        print("No rating files yet (PLAN steps 14-15 [HUMAN]).")


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--labels", action="store_true")
    p.add_argument("--ratings", action="store_true")
    args = p.parse_args(argv)
    if not (args.labels or args.ratings):
        p.error("pass --labels and/or --ratings")
    if args.labels:
        run_labels()
    if args.ratings:
        run_ratings()
    return 0


if __name__ == "__main__":
    sys.exit(main())
