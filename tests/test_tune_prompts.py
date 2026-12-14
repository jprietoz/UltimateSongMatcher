import numpy as np
import pandas as pd

from src.tune_prompts import boot_rhos, rho, select, target_matrices


def _lab():
    return pd.DataFrame({
        "central_experience": ["A.x", "A.x", "A.y", "B.z"],
        "situation_family": ["A", "A", "A", "B"],
        "emotion": ["Love", "Desire", "Love", "Anger"],
        "emotion_family": ["Affection", "Affection", "Affection", "Hostility"],
    })


def test_target_matrices():
    Y = target_matrices(_lab())
    assert Y["situation"][0, 1] == 2 and Y["situation"][0, 2] == 1 and Y["situation"][0, 3] == 0
    assert Y["emotion"][0, 2] == 2 and Y["emotion"][0, 1] == 1 and Y["emotion"][0, 3] == 0
    assert (Y["situation"] == Y["situation"].T).all()


def test_rho_perfect_and_skips_duplicate_songs():
    Y = target_matrices(_lab())["situation"]
    assert rho(Y.astype(float), Y) == 1.0
    # duplicated song positions are skipped, so this still equals the full-set rho
    assert rho(Y.astype(float), Y, np.array([0, 0, 1, 2, 3])) == 1.0


def test_select_prefers_fewest_words_among_ties():
    obs = {"long": 0.50, "short": 0.45, "bad": 0.0}
    boot = pd.DataFrame({"long": [0.5, 0.4, 0.6, 0.5], "short": [0.45, 0.5, 0.4, 0.55],
                         "bad": [-0.5, -0.4, -0.6, -0.5]})
    win, table = select(obs, boot, {"long": 30, "short": 10, "bad": 5})
    assert win == "short"
    assert not table.set_index("cand_id").at["bad", "tied"]


def test_boot_reproducible():
    Y = target_matrices(_lab())["situation"]
    S = {"a": Y + np.random.default_rng(0).normal(0, .1, Y.shape)}
    assert boot_rhos(S, Y, 20).equals(boot_rhos(S, Y, 20))
