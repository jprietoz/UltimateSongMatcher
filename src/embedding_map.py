"""Embedding map of the eval songs (after freezing; PLAN Phase 7, figure).

    python -m src.embedding_map [--split eval]

Like INSTRUCTOR's Figure 7 (Su et al. 2023 [VERIFY]): does the instruction move songs with
the same situation closer together? For bge_m3, qwen3_emo and qwen3_sit it writes
- results/figures/embedding_map_<split>.png: 2-D t-SNE (cosine, seed 13), one panel per
  method, colored by situation family, marker by emotion family;
- results/embedding_map_<split>.md: cosine silhouette by situation family and by emotion
  family, from the full embeddings (the plot is only an illustration).
Labels are used only to color and score, never as model input. On eval it refuses to run
unless the prompts match results/run_config.json.
"""
from __future__ import annotations

import argparse
import json
import sys

import numpy as np
import pandas as pd

from src.common import ANN, DATA, RESULTS, SEED, load_songs, md_table
from src.validate_annotations import load_labels

METHODS = ("bge_m3", "qwen3_emo", "qwen3_sit")
GROUPS = ("situation_family", "emotion_family")


def silhouettes(X: np.ndarray, lab: pd.DataFrame) -> dict[str, float]:
    from sklearn.metrics import silhouette_score
    out = {}
    for g in GROUPS:
        y = lab[g].to_numpy()
        ok = pd.Series(y).map(pd.Series(y).value_counts()) >= 2  # singletons have no silhouette
        out[g] = (float(silhouette_score(X[ok.to_numpy()], y[ok.to_numpy()], metric="cosine"))
                  if ok.sum() > 2 and len(set(y[ok.to_numpy()])) > 1 else np.nan)
    return out


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--split", default="eval", choices=["dev", "eval"])
    args = p.parse_args(argv)
    if args.split == "eval":
        from src.evaluate import PROMPT_FILES, check_frozen
        check_frozen(RESULTS / "run_config.json", PROMPT_FILES, ["qwen3_emo", "qwen3_sit"])

    import importlib

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from sklearn.manifold import TSNE

    from src.methods.base import l2_normalize

    ids = json.loads((DATA / "splits.json").read_text())[args.split]
    lab = load_labels(ANN / "song_labels.csv").set_index("song_id").loc[ids].reset_index()
    songs = load_songs().set_index("song_id").loc[ids].reset_index()[["song_id", "lyrics_input"]]

    fams = sorted(lab.situation_family.unique())
    colors = dict(zip(fams, plt.get_cmap("tab10").colors))
    markers = dict(zip(sorted(lab.emotion_family.unique()), "osD^vP"))
    fig, axes = plt.subplots(1, len(METHODS), figsize=(5 * len(METHODS), 5))
    rows = []
    for ax, m in zip(axes, METHODS):
        vecs = importlib.import_module(f"src.methods.{m}").embed(songs)
        X = l2_normalize(np.stack([vecs[i] for i in ids]))
        rows.append(dict(method=m, **silhouettes(X, lab)))
        xy = TSNE(n_components=2, metric="cosine", perplexity=min(15, len(ids) - 1),
                  init="random", random_state=SEED).fit_transform(X)
        for (sf, ef), sub in lab.groupby(["situation_family", "emotion_family"]):
            k = sub.index.to_numpy()
            ax.scatter(xy[k, 0], xy[k, 1], c=[colors[sf]], marker=markers[ef], s=40)
        ax.set_title(m)
        ax.set_xticks([]), ax.set_yticks([])
    handles = [plt.Line2D([], [], ls="", marker="o", color=colors[f], label=f) for f in fams]
    handles += [plt.Line2D([], [], ls="", marker=mk, color="gray", label=e) for e, mk in markers.items()]
    fig.legend(handles=handles, loc="lower center", ncol=7, fontsize=8, frameon=False)
    fig.suptitle(f"{args.split} songs: t-SNE of embeddings (color = situation family, "
                 "marker = emotion family)")
    fig.tight_layout(rect=(0, 0.08, 1, 0.95))
    (RESULTS / "figures").mkdir(parents=True, exist_ok=True)
    png = RESULTS / "figures" / f"embedding_map_{args.split}.png"
    fig.savefig(png, dpi=150)

    md = [f"# Embedding map ({args.split}, {len(ids)} songs)", "",
          "Cosine silhouette on the full embeddings (higher = songs with the same label sit "
          "closer together; about 0 = no grouping). Families with one song are left out. "
          "The t-SNE figure only illustrates this.", "",
          md_table(pd.DataFrame(rows), "{:.3f}"), "", f"Figure: `{png.relative_to(RESULTS.parent)}`."]
    (RESULTS / f"embedding_map_{args.split}.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Wrote {png.relative_to(RESULTS.parent)} and results/embedding_map_{args.split}.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
