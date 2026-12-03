import datetime as dt
import numpy as np
import pandas as pd
import pytest

import run_observer as ob


def hourly(closes):
    return pd.DataFrame({"close": closes})


def test_crash_warning():
    c = np.concatenate([np.full(300, 100.0), np.linspace(100, 85, 30)])
    row = ob.analyse(hourly(c))
    assert "Absturz" in row["warnung"]
    assert row["trend_kurz"] == "ab"


def test_calm_uptrend_no_warning():
    c = 100 * np.exp(np.linspace(0, 0.1, 400))
    row = ob.analyse(hourly(c))
    assert row["warnung"] == "" and row["trend_kurz"] == "auf"


def test_too_little_data():
    with pytest.raises(ValueError):
        ob.analyse(hourly(np.ones(50)))


def test_append_dedup(tmp_path):
    p = str(tmp_path / "b" / "s.csv")
    now = dt.datetime(2026, 12, 3, 5, 30)
    row = {k: 0 for k in ob.FIELDS[1:]}
    assert ob.append_row(p, row, now) is True
    assert ob.append_row(p, row, now) is False
    assert len(open(p).read().strip().splitlines()) == 2
