"""Report figures for the eval findings (after freezing).

    python -m src.figures

Writes results/figures/findings_*.png (static, light mode, for the report and slides):
  1 correlations       Spearman with situation and emotion, and within emotion families (RQ1, RQ2)
  2 instruction_effect qwen3_sit - qwen3_emo, with and without same-artist pairs (H1)
  3 traps              how often each method ranks a trap below a true match (H2, RQ3)
  4 where_pairs_land   percentile of true matches, traps and other pairs per method
All intervals are song-level bootstrap 95% intervals (10,000 resamples, seed 13).
Palette: reference categorical slots 1-3 (validated all-pairs for three series).
"""
from __future__ import annotations

import sys

import numpy as np
import pandas as pd

from src.common import RESULTS, SEED
from src.error_analysis import METHODS, load_eval_frame
from src.evaluate import bootstrap_diff, ci, corr, song_bootstrap, trap_score

N_BOOT = 10000
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"
LABEL = {"tfidf": "TF-IDF", "bge_m3": "BGE-M3\n(no instruction)",
         "qwen3_emo": "Qwen3\nemotion instruction", "qwen3_sit": "Qwen3\nsituation instruction"}
OUT = RESULTS / "figures"


def _style():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({
        "font.size": 10, "axes.edgecolor": GRID, "axes.labelcolor": TEXT2, "xtick.color": TEXT2,
        "ytick.color": TEXT, "axes.spines.top": False, "axes.spines.right": False,
        "axes.spines.left": False, "axes.grid": True, "axes.grid.axis": "x", "grid.color": GRID,
        "grid.linewidth": 0.8, "axes.axisbelow": True, "legend.frameon": False,
        "figure.dpi": 100, "ytick.major.size": 0, "savefig.dpi": 200, "savefig.bbox": "tight"})
    return plt


def _title(fig, ax, title, subtitle):
    fig.text(0.0, 1.10, title, fontsize=13, weight="bold", color=TEXT, transform=ax.transAxes)
    fig.text(0.0, 1.03, subtitle, fontsize=9.5, color=TEXT2, transform=ax.transAxes)


def trap_boot(df: pd.DataFrame, m: str, cat: str, n_boot: int = N_BOOT, seed: int = SEED) -> np.ndarray:
    """Song-level bootstrap of trap_score (same resampling scheme as evaluate.song_bootstrap)."""
    songs = np.array(sorted(set(df.song_a) | set(df.song_b)))
    pos = {s: i for i, s in enumerate(songs)}
    T, M = df[df.category == cat], df[df.category == "TRUE_MATCH"]
    C = (M[m].to_numpy()[None, :] > T[m].to_numpy()[:, None]) + \
        0.5 * (M[m].to_numpy()[None, :] == T[m].to_numpy()[:, None])
    rng = np.random.default_rng(seed)
    cnt = np.stack([np.bincount(rng.integers(0, len(songs), len(songs)), minlength=len(songs))
                    for _ in range(n_boot)])
    wt = cnt[:, T.song_a.map(pos)] * cnt[:, T.song_b.map(pos)]
    wm = cnt[:, M.song_a.map(pos)] * cnt[:, M.song_b.map(pos)]
    den = wt.sum(1) * wm.sum(1)
    with np.errstate(invalid="ignore", divide="ignore"):
        out = np.einsum("bt,tm,bm->b", wt, C, wm) / den
    out[den == 0] = np.nan
    return out


