"""Convert the Google Form response sheet into per-annotator label files.

    python -m src.import_form path/to/responses.csv

Download the linked response spreadsheet as CSV (File -> Download -> .csv).
Writes data/annotations/labels_<annotator>.csv (song_id, emotion,
situation_family, central_experience, note) for each annotator in the sheet.
If an annotator submitted more than once, the latest timestamp wins.
This only reformats the students' own answers; nothing is filled in.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import pandas as pd

from src.common import ANN
from src.validate_annotations import validate_labels
from src.common import load_pool, load_scheme

CODE = re.compile(r"\[([A-Z_]+\.[A-Z_]+)\]\s*$")


def convert(resp: pd.DataFrame) -> dict[str, pd.DataFrame]:
    if "Timestamp" in resp.columns:
        resp = resp.assign(_t=pd.to_datetime(resp["Timestamp"], errors="coerce"))
        resp = resp.sort_values("_t").drop_duplicates("Annotator", keep="last")
    out = {}
    song_ids = sorted({c.split(" · ")[0] for c in resp.columns if " · " in c})
    for _, r in resp.iterrows():
        rows = []
        for sid in song_ids:
            emo = str(r.get(f"{sid} · Emotion", "") or "")
            exp = str(r.get(f"{sid} · Central experience", "") or "")
            note = r.get(f"{sid} · Note (optional)", "")
            m = CODE.search(exp)
            code = m.group(1) if m else exp
            rows.append(
                dict(
                    song_id=sid,
                    emotion=emo.split(" — ")[-1].strip(),
                    situation_family=code.split(".")[0] if m else "",
                    central_experience=code,
                    note="" if pd.isna(note) else str(note),
                )
            )
        out[str(r["Annotator"]).strip().casefold()] = pd.DataFrame(rows)
    return out


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print(__doc__)
        return 2
    resp = pd.read_csv(argv[0], dtype=str, keep_default_na=False)
    emo, sit = load_scheme()
    ids = list(load_pool().song_id)
    ANN.mkdir(parents=True, exist_ok=True)
    for name, df in convert(resp).items():
        path = ANN / f"labels_{name}.csv"
        if path.exists():
            print(f"{path} exists; not overwriting. Move it first.")
            continue
        df.to_csv(path, index=False)
        _, errors = validate_labels(df, emo, sit, ids)
        print(f"wrote {path.name} ({len(df)} songs, {len(errors)} validation problem(s))")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
