"""Run the methods (PLAN steps 18-21).

    python -m src.run_methods --embed-only [--methods ...]   # embed all songs, write results/embedding_check.md
    python -m src.run_methods [--methods ...] [--split dev eval]
    python -m src.run_methods --freeze [--force]              # write results/run_config.json

Methods only ever receive lyrics_input (never titles, artists, labels or ratings).
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import importlib
import json
import traceback

import numpy as np
import pandas as pd

from src.common import CORE_METHODS, DATA, PROMPTS, RESULTS, SEED, load_songs, load_splits, set_seed
from src.methods.base import write_scores

NEURAL = ("bge_m3", "qwen3_emo", "qwen3_sit")
PROMPT_FILES = {"qwen3_emo": "qwen3_emotion.txt", "qwen3_sit": "qwen3_situation.txt"}


def _module(method: str):
    return importlib.import_module(f"src.methods.{method}")


def _input_only(songs: pd.DataFrame) -> pd.DataFrame:
    return songs[["song_id", "lyrics_input"]].copy()


def embed_only(methods, songs) -> None:
    rows = []
    for m in methods:
        if m not in NEURAL:
            print(f"{m}: no embeddings to cache, skipped")
            continue
        try:
            vecs = _module(m).embed(songs)
            ids = sorted(vecs)
            V = np.stack([vecs[i] for i in ids]).astype(np.float64)
            V /= np.linalg.norm(V, axis=1, keepdims=True)
            S = V @ V.T
            off = S[~np.eye(len(ids), dtype=bool)]
            rows.append(dict(method=m, dim=V.shape[1], n_songs=len(ids), mean_cos=off.mean(),
                             min_cos=off.min(), max_cos=off.max()))
            print(f"{m}: dim={V.shape[1]} n={len(ids)} mean_cos={off.mean():.3f}")
        except Exception as e:  # PLAN rule: log and continue
            print(f"{m} FAILED: {type(e).__name__}: {e}")
            traceback.print_exc()
    if rows:
        from src.common import md_table
        RESULTS.mkdir(exist_ok=True)
        (RESULTS / "embedding_check.md").write_text(
            "# Embedding check\n\nOff-diagonal cosine over all song pairs (aggregate only, no labels).\n\n"
            + md_table(pd.DataFrame(rows)) + "\n")


def run(methods, splits, songs) -> None:
    songs = _input_only(songs)
    for split in splits:
        p = DATA / f"pairs_{split}.csv"
        if not p.exists():
            print(f"skip {split}: {p.name} not found")
            continue
        pairs = pd.read_csv(p, dtype=str, keep_default_na=False)
        for m in methods:
            try:
                scores = _module(m).score_pairs(songs, pairs)
                path = write_scores(m, pairs, scores, split)
                print(f"{m} {split}: {len(scores)} pairs -> {path.relative_to(path.parents[2])}")
                if m == "tfidf":
                    _tfidf_coverage(songs)
            except Exception as e:
                print(f"{m} {split} FAILED: {type(e).__name__}: {e}")
                traceback.print_exc()


def _tfidf_coverage(songs) -> None:
    from src.methods import tfidf
    sp = load_splits()
    cov = tfidf.vocab_coverage(songs, sp["dev"], sp["eval"])
    (RESULTS / "tfidf_coverage.md").write_text(
        "# TF-IDF vocabulary coverage\n\nVocabulary fit on dev songs only; coverage of eval-song words.\n\n"
        + "\n".join(f"- {k}: {v:.4f}" if isinstance(v, float) else f"- {k}: {v}" for k, v in cov.items())
        + "\n")


def freeze(force: bool) -> None:
    import sklearn
    import torch
    import transformers
    import sentence_transformers as st
    from src.methods import bge_m3, qwen3emb, tfidf
    path = RESULTS / "run_config.json"
    if path.exists() and not force:
        raise SystemExit(f"{path} exists; refusing to overwrite (use --force).")
    instr = {k: (PROMPTS / f).read_text(encoding="utf-8").strip() for k, f in PROMPT_FILES.items()}
    cfg = dict(
        seed=SEED,
        models={"bge_m3": {"name": bge_m3.MODEL, "revision": bge_m3.REVISION, "dtype": bge_m3.DTYPE,
                           "max_seq_length": bge_m3.MAX_SEQ_LENGTH, "pooling": "cls", "instruction": None},
                "qwen3": {"name": qwen3emb.MODEL, "revision": qwen3emb.REVISION, "dtype": qwen3emb.DTYPE,
                          "max_seq_length": qwen3emb.MAX_SEQ_LENGTH, "pooling": "last_token"}},
        instructions=instr,
        prompts_sha256={k: hashlib.sha256(v.encode("utf-8")).hexdigest() for k, v in instr.items()},
        instruction_format="Instruct: {instruction}\\nQuery:",
        tfidf=tfidf.CONFIG,
        splits=(json.loads((DATA / "splits.json").read_text()) if (DATA / "splits.json").exists() else None),
        truncation=(json.loads((RESULTS / "length_check.json").read_text())
                    if (RESULTS / "length_check.json").exists() else None),
        packages={"torch": torch.__version__, "transformers": transformers.__version__,
                  "sentence_transformers": st.__version__, "sklearn": sklearn.__version__},
        frozen_at=datetime.date.today().isoformat(),
    )
    path.write_text(json.dumps(cfg, indent=2) + "\n")
    print(f"wrote {path}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--methods", nargs="+", default=list(CORE_METHODS), choices=list(CORE_METHODS))
    ap.add_argument("--split", nargs="+", default=["dev", "eval"])
    ap.add_argument("--embed-only", action="store_true")
    ap.add_argument("--freeze", action="store_true")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    set_seed()
    if a.freeze:
        freeze(a.force)
        return
    songs = load_songs()
    if a.embed_only:
        embed_only([m for m in a.methods if m in NEURAL], songs)
    else:
        run(a.methods, a.split, songs)


if __name__ == "__main__":
    main()
