"""Evaluation (PLAN §4 steps 21 and 23-28).

    python -m src.evaluate --methods tfidf bge_m3 qwen3_emo qwen3_sit [--split eval|dev] [--n-boot 10000]

Inputs: data/pairs_<split>.csv, data/annotations/pair_gold_<split>.csv (agreed
ratings; a blank emotion or situation means unresolved and the pair is excluded),
results/scores/<method>.csv, data/song_pool.csv and, for RQ2, the agreed
data/annotations/song_labels.csv. The eval split refuses to run unless the
prompt files still match the hashes frozen in results/run_config.json.

Outputs (results/ for eval, results/dev/ for dev): summary.csv/.md,
summary_no_same_artist.csv, bootstrap.md, traps.csv/.md, rq2.csv, figures/,
and for dev dev_scores.md. Undefined metrics are NaN in CSV and "unavailable"
in markdown. Every method is scored on the same set of pairs.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import rankdata, t as t_dist

from src.common import (ANN, DATA, PROMPTS, RESULTS, SCORES, SEED, load_pool,
                        md_table, same_artist)

PROMPT_FILES = {"qwen3_emo": PROMPTS / "qwen3_emotion.txt",
                "qwen3_sit": PROMPTS / "qwen3_situation.txt"}
MIN_RQ2 = 10
CATEGORIES = ("TRUE_MATCH", "BROAD_TRAP", "FINE_TRAP")


# ---------------------------------------------------------------- freeze check
def sha256_file(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def check_frozen(run_config: Path, prompt_files: dict[str, Path], methods) -> None:
    """Refuse to evaluate on eval unless prompts match the frozen run_config."""
    if not Path(run_config).exists():
        raise SystemExit(f"{run_config} missing: settings must be frozen (PLAN step 21) "
                         "before running the eval split.")
    frozen = json.loads(Path(run_config).read_text()).get("prompts_sha256", {})
    for m in methods:
        if m not in prompt_files:
            continue
        if m not in frozen:
            raise SystemExit(f"{run_config} has no prompts_sha256 entry for {m}.")
        if sha256_file(prompt_files[m]) != frozen[m]:
            raise SystemExit(f"Prompt for {m} ({prompt_files[m].name}) changed since the "
                             "freeze; refusing to run on eval.")


# ---------------------------------------------------------------- statistics
def _constant(x) -> bool:
    x = np.asarray(x, dtype=float)
    return len(x) < 3 or np.ptp(x) == 0


def corr(x, y, kind: str = "spearman") -> tuple[float, float]:
    """(r, two-sided p); NaN if either input is constant or n < 3."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    if _constant(x) or _constant(y):
        return np.nan, np.nan
    if kind == "spearman":
        x, y = rankdata(x), rankdata(y)
    r = float(np.corrcoef(x, y)[0, 1])
    n = len(x)
    if abs(r) >= 1:
        return r, 0.0
    tt = r * np.sqrt((n - 2) / (1 - r * r))
    return r, float(2 * t_dist.sf(abs(tt), n - 2))


def summary_table(df: pd.DataFrame, methods) -> pd.DataFrame:
    rows = []
    for m in methods:
        rs, ps = corr(df[m], df["situation"])
        re_, pe = corr(df[m], df["emotion"])
        rows.append(dict(method=m, n_pairs=len(df),
                         spearman_situation=rs, spearman_situation_p=ps,
                         spearman_emotion=re_, spearman_emotion_p=pe,
                         pearson_situation=corr(df[m], df["situation"], "pearson")[0],
                         pearson_emotion=corr(df[m], df["emotion"], "pearson")[0]))
    return pd.DataFrame(rows)


