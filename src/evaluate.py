"""Evaluation (PLAN §4 steps 21 and 23-28).

    python -m src.evaluate --methods tfidf bge_m3 qwen3_emo qwen3_sit [--split eval|dev] [--n-boot 10000]

Since 2026-12-14 there are no hand pair ratings. Every pair in data/pairs_<split>.csv
(all unordered pairs within the split, from src.pairs) gets label-derived scores from
the agreed data/annotations/song_labels.csv:
    situation 2 = same central experience, 1 = same family, 0 = different family;
    emotion   2 = same emotion,            1 = same family, 0 = different family.
Pairs with a song labeled UNCLEAR are left out (situation undefined) and counted.
Models never see these labels. The eval split refuses to run unless the prompt files
still match the hashes frozen in results/run_config.json.

Uncertainty: pairs share songs, so intervals come from a song-level bootstrap
(resample songs with replacement, keep every pair between two drawn songs, counted
once per draw of each song). Pair-level p-values assume independent pairs and are
too small; they are kept in the CSV for reference only.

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
    """sha256 of the instruction text as the model receives it (stripped), matching
    run_methods.freeze. Any change to the wording changes the hash."""
    return hashlib.sha256(Path(path).read_text(encoding="utf-8").strip().encode("utf-8")).hexdigest()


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


def summary_table(df: pd.DataFrame, methods, boot: dict | None = None) -> pd.DataFrame:
    """Spearman per method; with `boot` (from song_bootstrap) adds song-level 95% intervals."""
    rows = []
    for m in methods:
        rs, ps = corr(df[m], df["situation"])
        re_, pe = corr(df[m], df["emotion"])
        cis = {}
        if boot is not None:
            for r in ("situation", "emotion"):
                lo, hi, _ = ci(boot[(m, r)])
                cis[f"{r}_ci95_low"], cis[f"{r}_ci95_high"] = lo, hi
        rows.append(dict(method=m, n_pairs=len(df),
                         spearman_situation=rs,
                         situation_ci95_low=cis.get("situation_ci95_low", np.nan),
                         situation_ci95_high=cis.get("situation_ci95_high", np.nan),
                         spearman_emotion=re_,
                         emotion_ci95_low=cis.get("emotion_ci95_low", np.nan),
                         emotion_ci95_high=cis.get("emotion_ci95_high", np.nan),
                         spearman_situation_p=ps, spearman_emotion_p=pe,
                         pearson_situation=corr(df[m], df["situation"], "pearson")[0],
                         pearson_emotion=corr(df[m], df["emotion"], "pearson")[0]))
    return pd.DataFrame(rows)


def _spearman_w(x: np.ndarray, y: np.ndarray, w: np.ndarray) -> float:
    """Spearman of x and y with each pair repeated w times; NaN if undefined."""
    keep = w > 0
    xs, ys = np.repeat(x[keep], w[keep]), np.repeat(y[keep], w[keep])
    return corr(xs, ys)[0] if len(xs) >= 3 else np.nan


def song_bootstrap(df: pd.DataFrame, cols, ratings=("situation", "emotion"),
                   n_boot: int = 10000, seed: int = SEED) -> dict[tuple[str, str], np.ndarray]:
    """Song-level bootstrap. Returns {(col, rating): array of n_boot rhos (NaN if undefined)}.

    Each resample draws len(songs) songs with replacement; a pair (a, b) then counts
    count(a) * count(b) times. All columns share the same resamples (paired)."""
    songs = np.array(sorted(set(df.song_a) | set(df.song_b)))
    pos = {s: i for i, s in enumerate(songs)}
    ia, ib = df.song_a.map(pos).to_numpy(), df.song_b.map(pos).to_numpy()
    rng = np.random.default_rng(seed)
    vals = {(c, r): df[c].to_numpy(float) for c in cols for r in ratings}
    ys = {r: df[r].to_numpy(float) for r in ratings}
    out = {k: np.full(n_boot, np.nan) for k in vals}
    for b in range(n_boot):
        cnt = np.bincount(rng.integers(0, len(songs), len(songs)), minlength=len(songs))
        w = cnt[ia] * cnt[ib]
        for (c, r), x in vals.items():
            out[(c, r)][b] = _spearman_w(x, ys[r], w)
    return out


def ci(a: np.ndarray) -> tuple[float, float, int]:
    """95% percentile interval of the defined values, and how many were undefined."""
    ok = a[~np.isnan(a)]
    if not len(ok):
        return np.nan, np.nan, len(a)
    lo, hi = np.percentile(ok, [2.5, 97.5])
    return float(lo), float(hi), int(len(a) - len(ok))


def bootstrap_diff(df: pd.DataFrame, m1: str, m2: str, rating: str,
                   n_boot: int = 10000, seed: int = SEED, boot: dict | None = None) -> dict:
    """Song-level paired bootstrap of rho(m1, rating) - rho(m2, rating)."""
    obs = corr(df[m1], df[rating])[0] - corr(df[m2], df[rating])[0]
    res = dict(n=len(df), observed=obs, lo=np.nan, hi=np.nan, share_pos=np.nan,
               dropped=n_boot, n_boot=n_boot)
    if len(df) < 3:
        return res
    boot = boot or song_bootstrap(df, [m1, m2], [rating], n_boot, seed)
    d = boot[(m1, rating)] - boot[(m2, rating)]
    res["lo"], res["hi"], res["dropped"] = ci(d)
    ok = d[~np.isnan(d)]
    if len(ok):
        res["share_pos"] = float((ok > 0).mean())
    return res


def final_category(df: pd.DataFrame) -> pd.Series:
    """PLAN §2.4 final categories from label-derived scores ('' if none applies)."""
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
    """Spearman with situation scores among pairs sharing an emotion family."""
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
            reason = "situation scores constant in subset"
        elif _constant(sub[m]):
            reason = "method scores constant in subset"
        else:
            r = corr(sub[m], sub.situation)[0]
        rows.append(dict(method=m, n_pairs=len(sub), spearman_situation=r, reason=reason))
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- data assembly
UNCLEAR = "UNCLEAR"


def label_scores(pairs: pd.DataFrame, labels: pd.DataFrame) -> pd.DataFrame:
    """Label-derived situation and emotion scores (0/1/2) for each pair; NaN situation and
    emotion if either song is UNCLEAR or has no label."""
    lab = labels.set_index("song_id")
    out = pairs[["pair_id"]].copy()
    get = lambda col, side: pairs[side].map(lab[col])  # noqa: E731
    for name, fine, broad in (("situation", "central_experience", "situation_family"),
                              ("emotion", "emotion", "emotion_family")):
        fa, fb, ba, bb = get(fine, "song_a"), get(fine, "song_b"), get(broad, "song_a"), get(broad, "song_b")
        out[name] = np.where(fa == fb, 2, np.where(ba == bb, 1, 0)).astype(float)
        out.loc[fa.isna() | fb.isna(), name] = np.nan
    unclear = (get("situation_family", "song_a") == UNCLEAR) | (get("situation_family", "song_b") == UNCLEAR)
    out.loc[unclear, ["situation", "emotion"]] = np.nan
    return out


def build_frame(pairs: pd.DataFrame, labels: pd.DataFrame, pool: pd.DataFrame,
                scores: dict[str, pd.DataFrame]) -> tuple[pd.DataFrame, dict]:
    """One row per evaluable pair scored by every method in `scores`."""
    df = pairs.drop(columns=[c for c in ("same_artist",) if c in pairs]).merge(
        label_scores(pairs, labels), on="pair_id", how="left")
    resolved = df.emotion.notna() & df.situation.notna()
    info = dict(n_pairs_file=len(df), n_excluded=int((~resolved).sum()))
    df = df[resolved].copy()
    df[["emotion", "situation"]] = df[["emotion", "situation"]].astype(int)
    art = pool.set_index("song_id")["artist"].to_dict()
    df["artist_a"] = df.song_a.map(art).fillna("")
    df["artist_b"] = df.song_b.map(art).fillna("")
    df["same_artist"] = [same_artist(a, b) for a, b in zip(df.artist_a, df.artist_b)]
    fam = labels.set_index("song_id")["emotion_family"].to_dict()
    fa, fb = df.song_a.map(fam), df.song_b.map(fam)
    df["same_emotion_family"] = (fa == fb) & fa.notna()
    for m, s in scores.items():
        df = df.merge(s[["pair_id", "score"]].rename(columns={"score": m}), on="pair_id", how="inner")
    info["n_scored"] = len(df)
    info["n_songs"] = len(set(df.song_a) | set(df.song_b))
    return df.reset_index(drop=True), info


# ---------------------------------------------------------------- markdown
def header(title: str, split: str, n: int, excluded: int, extra: str = "") -> str:
    s = (f"# {title}\n\nSplit: **{split}**. Pairs evaluated: **{n}** (all pairs within the split; "
         f"scores derived from agreed song labels). Pairs with an UNCLEAR song excluded: **{excluded}**.")
    return s + (" " + extra if extra else "") + "\n\n"


def bootstrap_section(df: pd.DataFrame, pair: tuple[str, str], n_boot: int, title: str,
                      boot: dict | None) -> str:
    m1, m2 = pair
    out = [f"## {title}", ""]
    if m1 not in df or m2 not in df:
        return "\n".join(out + [f"unavailable: {m1} or {m2} has no scores.", ""])
    if len(df) < 10:
        return "\n".join(out + [f"unavailable: only {len(df)} pairs (need at least 10).", ""])
    rows = []
    for rating in ("situation", "emotion"):
        r = bootstrap_diff(df, m1, m2, rating, n_boot, boot=boot)
        rows.append(dict(rating=rating, n_pairs=r["n"], observed_diff=r["observed"],
                         ci95_low=r["lo"], ci95_high=r["hi"], share_diff_gt_0=r["share_pos"],
                         resamples_dropped_undefined=r["dropped"]))
    out += [f"Difference: rho({m1}) - rho({m2}) with the given label-derived score; {n_boot} "
            f"song-level resamples (seed {SEED}); 95% percentile interval.", "",
            md_table(pd.DataFrame(rows)), ""]
    return "\n".join(out)


LIMIT = ("Pairs share songs, so intervals come from resampling songs, not pairs. With few songs "
         "the intervals are wide; results are exploratory. Pair-level p-values in summary.csv "
         "assume independent pairs and are too small; use the intervals.")


def write_outputs(df: pd.DataFrame, info: dict, methods: list[str], split: str, out: Path,
                  n_boot: int, boot_pair: tuple[str, str]) -> None:
    out.mkdir(parents=True, exist_ok=True)
    n, exc = len(df), info["n_excluded"]
    keep = df[~df.same_artist]
    n_ex = n - len(keep)
    boot_all = song_bootstrap(df, methods, n_boot=n_boot)
    boot_keep = song_bootstrap(keep, methods, n_boot=n_boot)

    summ = summary_table(df, methods, boot_all)
    summ.to_csv(out / "summary.csv", index=False)
    rq2 = rq2_table(df, methods)
    rq2.to_csv(out / "rq2.csv", index=False)
    show = ["method", "n_pairs", "spearman_situation", "situation_ci95_low", "situation_ci95_high",
            "spearman_emotion", "emotion_ci95_low", "emotion_ci95_high"]
    md = header("Summary", split, n, exc, f"Songs: **{info['n_songs']}**.")
    md += ("Spearman with label-derived scores (main result: situation), with song-level 95% "
           f"intervals ({n_boot} resamples). Cosine ranges differ across methods; compare "
           "orderings, not score levels. " + LIMIT + "\n\n" + md_table(summ[show]) + "\n\n")
    md += "## RQ2 subset: pairs whose songs share an emotion family\n\n" + md_table(rq2) + "\n\n"

    # step 25: same-artist exclusion
    summ2 = summary_table(keep, methods, boot_keep)
    summ2.to_csv(out / "summary_no_same_artist.csv", index=False)
    md += (f"## Excluding same-artist pairs\n\nExcluded {n_ex} same-artist pairs; {len(keep)} remain.\n\n"
           + md_table(summ2[show]) + "\n")
    (out / "summary.md").write_text(md)

    bmd = header("Paired bootstrap", split, n, exc) + LIMIT + "\n\n"
    bmd += bootstrap_section(df, boot_pair, n_boot, "All evaluated pairs", boot_all)
    bmd += "\n" + bootstrap_section(keep, boot_pair, n_boot,
                                     f"Excluding same-artist pairs ({n_ex} excluded, {len(keep)} remain)",
                                     boot_keep)
    (out / "bootstrap.md").write_text(bmd)

    # step 26: traps
    tt = trap_table(df, methods)
    tt.to_csv(out / "traps.csv", index=False)
    cat = final_category(df)
    counts = pd.DataFrame({"final_category": list(CATEGORIES) + ["OTHER"],
                           "n": [int((cat == c).sum()) for c in CATEGORIES] + [int((cat == "").sum())]})
    tmd = header("Emotion traps", split, n, exc)
    tmd += ("Categories from label-derived scores: true match = same central experience; broad trap = "
            "same emotion, different situation family; fine trap = same emotion, same family, "
            "different central experience.\n\nScore = share of (trap, true match) comparisons where "
            "the method scores the trap lower (ties 0.5). 0.5 = cannot tell them apart; 1.0 = always "
            "ranks the trap lower.\n\n" + md_table(tt) + "\n\n## Category counts\n\n"
            + md_table(counts) + "\n")
    (out / "traps.md").write_text(tmd)

    if split == "dev":
        write_dev_scores(df, methods, out, n, exc)
    plot_figures(df, methods, out / "figures")


def write_dev_scores(df: pd.DataFrame, methods, out: Path, n: int, exc: int) -> None:
    d = df[["pair_id", "predicted_type", "emotion", "situation"]].copy()
    d = d.rename(columns={"emotion": "emo_gold", "situation": "sit_gold"})
    for m in methods:
        d[f"{m}_score"] = df[m].round(4)
        d[f"{m}_rank"] = rankdata(-df[m].to_numpy(float), method="average")
    cols = [c for c in d.columns if c.endswith("_rank")]
    d[cols] = d[cols].astype(float)
    txt = header("Dev scores (sanity check, step 21)", "dev", n, exc,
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
            ax.set_xlabel(f"{rating} score (from labels)")
            ax.set_title(m)
        axes[0][0].set_ylabel("similarity score")
        fig.tight_layout()
        fig.savefig(fig_dir / f"scores_by_{rating}.png", dpi=150)
        plt.close(fig)


# ---------------------------------------------------------------- driver
def main(argv=None, *, out_dir: Path | None = None, pairs_path: Path | None = None,
         scores_dir: Path = SCORES, pool_path: Path | None = None,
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
    pool_path = Path(pool_path or DATA / "song_pool.csv")
    labels_path = Path(labels_path or ANN / "song_labels.csv")
    run_config = Path(run_config or RESULTS / "run_config.json")

    if split == "eval":
        check_frozen(run_config, prompt_files or PROMPT_FILES, args.methods)
    for f in (pairs_path, labels_path):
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

    from src.validate_annotations import load_labels
    labels = load_labels(labels_path, None)
    df, info = build_frame(pairs, labels, pool, scores)
    print(f"{split}: {info['n_scored']} pairs ({info['n_songs']} songs) scored by all of {methods}; "
          f"{info['n_excluded']} pairs with an UNCLEAR song excluded.")
    write_outputs(df, info, methods, split, out, args.n_boot, boot_pair)
    print(f"Wrote results to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
