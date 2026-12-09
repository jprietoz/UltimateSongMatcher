"""Split songs into 15 dev and 55 eval (PLAN §4 step 10).

    python -m src.splits

Uses the agreed labels (data/annotations/song_labels.csv) only to spread emotion
families and situation families across both sets. Among 20,000 seeded random
15-song subsets it keeps the one whose family counts are closest (squared error)
to proportional; the first best subset wins, so the result is reproducible.
Writes data/splits.json and results/splits.md (counts and any deviations).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from src.common import ANN, DATA, RESULTS, SEED, load_pool, md_table
from src.validate_annotations import load_labels

N_DEV = 15
N_ITER = 20_000
STRAT = ("emotion_family", "situation_family")


def make_split(labels: pd.DataFrame, n_dev: int = N_DEV, seed: int = SEED,
               n_iter: int = N_ITER) -> dict:
    ids = np.array(sorted(labels.song_id))
    lab = labels.set_index("song_id").loc[ids]
    frac = n_dev / len(ids)
    onehots = [pd.get_dummies(lab[c]).to_numpy(dtype=float) for c in STRAT]
    targets = [oh.sum(0) * frac for oh in onehots]
    rng = np.random.default_rng(seed)
    best, best_cost = None, np.inf
    for _ in range(n_iter):
        pick = rng.choice(len(ids), n_dev, replace=False)
        cost = sum(((oh[pick].sum(0) - t) ** 2).sum() for oh, t in zip(onehots, targets))
        if cost < best_cost - 1e-12:
            best, best_cost = pick, cost
    dev = sorted(ids[best].tolist())
    eval_ = sorted(set(ids) - set(dev))
    return dict(seed=seed, n_dev=len(dev), n_eval=len(eval_), dev=dev, eval=eval_,
                stratified_on=list(STRAT), n_iter=n_iter, cost=float(best_cost))


def split_report(labels: pd.DataFrame, split: dict) -> tuple[str, list[str]]:
    lab = labels.set_index("song_id")
    md, deviations = [], []
    for col in STRAT:
        rows = []
        for v, n in lab[col].value_counts().sort_index().items():
            d = int((lab.loc[split["dev"], col] == v).sum())
            rows.append(dict(value=v, total=int(n), dev=d, eval=int(n) - d,
                             dev_expected=round(n * split["n_dev"] / len(lab), 1)))
            if n >= 2 and (d == 0 or d == n):
                deviations.append(f"{col}={v}: all {n} songs in {'eval' if d == 0 else 'dev'}")
        md += [f"### {col}", "", md_table(pd.DataFrame(rows), "{:.1f}"), ""]
    return "\n".join(md), deviations


def main() -> int:
    path = ANN / "song_labels.csv"
    if not path.exists():
        print(f"{path} missing: agreed labels are PLAN step 9 [HUMAN].")
        return 1
    labels = load_labels(path, list(load_pool().song_id))
    split = make_split(labels)
    assert not set(split["dev"]) & set(split["eval"])
    (DATA / "splits.json").write_text(json.dumps(split, indent=1) + "\n")
    body, dev_notes = split_report(labels, split)
    md = [
        "# Dev/eval split",
        "",
        f"Seed {split['seed']}; {split['n_dev']} dev and {split['n_eval']} eval songs; "
        f"best of {split['n_iter']} random subsets (cost {split['cost']:.2f}).",
        "",
        body,
        "## Deviations",
        "",
        *(["- " + d for d in dev_notes] or ["- None: every family with 2+ songs appears in both sets."]),
        "",
        "Families with a single song can only be in one set.",
    ]
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "splits.md").write_text("\n".join(md) + "\n")
    print(f"data/splits.json: {split['n_dev']} dev / {split['n_eval']} eval; report in results/splits.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
