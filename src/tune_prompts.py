"""Dev check for the Qwen3 instructions (PLAN step 21).

    python -m src.tune_prompts            # score candidates, write results/dev_tuning.md
    python -m src.tune_prompts --adopt    # also copy the winners into prompts/qwen3_*.txt

Candidates and the selection rule are in prompts/candidates/ (written before any run).
Uses only dev songs (data/splits.json). Pair targets come from the agreed labels:
situation 2 = same central experience, 1 = same family, 0 = different family;
emotion 2 = same emotion, 1 = same emotion family, 0 = different family.
Models see only lyrics_input. Embeddings are cached under cache/embeddings/tune_<cand_id>.npz.
Does not freeze anything: run `python -m src.run_methods --freeze` afterwards.
"""
from __future__ import annotations

import argparse
import json
import sys

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from src.common import ANN, DATA, PROMPTS, RESULTS, SEED, load_songs, md_table
from src.validate_annotations import load_labels

CANDIDATES = PROMPTS / "candidates" / "candidates.csv"
PROMPT_FILES = {"situation": "qwen3_situation.txt", "emotion": "qwen3_emotion.txt"}
N_BOOT = 2000


def target_matrices(lab: pd.DataFrame) -> dict[str, np.ndarray]:
    """n x n label-derived pair scores (diagonal unused)."""
    def m(fine, broad):
        f, b = lab[fine].to_numpy(), lab[broad].to_numpy()
        return np.where(f[:, None] == f[None, :], 2, np.where(b[:, None] == b[None, :], 1, 0))
    return {"situation": m("central_experience", "situation_family"),
            "emotion": m("emotion", "emotion_family")}


def rho(S: np.ndarray, Y: np.ndarray, idx: np.ndarray | None = None) -> float:
    """Spearman over all pairs i<j of positions in idx whose songs differ."""
    idx = np.arange(len(S)) if idx is None else idx
    i, j = np.triu_indices(len(idx), 1)
    a, b = idx[i], idx[j]
    keep = a != b
    x, y = S[a[keep], b[keep]], Y[a[keep], b[keep]]
    if len(x) < 3 or np.ptp(y) == 0 or np.ptp(x) == 0:
        return np.nan
    return float(spearmanr(x, y)[0])


def boot_rhos(sims: dict[str, np.ndarray], Y: np.ndarray, n_boot: int = N_BOOT,
              seed: int = SEED) -> pd.DataFrame:
    """Song-level bootstrap: rows = resamples, columns = candidates (same resamples for all)."""
    rng = np.random.default_rng(seed)
    n = len(Y)
    rows = []
    for _ in range(n_boot):
        idx = rng.integers(0, n, n)
        rows.append({c: rho(S, Y, idx) for c, S in sims.items()})
    return pd.DataFrame(rows)


def select(observed: dict[str, float], boot: pd.DataFrame, words: dict[str, int]) -> tuple[str, pd.DataFrame]:
    """Selection rule from prompts/candidates/README.md."""
    best = max(observed, key=lambda c: observed[c])
    rows = []
    for c in observed:
        d = (boot[c] - boot[best]).dropna()
        lo, hi = (np.quantile(d, [0.025, 0.975]) if len(d) else (np.nan, np.nan))
        tied = c == best or (len(d) > 0 and lo <= 0 <= hi)
        rows.append(dict(cand_id=c, rho=observed[c], diff_vs_best=observed[c] - observed[best],
                         ci_lo=lo, ci_hi=hi, tied=tied, words=words[c]))
    t = pd.DataFrame(rows)
    tied = t[t.tied].sort_values(["words", "rho"], ascending=[True, False])
    return tied.iloc[0].cand_id, t


