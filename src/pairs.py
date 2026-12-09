"""Candidate pairs, predicted types and the pair draw (PLAN §4 steps 11 and 13).

    python -m src.pairs            # candidate counts + dev draw (+ eval draw if targets exist)
    python -m src.pairs --force    # allow overwriting existing pairs_*.csv

Inputs: data/annotations/song_labels.csv (agreed labels), data/splits.json and,
for the eval draw, data/pair_targets.json, which the students write after
seeing results/pair_candidates.md (step 12), e.g.
    {"eval": {"SAME_BOTH": 10, "SAME_SIT_DIFF_EMO": 8, "FINE_TRAP": 12,
              "BROAD_TRAP": 12, "DIFF_BOTH": 8}}
Dev uses 2 per type unless "dev" is given there too.

Predicted types (PLAN §2.3) come from the agreed labels and are only used to
choose pairs. Songs labeled UNCLEAR are left out of every type (their situation
is undefined), so pairs involving them are never drawn.

Draw (seed 13): types in the order SAME_BOTH, SAME_SIT_DIFF_EMO, FINE_TRAP,
BROAD_TRAP, DIFF_BOTH (rarest first, so common types don't use up songs).
Within a type candidates are shuffled; for traps, same-specific-emotion
candidates come first (trap_tier=emotion), then same-family ones
(trap_tier=family). A pair is taken only if neither song already has 3 pairs.
Drawn pairs get shuffled pair IDs, so IDs don't reveal the type.

Outputs: data/pairs_<split>.csv (pair_id, song_a, song_b, predicted_type,
trap_tier), blind rating sheets data/annotations/rating_sheet_<split>.csv
(pair_id and songs only), results/pair_candidates.md and results/pair_draw.md.
"""
from __future__ import annotations

import argparse
import itertools
import json
import sys

import numpy as np
import pandas as pd

from src.common import (ANN, DATA, PAIR_TYPES, RESULTS, SEED, TRAP_TYPES,
                        load_pool, load_splits, md_table, pair_id, same_artist)
from src.validate_annotations import load_labels

CAP = 3
UNCLEAR = "UNCLEAR"
DEV_DEFAULT = {t: 2 for t in PAIR_TYPES}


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


def draw(cands: pd.DataFrame, targets: dict[str, int], cap: int = CAP,
         seed: int = SEED) -> tuple[pd.DataFrame, list[str]]:
    """Draw pairs per type under the per-song cap. Returns (pairs, notes on shortfalls)."""
    rng = np.random.default_rng(seed)
    used: dict[str, int] = {}
    taken, notes = [], []
    for t in PAIR_TYPES:
        want = int(targets.get(t, 0))
        if want <= 0:
            continue
        pool = cands[cands.predicted_type == t]
        if t in TRAP_TYPES:
            order = [rng.permutation(pool.index[pool.trap_tier == tier].to_numpy())
                     for tier in ("emotion", "family")]
            order = np.concatenate(order)
        else:
            order = rng.permutation(pool.index.to_numpy())
        got = 0
        for i in order:
            if got >= want:
                break
            a, b = cands.at[i, "song_a"], cands.at[i, "song_b"]
            if used.get(a, 0) >= cap or used.get(b, 0) >= cap:
                continue
            used[a] = used.get(a, 0) + 1
            used[b] = used.get(b, 0) + 1
            taken.append(i)
            got += 1
        if got < want:
            why = "fewer candidates than the target" if len(pool) < want else "the 3-pairs-per-song cap"
            notes.append(f"{t}: drew {got} of {want} ({len(pool)} candidates; limited by {why})")
    out = cands.loc[taken, ["song_a", "song_b", "predicted_type", "trap_tier"]].reset_index(drop=True)
    return out, notes


def assign_ids(drawn: pd.DataFrame, split: str, seed: int = SEED) -> pd.DataFrame:
    """Shuffle drawn pairs and number them, so pair IDs don't reveal the type."""
    rng = np.random.default_rng(seed + 1)
    d = drawn.iloc[rng.permutation(len(drawn))].reset_index(drop=True)
    d.insert(0, "pair_id", [pair_id(split, i + 1) for i in range(len(d))])
    return d


def rating_sheet(pairs: pd.DataFrame, pool: pd.DataFrame, seed: int = SEED) -> pd.DataFrame:
    """Blind sheet: pair ID and the two songs (random A/B order), nothing else."""
    rng = np.random.default_rng(seed + 2)
    info = pool.set_index("song_id")
    rows = []
    for _, r in pairs.iterrows():
        a, b = (r.song_a, r.song_b) if rng.random() < 0.5 else (r.song_b, r.song_a)
        rows.append(dict(pair_id=r.pair_id,
                         song_1=a, artist_1=info.at[a, "artist"], title_1=info.at[a, "title"],
                         song_2=b, artist_2=info.at[b, "artist"], title_2=info.at[b, "title"],
                         emotion="", situation="", note=""))
    return pd.DataFrame(rows)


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
    return pd.DataFrame(rows).fillna("")


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--force", action="store_true", help="overwrite existing pairs files")
    args = p.parse_args(argv)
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

    md = ["# Pair candidates", "",
          f"All unordered pairs within each split: dev {len(cands['dev'])}, eval {len(cands['eval'])}.",
          f"Songs labeled UNCLEAR (left out of every type): {n_unclear}.",
          "NONE = same situation family, different experience and different emotion family, "
          "or a pair with an UNCLEAR song; never drawn.", "",
          md_table(count_table(cands)), ""]
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "pair_candidates.md").write_text("\n".join(md) + "\n")
    print(f"results/pair_candidates.md written")

    tpath = DATA / "pair_targets.json"
    tfile = json.loads(tpath.read_text()) if tpath.exists() else {}
    targets = {"dev": tfile.get("dev", DEV_DEFAULT), "eval": tfile.get("eval")}
    draw_md = ["# Pair draw", "", f"Seed {SEED}; at most {CAP} pairs per song within a split.", ""]
    for split in ("dev", "eval"):
        if targets[split] is None:
            print("No eval targets yet: write data/pair_targets.json (PLAN step 12 [HUMAN]).")
            draw_md += [f"## {split}", "", "Not drawn: no targets in data/pair_targets.json yet.", ""]
            continue
        out = DATA / f"pairs_{split}.csv"
        if out.exists() and not args.force:
            print(f"{out.name} exists; keeping it (pass --force to redraw).")
            drawn = pd.read_csv(out, dtype=str, keep_default_na=False)
            notes = ["(existing file kept)"]
        else:
            drawn, notes = draw(cands[split], targets[split])
            drawn = assign_ids(drawn, split)
            drawn.to_csv(out, index=False)
            sheet = ANN / f"rating_sheet_{split}.csv"
            rating_sheet(drawn, pool).to_csv(sheet, index=False)
            print(f"{out.name}: {len(drawn)} pairs; blind sheet {sheet.relative_to(DATA.parent)}")
        per = drawn.groupby(["predicted_type", "trap_tier"]).size().reset_index(name="n")
        draw_md += [f"## {split}", "", f"Targets: {targets[split]}", "", md_table(per), "",
                    *(["- " + n for n in notes] or ["- All targets met."]), ""]
    (RESULTS / "pair_draw.md").write_text("\n".join(draw_md) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
