"""All within-split pairs with predicted types (PLAN §4 step 11; no draw since 2026-12-14).

    python -m src.pairs

Inputs: data/annotations/song_labels.csv (agreed labels) and data/splits.json.
Hand pair ratings were dropped (2026-12-14): every unordered pair within a split is
evaluated, with pair scores derived from the agreed labels in src/evaluate.py.

Predicted types (PLAN §2.3) are kept only for counts. Songs labeled UNCLEAR get no
type (their situation is undefined); evaluate.py leaves their pairs out.

Outputs: data/pairs_<split>.csv (pair_id, song_a, song_b, predicted_type, trap_tier,
same_artist), results/pair_candidates.md.
"""
from __future__ import annotations

import argparse
import itertools
import sys

import pandas as pd

from src.common import (ANN, DATA, PAIR_TYPES, RESULTS, TRAP_TYPES,
                        load_pool, load_splits, md_table, pair_id, same_artist)
from src.validate_annotations import load_labels

UNCLEAR = "UNCLEAR"


def predicted_type(a: dict, b: dict) -> str | None:
    """Predicted type for two songs' agreed labels, or None if no type fits."""
    if UNCLEAR in (a["situation_family"], b["situation_family"]):
        return None
    same_emo_fam = a["emotion_family"] == b["emotion_family"]
    if a["central_experience"] == b["central_experience"]:
        return "SAME_BOTH" if same_emo_fam else "SAME_SIT_DIFF_EMO"
    if a["situation_family"] == b["situation_family"]:
        return "FINE_TRAP" if same_emo_fam else None
    return "BROAD_TRAP" if same_emo_fam else "DIFF_BOTH"


def trap_tier(a: dict, b: dict, ptype: str | None) -> str:
    if ptype not in TRAP_TYPES:
        return ""
    return "emotion" if a["emotion"] == b["emotion"] else "family"


def candidates(labels: pd.DataFrame, ids: list[str], artist_of: dict[str, str]) -> pd.DataFrame:
    lab = labels.set_index("song_id").to_dict("index")
    rows = []
    for x, y in itertools.combinations(sorted(ids), 2):
        t = predicted_type(lab[x], lab[y])
        rows.append(dict(song_a=x, song_b=y, predicted_type=t or "NONE",
                         trap_tier=trap_tier(lab[x], lab[y], t),
                         same_artist=same_artist(artist_of.get(x, ""), artist_of.get(y, ""))))
    return pd.DataFrame(rows, columns=["song_a", "song_b", "predicted_type", "trap_tier", "same_artist"])


def count_table(cands: dict[str, pd.DataFrame]) -> pd.DataFrame:
    rows = []
    for t in list(PAIR_TYPES) + ["NONE"]:
        row = dict(predicted_type=t)
        for split, c in cands.items():
            sel = c[c.predicted_type == t]
            row[f"{split}"] = len(sel)
            row[f"{split}_no_same_artist"] = int((~sel.same_artist).sum())
            if t in TRAP_TYPES:
                row[f"{split}_same_emotion_tier"] = int((sel.trap_tier == "emotion").sum())
        rows.append(row)
    return pd.DataFrame(rows).astype(object).fillna("")


def main(argv=None) -> int:
    argparse.ArgumentParser().parse_args(argv)
    pool = load_pool()
    labels_path = ANN / "song_labels.csv"
    if not labels_path.exists():
        print(f"{labels_path} missing: agreed labels are PLAN step 9 [HUMAN].")
        return 1
    labels = load_labels(labels_path, list(pool.song_id))
    splits = load_splits()
    artist_of = dict(zip(pool.song_id, pool.artist))
    cands = {s: candidates(labels, splits[s], artist_of) for s in ("dev", "eval")}
    n_unclear = int((labels.situation_family == UNCLEAR).sum())
    for split, c in cands.items():
        c.insert(0, "pair_id", [pair_id(split, i + 1) for i in range(len(c))])
        c.to_csv(DATA / f"pairs_{split}.csv", index=False)
        print(f"data/pairs_{split}.csv: {len(c)} pairs")
    md = ["# Pairs", "",
          f"All unordered pairs within each split: dev {len(cands['dev'])}, eval {len(cands['eval'])}.",
          f"Songs labeled UNCLEAR (no type; their pairs are left out of evaluation): {n_unclear}.",
          "NONE = same situation family, different experience and different emotion family, "
          "or a pair with an UNCLEAR song.", "",
          md_table(count_table(cands)), ""]
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "pair_candidates.md").write_text("\n".join(md) + "\n")
    print("results/pair_candidates.md written")
    return 0


if __name__ == "__main__":
    sys.exit(main())