def embed_candidates(songs: pd.DataFrame, cands: pd.DataFrame) -> dict[str, np.ndarray]:
    """cand_id -> n x n cosine matrix (rows in songs order). Includes 'none' (no instruction)."""
    from src.methods import qwen3emb
    from src.methods.base import cached_embed, l2_normalize

    ids = list(songs.song_id)
    items = dict(zip(songs.song_id, songs.lyrics_input))
    out = {}
    for c, ins in [("none", None)] + list(zip(cands.cand_id, cands.instruction)):
        if ins is None:
            enc = lambda texts: qwen3emb._load().encode(texts, batch_size=1, normalize_embeddings=True,
                                                         show_progress_bar=False)
            vecs = cached_embed("tune_none", items, qwen3emb.MODEL,
                                f"{qwen3emb.REVISION}+{qwen3emb.DTYPE}", "", enc)
        else:
            vecs = qwen3emb.embed(songs, ins, f"tune_{c}")
        X = l2_normalize(np.stack([vecs[i] for i in ids]))
        out[c] = X @ X.T
        print(f"  embedded {c}", file=sys.stderr)
    return out


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--adopt", action="store_true", help="write winners to prompts/qwen3_*.txt")
    p.add_argument("--n-boot", type=int, default=N_BOOT)
    args = p.parse_args(argv)

    split = json.loads((DATA / "splits.json").read_text())
    lab = load_labels(ANN / "song_labels.csv").set_index("song_id").loc[split["dev"]].reset_index()
    songs = load_songs().set_index("song_id").loc[split["dev"]].reset_index()[["song_id", "lyrics_input"]]
    cands = pd.read_csv(CANDIDATES, dtype=str, keep_default_na=False)
    Ys = target_matrices(lab)
    sims = embed_candidates(songs, cands)

    n = len(lab)
    md = ["# Dev check: Qwen3 instruction candidates", "",
          f"Dev songs: {n}; pairs: {n * (n - 1) // 2}. Targets are label-derived pair scores. "
          f"Song-level bootstrap: {args.n_boot} resamples, seed {SEED}. Selection rule: "
          "`prompts/candidates/README.md` (fixed before running).", ""]
    counts = []
    for tgt, Y in Ys.items():
        iu = np.triu_indices(n, 1)
        v = pd.Series(Y[iu]).value_counts().reindex([0, 1, 2], fill_value=0)
        counts.append(dict(target=tgt, score_0=v[0], score_1=v[1], score_2=v[2]))
    md += ["## Dev pair targets", "", md_table(pd.DataFrame(counts)), ""]

    winners = {}
    for tgt in ("situation", "emotion"):
        cs = cands[cands.target == tgt]
        obs = {c: rho(sims[c], Ys[tgt]) for c in cs.cand_id}
        boot = boot_rhos({c: sims[c] for c in cs.cand_id}, Ys[tgt], args.n_boot)
        words = {c: len(i.split()) for c, i in zip(cs.cand_id, cs.instruction)}
        win, table = select(obs, boot, words)
        other = "emotion" if tgt == "situation" else "situation"
        table["rho_other_target"] = [rho(sims[c], Ys[other]) for c in table.cand_id]
        table = table.merge(cs[["cand_id", "detail", "style"]], on="cand_id")
        winners[tgt] = win
        ref = rho(sims["none"], Ys[tgt])
        md += [f"## {tgt.capitalize()} candidates (rho vs. {tgt} score)", "",
               md_table(table[["cand_id", "detail", "style", "words", "rho", "diff_vs_best", "ci_lo",
                               "ci_hi", "tied", "rho_other_target"]], "{:.3f}"), "",
               f"Reference, no instruction: rho = {ref:.3f} (not a candidate).", ""]
        det = table.groupby("detail").rho.mean()
        md.append("Mean rho by detail level: " + ", ".join(f"{k} {v:.3f}" for k, v in det.items()) + ".")
        for g, sub in cs[cs.paraphrase_group != ""].groupby("paraphrase_group"):
            r = [obs[c] for c in sub.cand_id]
            md.append(f"Paraphrase spread {g}: {min(r):.3f} to {max(r):.3f} (gap {max(r) - min(r):.3f}).")
        md += ["", f"**Winner: `{win}`**: {cs.set_index('cand_id').at[win, 'instruction']}", ""]

    md += ["Dev has 15 songs, so these numbers are a sanity check, not evidence. "
           "Do not report them as results."]
    out = RESULTS / "dev_tuning.md"
    out.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Wrote {out.relative_to(RESULTS.parent)}; winners: {winners}")
    if args.adopt:
        for tgt, c in winners.items():
            text = cands.set_index("cand_id").at[c, "instruction"]
            (PROMPTS / PROMPT_FILES[tgt]).write_text(text + "\n", encoding="utf-8")
        print("Adopted winners into prompts/qwen3_*.txt (not frozen).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
