"""Generate FAKE synthetic fixtures (deterministic). Smoke tests only; never report.

    python tests/fixtures/make_fake_fixtures.py
"""
import random
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
GUIDE = HERE.parent.parent / "guidelines"


def main():
    rng = random.Random(13)
    emo = pd.read_csv(GUIDE / "emotions.csv")
    sit = pd.read_csv(GUIDE / "situations.csv")
    sit_real = sit[sit.family_code != "UNCLEAR"].reset_index(drop=True)
    ids = [f"F{i:03d}" for i in range(1, 31)]
    base = ["Fake Artist A", "Fake Artist B", "Fake Artist C", "Fake Artist D", "Fake Artist E"]
    artist = {s: base[i % 5] for i, s in enumerate(ids)}
    artist["F007"] = "Fake Artist A, Fake Artist B"
    artist["F008"] = "Fake Artist B"
    pd.DataFrame({"song_id": ids, "artist": [artist[s] for s in ids],
                  "title": [f"FAKE Title {s}" for s in ids]}).to_csv(
        HERE / "fake_pool.csv", index=False)

    rows = []
    for i, s in enumerate(ids):
        e = emo.iloc[(i * 7 + rng.randrange(3)) % len(emo)]
        x = sit_real.iloc[(i * 5 + rng.randrange(2)) % len(sit_real)]
        rows.append(dict(song_id=s, emotion=e.emotion, situation_family=x.family_code,
                         central_experience=x.experience_code, note=""))
    unclear = sit[sit.family_code == "UNCLEAR"].iloc[0]
    rows[29].update(situation_family=unclear.family_code, central_experience=unclear.experience_code)
    agreed = pd.DataFrame(rows)
    agreed.to_csv(HERE / "fake_labels_agreed.csv", index=False)

    a = agreed.copy()
    b = agreed.copy()
    # deliberate disagreements: F002, F011 differ on emotion; F005, F020 on experience
    for sid in ("F002", "F011"):
        cur = b.loc[b.song_id == sid, "emotion"].iloc[0]
        b.loc[b.song_id == sid, "emotion"] = "Anger" if cur != "Anger" else "Love"
    for sid in ("F005", "F020"):
        cur = b.loc[b.song_id == sid, "central_experience"].iloc[0]
        new = sit_real[sit_real.experience_code != cur].iloc[0]
        b.loc[b.song_id == sid, ["situation_family", "central_experience"]] = [
            new.family_code, new.experience_code]
    a.to_csv(HERE / "fake_labels_a.csv", index=False)
    b.to_csv(HERE / "fake_labels_b.csv", index=False)

    pids = [f"dev_{i:03d}" for i in range(1, 11)]
    ra = [(0, 0), (1, 1), (2, 2), (2, 1), (0, 2), (1, 0), (2, 2), (0, 0), (1, 2), (2, 1)]
    rb = [(0, 0), (1, 1), (2, 2), (1, 1), (0, 2), (1, 1), (2, 2), (0, 1), (1, 2), (2, 2)]
    for name, r in (("a", ra), ("b", rb)):
        pd.DataFrame({"pair_id": pids, "situation": [x[0] for x in r],
                      "emotion": [x[1] for x in r], "note": ""}).to_csv(
            HERE / f"fake_ratings_dev_{name}.csv", index=False)


if __name__ == "__main__":
    main()
