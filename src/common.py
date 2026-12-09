"""Shared paths, scheme loading and small helpers used by every script."""
from __future__ import annotations

import json
import random
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
ANN = DATA / "annotations"
RESULTS = ROOT / "results"
SCORES = RESULTS / "scores"
CACHE = ROOT / "cache"  # gitignored: embeddings
GUIDE = ROOT / "guidelines"
PROMPTS = ROOT / "prompts"

SEED = 13
ANNOTATORS = ("jocelyn", "themis")
PAIR_TYPES = ("SAME_BOTH", "SAME_SIT_DIFF_EMO", "FINE_TRAP", "BROAD_TRAP", "DIFF_BOTH")
TRAP_TYPES = ("FINE_TRAP", "BROAD_TRAP")
CORE_METHODS = ("tfidf", "bge_m3", "qwen3_emo", "qwen3_sit")


def set_seed(seed: int = SEED) -> None:
    random.seed(seed)
    np.random.seed(seed)
    try:
        import torch

        torch.manual_seed(seed)
    except ImportError:
        pass


def load_scheme(guide_dir: Path = GUIDE) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(emotions, situations) tables from guidelines/*.csv."""
    emo = pd.read_csv(guide_dir / "emotions.csv")
    sit = pd.read_csv(guide_dir / "situations.csv")
    return emo, sit


def load_songs(path: Path = DATA / "songs.csv") -> pd.DataFrame:
    if not path.exists():
        raise SystemExit(f"{path} missing: run `python -m src.data` first.")
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def load_pool(path: Path = DATA / "song_pool.csv") -> pd.DataFrame:
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def artists(s: str) -> set[str]:
    """Split a credit like 'Ariana Grande, Big Sean' into normalized names."""
    return {a.strip().casefold() for a in str(s).split(",") if a.strip()}


def same_artist(a: str, b: str) -> bool:
    return bool(artists(a) & artists(b))


def load_splits(path: Path = DATA / "splits.json") -> dict:
    if not path.exists():
        raise SystemExit(f"{path} missing: run `python -m src.splits` first.")
    return json.loads(path.read_text())


def pair_id(split: str, i: int) -> str:
    return f"{split}_{i:03d}"


def md_table(df: pd.DataFrame, floatfmt: str = "{:.3f}") -> str:
    """Small markdown table writer (avoids the optional `tabulate` dependency)."""
    cols = list(df.columns)
    out = ["| " + " | ".join(map(str, cols)) + " |", "|" + "---|" * len(cols)]
    for _, r in df.iterrows():
        cells = []
        for c in cols:
            v = r[c]
            if isinstance(v, float):
                cells.append("unavailable" if np.isnan(v) else floatfmt.format(v))
            else:
                cells.append(str(v))
        out.append("| " + " | ".join(cells) + " |")
    return "\n".join(out)
