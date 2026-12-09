"""Shared fixtures. All data here is FAKE (tests/fixtures/), never human data."""
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
FIX = Path(__file__).resolve().parent / "fixtures"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.common import load_scheme  # noqa: E402


@pytest.fixture(scope="session")
def scheme():
    return load_scheme()


@pytest.fixture(scope="session")
def fake_pool():
    return pd.read_csv(FIX / "fake_pool.csv", dtype=str, keep_default_na=False)


def read_fake(name):
    return pd.read_csv(FIX / name, dtype=str, keep_default_na=False)


@pytest.fixture()
def labels_a():
    return read_fake("fake_labels_a.csv")


@pytest.fixture()
def labels_b():
    return read_fake("fake_labels_b.csv")


@pytest.fixture(scope="session")
def agreed(scheme):
    """Fake agreed labels with emotion_family derived (validated)."""
    from src.validate_annotations import validate_labels
    emo, sit = scheme
    df, errs = validate_labels(read_fake("fake_labels_agreed.csv"), emo, sit)
    assert not errs
    return df
