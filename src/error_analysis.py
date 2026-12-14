"""Error-analysis lists for PLAN step 29 (eval split, after freezing).

    python -m src.error_analysis [--k 10]

For each method: the traps it scored highest (most fooled) and the true matches it
scored lowest (most missed), plus pairs that fool every embedding method. Lists show
song IDs, artist, title and the agreed labels, never lyrics. Reading the songs and
explaining what fooled the model is the students' job (paraphrase, never quote).

Writes results/error_analysis.md and results/error_analysis.csv.
"""
from __future__ import annotations

import argparse
import sys

import pandas as pd

from src.common import ANN, DATA, RESULTS, SCORES, load_pool, md_table
from src.evaluate import PROMPT_FILES, build_frame, check_frozen, final_category
from src.validate_annotations import load_labels

METHODS = ("tfidf", "bge_m3", "qwen3_emo", "qwen3_sit")
EMBEDDERS = ("bge_m3", "qwen3_emo", "qwen3_sit")
NICE = {"TRUE_MATCH": "true match", "BROAD_TRAP": "broad trap", "FINE_TRAP": "fine trap"}


def load_eval_frame() -> pd.DataFrame:
    check_frozen(RESULTS / "run_config.json", PROMPT_FILES, list(METHODS))
    pairs = pd.read_csv(DATA / "pairs_eval.csv", dtype=str, keep_default_na=False)
    labels = load_labels(ANN / "song_labels.csv")
    scores = {}
    for m in METHODS:
        s = pd.read_csv(SCORES / f"{m}.csv", dtype={"pair_id": str})
        scores[m] = s[s.split == "eval"]
    df, _ = build_frame(pairs, labels, load_pool(), scores)
    df["category"] = final_category(df).replace("", "OTHER")
    for m in METHODS:  # percentile rank within the method: 100 = most similar pair
        df[f"{m}_pct"] = df[m].rank(pct=True) * 100
    return df


def song_text(sid: str, pool: pd.DataFrame, lab: pd.DataFrame) -> str:
    p, l = pool.loc[sid], lab.loc[sid]
    exp = l.central_experience.split(".", 1)[1].replace("_", " ").lower()
    fam = l.situation_family.replace("_", "-").title()
    return f"{sid} {p.artist} – {p.title} ({l.emotion}; {fam} / {exp})"


def table(rows: pd.DataFrame, m: str, pool, lab) -> pd.DataFrame:
    return pd.DataFrame({
        "pair": rows.pair_id, "type": rows.category.map(NICE),
        "percentile": rows[f"{m}_pct"].round(1), "score": rows[m].map("{:.3f}".format),
        "song A": [song_text(s, pool, lab) for s in rows.song_a],
        "song B": [song_text(s, pool, lab) for s in rows.song_b]})


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--k", type=int, default=10)
    k = p.parse_args(argv).k
    df = load_eval_frame()
    pool = load_pool().set_index("song_id")
    lab = load_labels(ANN / "song_labels.csv").set_index("song_id")
    traps = df[df.category.isin(["BROAD_TRAP", "FINE_TRAP"])]
    matches = df[df.category == "TRUE_MATCH"]

    md = ["# Error analysis lists (eval, PLAN step 29)", "",
          "For each method: the **traps it scored highest** (same emotion, different situation, "
          "yet ranked as similar) and the **true matches it scored lowest** (same central "
          "experience, yet ranked as dissimilar). *Percentile* = where the pair falls among all "
          f"{len(df)} eval pairs for that method (100 = the most similar pair). A trap above the "
          "50th percentile, or a true match below it, is an error worth reading.", "",
          "Labels are the agreed song labels: emotion; situation family / central experience. "
          "Read the songs and explain in your own words what likely fooled the method "
          "(paraphrase, never quote lyrics).", ""]
    out = []
    for m in METHODS:
        top = traps.sort_values(m, ascending=False).head(k)
        low = matches.sort_values(m).head(k)
        md += [f"## {m}", "",
               f"Traps above the 50th percentile: {int((traps[f'{m}_pct'] > 50).sum())} of {len(traps)}. "
               f"True matches below it: {int((matches[f'{m}_pct'] < 50).sum())} of {len(matches)}.", "",
               f"### Highest-scored traps (top {k})", "", md_table(table(top, m, pool, lab), "{:.1f}"), "",
               f"### Lowest-scored true matches (bottom {k})", "", md_table(table(low, m, pool, lab), "{:.1f}"), ""]
        out += [table(top, m, pool, lab).assign(method=m, list="top_traps"),
                table(low, m, pool, lab).assign(method=m, list="bottom_matches")]

    # pairs that fool every embedding method
    pct = [f"{m}_pct" for m in EMBEDDERS]
    shared_t = traps[(traps[pct] > 75).all(axis=1)].assign(mean_pct=traps[pct].mean(axis=1))
    shared_m = matches[(matches[pct] < 25).all(axis=1)].assign(mean_pct=matches[pct].mean(axis=1))

    def shared_table(rows):
        return pd.DataFrame({"pair": rows.pair_id, "type": rows.category.map(NICE),
                             **{m: rows[f"{m}_pct"].round(0) for m in EMBEDDERS},
                             "song A": [song_text(s, pool, lab) for s in rows.song_a],
                             "song B": [song_text(s, pool, lab) for s in rows.song_b]})
    md += ["## Fooled every embedding method", "",
           "Percentiles for bge_m3, qwen3_emo and qwen3_sit. These are the clearest cases to discuss.", "",
           f"### Traps in the top quarter for all three ({len(shared_t)})", "",
           md_table(shared_table(shared_t.sort_values("mean_pct", ascending=False)), "{:.0f}")
           if len(shared_t) else "none", "",
           f"### True matches in the bottom quarter for all three ({len(shared_m)})", "",
           md_table(shared_table(shared_m.sort_values("mean_pct")), "{:.0f}") if len(shared_m) else "none", ""]

    # songs that show up most in errors (across the embedding methods)
    err = []
    for m in EMBEDDERS:
        for rows in (traps[traps[f"{m}_pct"] > 75], matches[matches[f"{m}_pct"] < 25]):
            err += list(rows.song_a) + list(rows.song_b)
    cnt = pd.Series(err).value_counts().head(k)
    md += ["## Songs most often involved in errors", "",
           "Count of (method, pair) errors a song is part of: a trap in a method's top quarter or a "
           "true match in its bottom quarter, over the three embedding methods.", "",
           md_table(pd.DataFrame({"song": [song_text(s, pool, lab) for s in cnt.index],
                                  "errors": cnt.values})), ""]

    (RESULTS / "error_analysis.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    pd.concat(out).to_csv(RESULTS / "error_analysis.csv", index=False)
    print("Wrote results/error_analysis.md and results/error_analysis.csv")
    return 0


if __name__ == "__main__":
    sys.exit(main())