def fig_correlations(plt, df, boot_all, boot_rq2, rq2):
    rows = []
    for m in METHODS:
        for key, b, sub, lab, col in (("situation", boot_all, df, "Situation, all pairs", BLUE),
                                      ("emotion", boot_all, df, "Emotion, all pairs", ORANGE),
                                      ("situation", boot_rq2, rq2, "Situation, pairs sharing an emotion family (RQ2)", AQUA)):
            lo, hi, _ = ci(b[(m, key)])
            rows.append((m, lab, col, corr(sub[m], sub[key])[0], lo, hi))
    fig, ax = plt.subplots(figsize=(8, 4.6))
    offs = {BLUE: -0.22, ORANGE: 0.0, AQUA: 0.22}
    for i, m in enumerate(METHODS):
        for mm, lab, col, r, lo, hi in [x for x in rows if x[0] == m]:
            y = i + offs[col]
            ax.plot([lo, hi], [y, y], color=col, lw=2, solid_capstyle="round")
            ax.plot(r, y, "o", ms=8, color=col, mec="white", mew=2, label=lab if i == 0 else None)
            ax.text(hi + 0.012, y, f"{r:.2f}", va="center", fontsize=8.5, color=TEXT2)
    ax.axvline(0, color=TEXT2, lw=1)
    ax.set_yticks(range(len(METHODS)), [LABEL[m] for m in METHODS])
    ax.invert_yaxis()
    ax.set_xlim(-0.32, 0.5)
    ax.set_xlabel("Spearman correlation with label-derived pair scores (dot = estimate, line = 95% interval)")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=1, fontsize=9)
    _title(fig, ax, "Models track situation weakly, and only across emotion families",
           f"Eval: {len(df)} pairs from {len(set(df.song_a) | set(df.song_b))} songs. "
           f"Within the {len(rq2)} same-emotion-family pairs, every method is near 0.")
    fig.savefig(OUT / "findings_1_correlations.png")
    plt.close(fig)


def fig_instruction(plt, df):
    keep = df[~df.same_artist]
    rows = []
    for name, sub in (("all pairs", df), ("no same-artist pairs", keep)):
        b = song_bootstrap(sub, ["qwen3_sit", "qwen3_emo"], n_boot=N_BOOT)
        for key in ("situation", "emotion"):
            r = bootstrap_diff(sub, "qwen3_sit", "qwen3_emo", key, N_BOOT, boot=b)
            rows.append((key, name, r["observed"], r["lo"], r["hi"]))
    fig, ax = plt.subplots(figsize=(8, 3.4))
    ys = {("situation", "all pairs"): 0, ("situation", "no same-artist pairs"): 0.3,
          ("emotion", "all pairs"): 1.2, ("emotion", "no same-artist pairs"): 1.5}
    for key, name, d, lo, hi in rows:
        y, col = ys[(key, name)], (BLUE if key == "situation" else ORANGE)
        ax.plot([lo, hi], [y, y], color=col, lw=2, solid_capstyle="round")
        ax.plot(d, y, "o" if name == "all pairs" else "D", ms=8, color=col if name == "all pairs" else "white",
                mec=col, mew=2)
        ax.text(hi + 0.01, y, f"{d:+.2f}  ({name})", va="center", fontsize=8.5, color=TEXT2)
    ax.axvline(0, color=TEXT2, lw=1)
    ax.set_yticks([0.15, 1.35], ["Agreement with\nsituation scores", "Agreement with\nemotion scores"])
    ax.invert_yaxis()
    ax.set_xlim(-0.32, 0.3)
    ax.set_xlabel("ρ(situation instruction) − ρ(emotion instruction), 95% interval")
    ax.text(-0.31, 1.95, "← emotion instruction agrees more", fontsize=8.5, color=TEXT2)
    ax.text(0.29, 1.95, "situation instruction agrees more →", fontsize=8.5, color=TEXT2, ha="right")
    _title(fig, ax, "The situation instruction did not beat the emotion instruction (H1)",
           "It loses some emotion information without gaining situation information.")
    fig.savefig(OUT / "findings_2_instruction_effect.png")
    plt.close(fig)


