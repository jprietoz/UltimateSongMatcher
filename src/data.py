"""Clean pasted lyrics -> data/songs.csv (PLAN §4 step 2).

    python -m src.data

Reads data/song_pool.csv and data/lyrics/<song_id>.txt. Writes data/songs.csv
(gitignored) with song_id, artist, title, lyrics_raw, lyrics_dedup, lyrics_input
and results/lyrics_stats.md (aggregate counts only, no lyrics).

Cleaning (wording, case, pronouns and negations are left untouched):
  - Genius links `[text](url)` -> `text`.
  - Section markers like `[Chorus]`, `[Verse 1: Name]` removed.
  - Genius page junk removed: the "You might also like" block, "N Embed",
    "Contributors", "Lyrics" header, "See ... Live", "Get tickets" lines.
  - Blank lines removed, whitespace collapsed.
  - lyrics_dedup keeps only the first occurrence of each repeated line
    (compared ignoring case and punctuation).
  - lyrics_input = lyrics_dedup here; step 3 (`python -m src.length_check`) sets the
    final lyrics_input (shortened only if a song exceeds a model limit) and rewrites songs.csv.
    Token counts per tokenizer are in results/length_check.md.
"""
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
LINK = re.compile(r"\[([^\]]*)\]\(https?://[^)]*\)")
SECTION = re.compile(r"^\s*\[[^\]]*\]\s*$")
JUNK = re.compile(
    r"^(\d*\s*embed|contributors?.*|.*\blyrics$|see .* live|get tickets.*|"
    r"you might also like)$",
    re.I,
)


def norm(line: str) -> str:
    return re.sub(r"[^\w\s]", "", line.casefold()).strip()


def clean_lines(raw: str) -> tuple[list[str], int]:
    """Return cleaned lines and how many lines looked like recommendation junk."""
    lines, junk, skipping = [], 0, False
    for line in LINK.sub(r"\1", raw).splitlines():
        s = " ".join(line.split())
        if not s:
            skipping = False
            continue
        if s.lower() == "you might also like":
            skipping = True
            junk += 1
            continue
        if SECTION.match(s):
            skipping = False
            continue
        if skipping:  # recommended-song titles/artists after the marker
            junk += 1
            continue
        if JUNK.match(s):
            junk += 1
            continue
        lines.append(s)
    return lines, junk


def dedup(lines: list[str]) -> list[str]:
    seen, out = set(), []
    for line in lines:
        k = norm(line)
        if k and k not in seen:
            seen.add(k)
            out.append(line)
    return out


def main() -> None:
    pool = pd.read_csv(ROOT / "data/song_pool.csv")
    rows, notes = [], []
    for _, r in pool.iterrows():
        p = ROOT / "data/lyrics" / f"{r.song_id}.txt"
        if not p.exists() or not p.read_text(encoding="utf-8").strip():
            continue
        raw = p.read_text(encoding="utf-8")
        lines, junk = clean_lines(raw)
        dd = dedup(lines)
        # flag lines that still mention the artist or title (possible credits)
        names = [n.strip().casefold() for n in str(r.artist).split(",")]
        flagged = sum(1 for l in dd if any(n and n in l.casefold() for n in names))
        rows.append(
            dict(
                song_id=r.song_id,
                artist=r.artist,
                title=r.title,
                lyrics_raw=raw,
                lyrics_dedup="\n".join(dd),
                lyrics_input="\n".join(dd),
                _n_lines=len(lines),
                _n_dedup=len(dd),
                _w_raw=len(" ".join(lines).split()),
                _w_dedup=len(" ".join(dd).split()),
                _junk=junk,
                _flag=flagged,
            )
        )
    df = pd.DataFrame(rows)
    (ROOT / "data").mkdir(exist_ok=True)
    df[["song_id", "artist", "title", "lyrics_raw", "lyrics_dedup", "lyrics_input"]].to_csv(
        ROOT / "data/songs.csv", index=False
    )
    (ROOT / "results").mkdir(exist_ok=True)
    md = [
        "# Lyrics stats (words only; tokenizer counts are in results/length_check.md)",
        "",
        f"Songs cleaned: {len(df)}",
        f"Mean words before dedup: {df._w_raw.mean():.0f}; after: {df._w_dedup.mean():.0f}",
        f"Mean lines before dedup: {df._n_lines.mean():.0f}; after: {df._n_dedup.mean():.0f}",
        "",
        "| song_id | lines | lines_dedup | words | words_dedup | junk_removed | lines_with_artist_name |",
        "|---|---|---|---|---|---|---|",
    ]
    for _, r in df.iterrows():
        md.append(
            f"| {r.song_id} | {r._n_lines} | {r._n_dedup} | {r._w_raw} | {r._w_dedup} | {r._junk} | {r._flag} |"
        )
    (ROOT / "results/lyrics_stats.md").write_text("\n".join(md) + "\n")
    print(f"{len(df)} songs -> data/songs.csv; stats in results/lyrics_stats.md")
    for _, r in df[(df._junk > 0) | (df._flag > 0)].iterrows():
        print(f"  check {r.song_id}: junk_removed={r._junk}, lines_with_artist_name={r._flag}")


if __name__ == "__main__":
    main()