def _row_spearman(xs: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Spearman of each row of xs (B, n) with the matching row of y (B, n); NaN if constant."""
    rx, ry = rankdata(xs, axis=1), rankdata(y, axis=1)
    rx = rx - rx.mean(axis=1, keepdims=True)
    ry = ry - ry.mean(axis=1, keepdims=True)
    den = np.sqrt((rx ** 2).sum(1) * (ry ** 2).sum(1))
    with np.errstate(invalid="ignore", divide="ignore"):
        out = (rx * ry).sum(1) / den
    out[den == 0] = np.nan
    return out


def bootstrap_diff(df: pd.DataFrame, m1: str, m2: str, rating: str,
                   n_boot: int = 10000, seed: int = SEED, chunk: int = 500) -> dict:
    """Paired bootstrap of rho(m1, rating) - rho(m2, rating) over pairs."""
    n = len(df)
    obs = corr(df[m1], df[rating])[0] - corr(df[m2], df[rating])[0]
    res = dict(n=n, observed=obs, lo=np.nan, hi=np.nan, share_pos=np.nan,
               dropped=0, n_boot=n_boot)
    if n < 3:
        res["dropped"] = n_boot
        return res
    rng = np.random.default_rng(seed)
    a, b, y = (df[c].to_numpy(float) for c in (m1, m2, rating))
    diffs = []
    for start in range(0, n_boot, chunk):
        k = min(chunk, n_boot - start)
        idx = rng.integers(0, n, size=(k, n))
        diffs.append(_row_spearman(a[idx], y[idx]) - _row_spearman(b[idx], y[idx]))
    d = np.concatenate(diffs)
    ok = d[~np.isnan(d)]
    res["dropped"] = int(len(d) - len(ok))
    if len(ok):
        res["lo"], res["hi"] = (float(v) for v in np.percentile(ok, [2.5, 97.5]))
        res["share_pos"] = float((ok > 0).mean())
    return res


def final_category(df: pd.DataFrame) -> pd.Series:
    """PLAN §2.4 final categories from agreed ratings ('' if none applies)."""
    cat = pd.Series("", index=df.index, dtype=object)
    cat[(df.emotion == 2) & (df.situation == 1)] = "FINE_TRAP"
    cat[(df.emotion == 2) & (df.situation == 0)] = "BROAD_TRAP"
    cat[df.situation == 2] = "TRUE_MATCH"
    return cat


def trap_score(trap: np.ndarray, match: np.ndarray) -> float:
    """Share of (trap, match) comparisons with trap score < match score; ties 0.5."""
    trap, match = np.asarray(trap, float), np.asarray(match, float)
    if len(trap) == 0 or len(match) == 0:
        return np.nan
    d = match[None, :] - trap[:, None]
    return float(((d > 0) + 0.5 * (d == 0)).mean())


def trap_table(df: pd.DataFrame, methods) -> pd.DataFrame:
    cat = final_category(df)
    match = df[cat == "TRUE_MATCH"]
    rows = []
    for m in methods:
        for c in ("BROAD_TRAP", "FINE_TRAP"):
            tr = df[cat == c]
            rows.append(dict(method=m, category=c, n_traps=len(tr), n_true_matches=len(match),
                             share_trap_scored_lower=trap_score(tr[m].to_numpy(), match[m].to_numpy())))
    return pd.DataFrame(rows)


def rq2_table(df: pd.DataFrame, methods, min_n: int = MIN_RQ2) -> pd.DataFrame:
    """Spearman with situation ratings among pairs sharing an emotion family."""
    rows = []
    if "same_emotion_family" not in df:
        return pd.DataFrame([dict(method=m, n_pairs=0, spearman_situation=np.nan,
                                  reason="song labels unavailable") for m in methods])
    sub = df[df.same_emotion_family == True]  # noqa: E712
    for m in methods:
        reason, r = "", np.nan
        if len(sub) < min_n:
            reason = f"fewer than {min_n} pairs"
        elif _constant(sub.situation):
            reason = "situation ratings constant in subset"
        elif _constant(sub[m]):
            reason = "method scores constant in subset"
        else:
            r = corr(sub[m], sub.situation)[0]
        rows.append(dict(method=m, n_pairs=len(sub), spearman_situation=r, reason=reason))
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- data assembly
def load_gold(path: Path) -> pd.DataFrame:
    g = pd.read_csv(path, dtype=str, keep_default_na=False)
    for c in ("emotion", "situation"):
        g[c] = pd.to_numeric(g[c].str.strip().replace("", np.nan), errors="coerce")
    return g[["pair_id", "emotion", "situation"]]


def build_frame(pairs: pd.DataFrame, gold: pd.DataFrame, pool: pd.DataFrame,
                scores: dict[str, pd.DataFrame], labels: pd.DataFrame | None = None
                ) -> tuple[pd.DataFrame, dict]:
    """One row per resolved pair scored by every method in `scores`."""
    df = pairs.merge(gold, on="pair_id", how="left")
    resolved = df.emotion.notna() & df.situation.notna()
    info = dict(n_pairs_file=len(df), n_unresolved=int((~resolved).sum()))
    df = df[resolved].copy()
    df[["emotion", "situation"]] = df[["emotion", "situation"]].astype(int)
    art = pool.set_index("song_id")["artist"].to_dict()
    df["artist_a"] = df.song_a.map(art).fillna("")
    df["artist_b"] = df.song_b.map(art).fillna("")
    df["same_artist"] = [same_artist(a, b) for a, b in zip(df.artist_a, df.artist_b)]
    if labels is not None:
        fam = labels.set_index("song_id")["emotion_family"].to_dict()
        fa, fb = df.song_a.map(fam), df.song_b.map(fam)
        df["same_emotion_family"] = (fa == fb) & fa.notna()
    for m, s in scores.items():
        df = df.merge(s[["pair_id", "score"]].rename(columns={"score": m}), on="pair_id", how="inner")
    info["n_scored"] = len(df)
    return df.reset_index(drop=True), info


# ---------------------------------------------------------------- markdown
def header(title: str, split: str, n: int, unresolved: int, extra: str = "") -> str:
    s = (f"# {title}\n\nSplit: **{split}**. Pairs evaluated: **{n}**. "
         f"Unresolved pairs excluded (blank rating or no gold row): **{unresolved}**.")
    return s + (" " + extra if extra else "") + "\n\n"


def bootstrap_section(df: pd.DataFrame, pair: tuple[str, str], n_boot: int, title: str) -> str:
    m1, m2 = pair
    out = [f"## {title}", ""]
    if m1 not in df or m2 not in df:
        return "\n".join(out + [f"unavailable: {m1} or {m2} has no scores.", ""])
    if len(df) < 10:
        return "\n".join(out + [f"unavailable: only {len(df)} pairs (need at least 10).", ""])
    rows = []
    for rating in ("situation", "emotion"):
        r = bootstrap_diff(df, m1, m2, rating, n_boot)
        rows.append(dict(rating=rating, n_pairs=r["n"], observed_diff=r["observed"],
                         ci95_low=r["lo"], ci95_high=r["hi"], share_diff_gt_0=r["share_pos"],
                         resamples_dropped_undefined=r["dropped"]))
    out += [f"Difference: rho({m1}) - rho({m2}) with the given rating; {n_boot} resamples of pairs "
            f"with replacement (seed {SEED}); 95% percentile interval.", "",
            md_table(pd.DataFrame(rows)), ""]
    return "\n".join(out)


LIMIT = ("Limitation: pairs share songs (each song appears in up to 3 pairs), so pairs are not "
         "fully independent and the intervals are probably somewhat too narrow. Exploratory.")


def write_outputs(df: pd.DataFrame, info: dict, methods: list[str], split: str, out: Path,
                  n_boot: int, boot_pair: tuple[str, str], has_labels: bool) -> None:
    out.mkdir(parents=True, exist_ok=True)
    n, unres = len(df), info["n_unresolved"]
    summ = summary_table(df, methods)
    summ.to_csv(out / "summary.csv", index=False)
    rq2 = rq2_table(df, methods)
    rq2.to_csv(out / "rq2.csv", index=False)
    md = header("Summary", split, n, unres)
    md += ("Spearman with agreed ratings (main result: situation). Cosine ranges differ "
           "across methods; compare orderings, not score levels.\n\n" + md_table(summ) + "\n\n")
    md += "## RQ2 subset: pairs whose songs share an emotion family\n\n"
    if not has_labels:
        md += "unavailable: data/annotations/song_labels.csv not found.\n\n"
    else:
        md += md_table(rq2) + "\n\n"

    # step 25: same-artist exclusion
    keep = df[~df.same_artist]
    n_ex = n - len(keep)
    summ2 = summary_table(keep, methods)
    summ2.to_csv(out / "summary_no_same_artist.csv", index=False)
    md += (f"## Excluding same-artist pairs\n\nExcluded {n_ex} same-artist pairs; {len(keep)} remain.\n\n"
           + md_table(summ2) + "\n")
    (out / "summary.md").write_text(md)

    boot = header("Paired bootstrap", split, n, unres) + LIMIT + "\n\n"
    boot += bootstrap_section(df, boot_pair, n_boot, "All evaluated pairs")
    boot += "\n" + bootstrap_section(keep, boot_pair, n_boot,
                                     f"Excluding same-artist pairs ({n_ex} excluded, {len(keep)} remain)")
    (out / "bootstrap.md").write_text(boot)

    # step 26: traps
    tt = trap_table(df, methods)
    tt.to_csv(out / "traps.csv", index=False)
    cat = final_category(df)
    counts = pd.DataFrame({"final_category": list(CATEGORIES) + [""],
                           "n": [int((cat == c).sum()) for c in CATEGORIES] + [int((cat == "").sum())]})
    counts["final_category"] = counts.final_category.replace("", "OTHER")
    cross = pd.crosstab(df.predicted_type, cat.replace("", "OTHER")).reset_index()
    tiers = (pd.crosstab(df.trap_tier.replace("", "none"), cat.replace("", "OTHER")).reset_index()
             if (cat.isin(["BROAD_TRAP", "FINE_TRAP"])).any() else None)
    tmd = header("Emotion traps", split, n, unres)
    tmd += ("Score = share of (trap, true match) comparisons where the method scores the trap lower "
            "(ties 0.5). 0.5 = cannot tell them apart; 1.0 = always ranks the trap lower.\n\n"
            + md_table(tt) + "\n\n## Final categories (agreed ratings)\n\n" + md_table(counts)
            + "\n\n## Predicted type x final category\n\n" + md_table(cross) + "\n\n")
    if tiers is not None:
        trap_rows = df[cat.isin(["BROAD_TRAP", "FINE_TRAP"])]
        tc = pd.crosstab(trap_rows.trap_tier.replace("", "none"), cat[trap_rows.index]).reset_index()
        tmd += "## trap_tier among final traps (by drawn tier)\n\n" + md_table(tc) + "\n"
    else:
        tmd += "## trap_tier among final traps\n\nunavailable: no final traps.\n"
    (out / "traps.md").write_text(tmd)

    if split == "dev":
        write_dev_scores(df, methods, out, n, unres)
    plot_figures(df, methods, out / "figures")


def write_dev_scores(df: pd.DataFrame, methods, out: Path, n: int, unres: int) -> None:
    d = df[["pair_id", "predicted_type", "emotion", "situation"]].copy()
    d = d.rename(columns={"emotion": "emo_gold", "situation": "sit_gold"})
    for m in methods:
        d[f"{m}_score"] = df[m].round(4)
        d[f"{m}_rank"] = rankdata(-df[m].to_numpy(float), method="average")
    cols = [c for c in d.columns if c.endswith("_rank")]
    d[cols] = d[cols].astype(float)
    txt = header("Dev scores (sanity check, step 21)", "dev", n, unres,
                 "Rank 1 = most similar within the method.")
    txt += md_table(d, floatfmt="{:.4g}") + "\n"
    (out / "dev_scores.md").write_text(txt)


def plot_figures(df: pd.DataFrame, methods, fig_dir: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    for rating in ("situation", "emotion"):
        fig, axes = plt.subplots(1, len(methods), figsize=(3.2 * len(methods), 3.6), squeeze=False)
        for ax, m in zip(axes[0], methods):
            groups = [df.loc[df[rating] == r, m].to_numpy(float) for r in (0, 1, 2)]
            ax.boxplot([g for g in groups], positions=[0, 1, 2], widths=0.5,
                       showfliers=False, manage_ticks=False)
            for r, g in enumerate(groups):
                ax.scatter(r + rng.uniform(-0.15, 0.15, len(g)), g, s=14, alpha=0.7, zorder=3)
            ax.set_xticks([0, 1, 2])
            ax.set_xlabel(f"{rating} rating")
            ax.set_title(m)
        axes[0][0].set_ylabel("similarity score")
        fig.tight_layout()
        fig.savefig(fig_dir / f"scores_by_{rating}.png", dpi=150)
        plt.close(fig)


# ---------------------------------------------------------------- driver
def main(argv=None, *, out_dir: Path | None = None, pairs_path: Path | None = None,
         gold_path: Path | None = None, scores_dir: Path = SCORES, pool_path: Path | None = None,
         labels_path: Path | None = None, run_config: Path | None = None,
         prompt_files: dict[str, Path] | None = None,
         boot_pair: tuple[str, str] = ("qwen3_sit", "qwen3_emo")) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--methods", nargs="+", required=True)
    p.add_argument("--split", choices=["eval", "dev"], default="eval")
    p.add_argument("--n-boot", type=int, default=10000)
    args = p.parse_args(argv)
    split = args.split

    out = Path(out_dir) if out_dir else (RESULTS if split == "eval" else RESULTS / "dev")
    pairs_path = Path(pairs_path or DATA / f"pairs_{split}.csv")
    gold_path = Path(gold_path or ANN / f"pair_gold_{split}.csv")
    pool_path = Path(pool_path or DATA / "song_pool.csv")
    labels_path = Path(labels_path or ANN / "song_labels.csv")
    run_config = Path(run_config or RESULTS / "run_config.json")

    if split == "eval":
        check_frozen(run_config, prompt_files or PROMPT_FILES, args.methods)
    for f in (pairs_path, gold_path):
        if not f.exists():
            raise SystemExit(f"{f} missing.")

    pool = load_pool(pool_path)
    pairs = pd.read_csv(pairs_path, dtype=str, keep_default_na=False)
    scores = {}
    for m in args.methods:
        f = Path(scores_dir) / f"{m}.csv"
        if not f.exists():
            print(f"WARNING: {f} missing; skipping {m}.", file=sys.stderr)
            continue
        s = pd.read_csv(f, dtype={"pair_id": str})
        if "split" in s:
            s = s[s.split == split]
        scores[m] = s
    if not scores:
        raise SystemExit("No score files found for the requested methods.")
    methods = list(scores)

    labels = None
    if labels_path.exists():
        from src.validate_annotations import load_labels
        ids = sorted(set(pairs.song_a) | set(pairs.song_b))
        labels = load_labels(labels_path, None)
        labels = labels[labels.song_id.isin(ids)]
    df, info = build_frame(pairs, load_gold(gold_path), pool, scores, labels)
    print(f"{split}: {info['n_scored']} pairs scored by all of {methods}; "
          f"{info['n_unresolved']} unresolved excluded.")
    write_outputs(df, info, methods, split, out, args.n_boot, boot_pair, labels is not None)
    print(f"Wrote results to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