def fig_traps(plt, df):
    n_t = {c: int((df.category == c).sum()) for c in ("BROAD_TRAP", "FINE_TRAP", "TRUE_MATCH")}
    fig, ax = plt.subplots(figsize=(8, 4.2))
    for i, m in enumerate(METHODS):
        for cat, col, off, lab in (("BROAD_TRAP", BLUE, -0.15, f"Broad trap: same emotion, different situation family (n={n_t['BROAD_TRAP']})"),
                                   ("FINE_TRAP", ORANGE, 0.15, f"Fine trap: same emotion and family, different experience (n={n_t['FINE_TRAP']})")):
            T, M = df[df.category == cat], df[df.category == "TRUE_MATCH"]
            s = trap_score(T[m].to_numpy(), M[m].to_numpy())
            lo, hi, _ = ci(trap_boot(df, m, cat))
            y = i + off
            ax.plot([lo, hi], [y, y], color=col, lw=2, solid_capstyle="round")
            ax.plot(s, y, "o", ms=8, color=col, mec="white", mew=2, label=lab if i == 0 else None)
            ax.text(hi + 0.012, y, f"{s:.2f}", va="center", fontsize=8.5, color=TEXT2)
    ax.axvline(0.5, color=TEXT2, lw=1, ls=(0, (4, 3)))
    ax.text(0.5, -0.62, "0.5 = can't tell traps from matches", ha="center", fontsize=8.5, color=TEXT2)
    ax.set_yticks(range(len(METHODS)), [LABEL[m] for m in METHODS])
    ax.set_ylim(len(METHODS) - 0.5, -0.8)
    ax.set_xlim(0, 1)
    ax.set_xlabel(f"Share of (trap, true match) comparisons where the trap is scored lower "
                  f"({n_t['TRUE_MATCH']} true matches); 1.0 = always avoids the trap")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=1, fontsize=9)
    _title(fig, ax, "No method avoids emotion traps (H2)",
           "Broad traps sit at chance; the Qwen3 models rank most fine traps above true matches.")
    fig.savefig(OUT / "findings_3_traps.png")
    plt.close(fig)


def fig_where(plt, df):
    cats = [("TRUE_MATCH", "True match"), ("FINE_TRAP", "Fine trap"), ("BROAD_TRAP", "Broad trap"),
            ("OTHER", "Other pairs")]
    colors = {"TRUE_MATCH": BLUE, "FINE_TRAP": ORANGE, "BROAD_TRAP": ORANGE, "OTHER": "#b3b3b3"}
    fig, axes = plt.subplots(1, len(METHODS), figsize=(11, 3.6), sharey=True)
    rng = np.random.default_rng(SEED)
    for ax, m in zip(axes, METHODS):
        for j, (c, _) in enumerate(cats):
            v = df.loc[df.category == c, f"{m}_pct"].to_numpy()
            if c != "OTHER":
                ax.scatter(v, j + rng.uniform(-0.18, 0.18, len(v)), s=9, color=colors[c], alpha=0.55, lw=0)
            q1, med, q3 = np.percentile(v, [25, 50, 75])
            ax.plot([q1, q3], [j, j], color=TEXT, lw=3, solid_capstyle="butt", alpha=0.8)
            ax.plot(med, j, "|", ms=14, mew=2.5, color=TEXT)
        ax.axvline(50, color=TEXT2, lw=1, ls=(0, (4, 3)))
        ax.set_xlim(0, 100)
        ax.set_title(LABEL[m].replace("\n", " "), fontsize=9.5, color=TEXT)
        ax.set_xticks([0, 50, 100])
    axes[0].set_yticks(range(len(cats)), [n for _, n in cats])
    axes[0].invert_yaxis()
    fig.supxlabel("Percentile among all eval pairs for that method (100 = scored most similar). "
                  "Bar = middle half, tick = median.", fontsize=9, color=TEXT2, y=-0.04)
    fig.text(0.0, 1.26, "True matches are barely ranked above other pairs; traps rank as high or higher",
             fontsize=13, weight="bold", color=TEXT, transform=axes[0].transAxes)
    fig.text(0.0, 1.18, "A model that recognized situations would push true matches right and traps left.",
             fontsize=9.5, color=TEXT2, transform=axes[0].transAxes)
    fig.savefig(OUT / "findings_4_where_pairs_land.png")
    plt.close(fig)


def main(argv=None) -> int:
    plt = _style()
    OUT.mkdir(parents=True, exist_ok=True)
    df = load_eval_frame()
    rq2 = df[df.same_emotion_family]
    boot_all = song_bootstrap(df, list(METHODS), n_boot=N_BOOT)
    boot_rq2 = song_bootstrap(rq2, list(METHODS), ratings=("situation",), n_boot=N_BOOT)
    fig_correlations(plt, df, boot_all, boot_rq2, rq2)
    fig_instruction(plt, df)
    fig_traps(plt, df)
    fig_where(plt, df)
    print("Wrote results/figures/findings_1..4 *.png")
    return 0


if __name__ == "__main__":
    sys.exit(main())
