"""Shared helpers for all methods: normalization, cosine scoring, embedding cache, score files."""
from __future__ import annotations

import hashlib
from pathlib import Path

import numpy as np
import pandas as pd

from src.common import CACHE, SCORES


def l2_normalize(x: np.ndarray) -> np.ndarray:
    x = np.asarray(x, dtype=np.float64)
    n = np.linalg.norm(x, axis=-1, keepdims=True)
    return x / np.where(n == 0, 1.0, n)


def cosine_scores(vecs: dict[str, np.ndarray], pairs_df: pd.DataFrame) -> pd.Series:
    """Cosine of L2-normalized float64 vectors; exactly symmetric in (song_a, song_b)."""
    norm = {k: l2_normalize(v) for k, v in vecs.items()}
    out = []
    for a, b in zip(pairs_df["song_a"], pairs_df["song_b"]):
        x, y = sorted((a, b))  # same operand order whatever the pair order
        out.append(float(np.dot(norm[x], norm[y])))
    return pd.Series(out, index=pairs_df.index, name="score")


def text_hash(model: str, revision: str, instruction: str, text: str) -> str:
    h = hashlib.sha256()
    for part in (model, revision, instruction, text):
        h.update(part.encode("utf-8"))
        h.update(b"\x00")
    return h.hexdigest()


def cached_embed(method: str, items: dict[str, str], model: str, revision: str,
                 instruction: str, encode_fn, cache_dir: Path = CACHE / "embeddings") -> dict[str, np.ndarray]:
    """items: song_id -> text. encode_fn(list[str]) -> 2D array. Recomputes only changed entries."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    path = cache_dir / f"{method}.npz"
    old: dict[str, tuple[str, np.ndarray]] = {}
    if path.exists():
        z = np.load(path, allow_pickle=False)
        for sid, h, v in zip(z["ids"], z["hashes"], z["vecs"]):
            old[str(sid)] = (str(h), v)
    hashes = {sid: text_hash(model, revision, instruction, t) for sid, t in items.items()}
    todo = [sid for sid in items if sid not in old or old[sid][0] != hashes[sid]]
    if todo:
        new = np.asarray(encode_fn([items[s] for s in todo]))
        for sid, v in zip(todo, new):
            old[sid] = (hashes[sid], v)
    ids = list(items)
    merged = {sid: old[sid] for sid in old if sid not in items} | {sid: old[sid] for sid in ids}
    allids = list(merged)
    np.savez(path, ids=np.array(allids), hashes=np.array([merged[s][0] for s in allids]),
             vecs=np.stack([merged[s][1] for s in allids]))
    return {sid: np.asarray(old[sid][1]) for sid in ids}


def write_scores(method: str, pairs_df: pd.DataFrame, scores: pd.Series, split: str,
                 out_dir: Path = SCORES) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{method}.csv"
    new = pd.DataFrame({
        "pair_id": pairs_df["pair_id"].values, "split": split,
        "song_a": pairs_df["song_a"].values, "song_b": pairs_df["song_b"].values,
        "score": scores.values,
    })
    if path.exists():
        prev = pd.read_csv(path, dtype={"pair_id": str, "split": str, "song_a": str, "song_b": str})
        new = pd.concat([prev[prev["split"] != split], new], ignore_index=True)
    new.to_csv(path, index=False)
    return path
