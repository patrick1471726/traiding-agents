import numpy as np
import pandas as pd
import pytest

from core import data_history
from core.data_history import clean_candles, fetch_history_daily, parse_bitstamp
from core.research import (COST_PER_SIDE, bollinger_revert, donchian,
                           format_report, metrics, momentum,
                           random_timing_test, run_grid, simulate, sma_trend,
                           to_position)

DAY = 86_400


def daily(n, seed=1, drift=0.001, vol=0.03, start="2012-01-01"):
    rng = np.random.default_rng(seed)
    close = 100 * np.exp(np.cumsum(rng.normal(drift, vol, n)))
    open_ = np.concatenate([[100.0], close[:-1]]) * (1 + rng.normal(0, 0.005, n))
    idx = pd.date_range(start, periods=n, freq="D", tz="UTC")
    return pd.DataFrame({
        "open": open_,
        "high": np.maximum(open_, close) * 1.01,
        "low": np.minimum(open_, close) * 0.99,
        "close": close, "volume": 1.0}, index=idx)


# ---------- Signale und Simulation ----------

def test_positions_have_no_lookahead():
    df = daily(1500)
    k = 1000
    full = to_position(df, sma_trend(df, 100))
    part = to_position(df.iloc[:k], sma_trend(df.iloc[:k], 100))
    assert (full.iloc[:k].to_numpy() == part.to_numpy()).all()


@pytest.mark.parametrize("make_signal", [
    lambda d: sma_trend(d, 50),
    lambda d: donchian(d, 20, 10),
    lambda d: momentum(d, 30),
    lambda d: bollinger_revert(d, 20, 2.0),
])
def test_position_today_does_not_depend_on_todays_prices(make_signal):
    """Das Signal vom Schluss des Tages t darf erst ab Tag t+1 wirken."""
    df = daily(1200, seed=9)
    base = to_position(df, make_signal(df))
    for j in (300, 600, 900):
        changed = df.copy()
        changed.iloc[j, changed.columns.get_loc("close")] *= 3.0
        changed.iloc[j, changed.columns.get_loc("high")] *= 3.0
        other = to_position(changed, make_signal(changed))
        assert (base.iloc[:j + 1].to_numpy() == other.iloc[:j + 1].to_numpy()).all()


def test_donchian_has_no_lookahead():
    df = daily(1500, seed=4)
    k = 900
    a = to_position(df, donchian(df, 20, 10))
    b = to_position(df.iloc[:k], donchian(df.iloc[:k], 20, 10))
    assert (a.iloc[:k].to_numpy() == b.to_numpy()).all()


def test_donchian_state_machine():
    idx = pd.date_range("2020-01-01", periods=8, freq="D", tz="UTC")
    close = [10, 10, 10, 12, 13, 13, 8, 8]
    df = pd.DataFrame({"open": close, "high": [c + 0.5 for c in close],
                       "low": [c - 0.5 for c in close], "close": close,
                       "volume": 1.0}, index=idx)
    s = donchian(df, 3, 2).tolist()
    assert s == [False, False, False, True, True, True, False, False]


def test_flat_position_earns_nothing():
    df = daily(100)
    strat, _, _ = simulate(df, pd.Series(0.0, index=df.index))
    assert (strat == 0).all()


def test_costs_are_charged_on_entry_and_exit():
    n = 50
    idx = pd.date_range("2020-01-01", periods=n, freq="D", tz="UTC")
    df = pd.DataFrame({"open": 100.0, "high": 100.0, "low": 100.0,
                       "close": 100.0, "volume": 1.0}, index=idx)
    pos = pd.Series(0.0, index=idx)
    pos.iloc[10:20] = 1.0
    strat, _, _ = simulate(df, pos)
    assert strat.sum() == pytest.approx(-2 * COST_PER_SIDE)


def test_buy_and_hold_replicates_price_change():
    df = daily(300)
    pos = pd.Series(1.0, index=df.index)
    strat, day, _ = simulate(df, pos)
    growth = (1 + strat).prod()
    r0 = day.iloc[0]
    # Einstiegsgebühr = Anteil des Eigenkapitals zu Beginn von Tag 0
    expected = (df["open"].iloc[-1] / df["open"].iloc[0]
                * (1 + r0 - COST_PER_SIDE) / (1 + r0))
    assert growth == pytest.approx(expected, rel=1e-9)


def test_vol_sizing_never_exceeds_one():
    df = daily(500, vol=0.08)
    pos = to_position(df, sma_trend(df, 50), sizing="vol")
    assert pos.max() <= 1.0 and pos.min() >= 0.0


def test_vol_sizing_is_capped_in_calm_market():
    df = daily(500, vol=0.004, drift=0.0)
    pos = to_position(df, sma_trend(df, 20), sizing="vol")
    assert pos.max() == pytest.approx(1.0)


def test_metrics_known_values():
    r = pd.Series([0.01] * 365)
    m = metrics(r)
    assert m["max_dd"] == 0
    assert m["cagr"] == pytest.approx(1.01 ** 365 - 1, rel=1e-6)
    r2 = pd.Series([0.1, -0.5, 0.1] + [0.0] * 40)
    assert metrics(r2)["max_dd"] == pytest.approx(0.5)


def test_metrics_too_short_is_none():
    assert metrics(pd.Series([0.01] * 5)) is None


def test_grid_and_report_run_end_to_end():
    df = daily(5000, drift=0.0008, vol=0.035, start="2012-06-01")
    rows = run_grid(df)
    assert len(rows) == 2 * (4 + 3 + 3 + 3 + 2)
    text = format_report(df, rows)
    assert "Kaufen und Halten" in text and "Prüfzeitraum" in text
    assert "2012-2016" in text
    assert "Zufallstest" in text


# ---------- Datenmodul (Bitstamp) ----------

def row(ts, price=100.0, **kw):
    r = {"timestamp": str(ts), "open": str(price), "high": str(price + 1),
         "low": str(price - 1), "close": str(price + 0.5), "volume": "3"}
    r.update({k: str(v) for k, v in kw.items()})
    return r


class Resp:
    def __init__(self, payload):
        self._p = payload

    def json(self):
        return self._p

    def raise_for_status(self):
        pass


class FakeBitstamp:
    def __init__(self, first_ts, count, hole=None, windowed=False):
        self.windowed = windowed
        self.rows = [row(first_ts + i * DAY, 100 + i * 0.01)
                     for i in range(count)]
        if hole:
            self.rows = [r for i, r in enumerate(self.rows)
                         if not hole[0] <= i < hole[1]]
        self.calls = 0

    def get(self, url, params, timeout):
        self.calls += 1
        out = [r for r in self.rows if int(r["timestamp"]) >= params["start"]]
        if self.windowed:      # Variante: nur Kerzen innerhalb des Fensters
            end = params["start"] + params["limit"] * DAY
            out = [r for r in out if int(r["timestamp"]) < end]
        return Resp({"data": {"pair": "BTC/USD", "ohlc": out[:params["limit"]]}})


T0 = int(pd.Timestamp("2015-01-01", tz="UTC").timestamp())


def test_history_paging_over_1000_days():
    api = FakeBitstamp(T0, 2500)
    df = fetch_history_daily("btcusd", start="2015-01-01", session=api,
                             now_s=T0 + 2600 * DAY, pause=0)
    assert len(df) == 2500
    assert api.calls >= 3
    assert not df.index.has_duplicates and df.index.is_monotonic_increasing


@pytest.mark.parametrize("windowed", [False, True])
def test_history_skips_empty_windows_before_listing(windowed):
    api = FakeBitstamp(T0 + 1500 * DAY, 200, windowed=windowed)
    df = fetch_history_daily("btcusd", start="2015-01-01", session=api,
                             now_s=T0 + 1900 * DAY, pause=0)
    assert len(df) == 200


@pytest.mark.parametrize("windowed", [False, True])
def test_history_handles_hole_in_middle(windowed):
    api = FakeBitstamp(T0, 3000, hole=(1200, 2500), windowed=windowed)
    df = fetch_history_daily("btcusd", start="2015-01-01", session=api,
                             now_s=T0 + 3100 * DAY, pause=0)
    assert len(df) == 3000 - 1300


def test_history_drops_unfinished_day():
    api = FakeBitstamp(T0, 100)
    df = fetch_history_daily("btcusd", start="2015-01-01", session=api,
                             now_s=T0 + 99 * DAY + 100, pause=0)
    assert len(df) == 99


def test_unexpected_payload_raises():
    class Bad:
        def get(self, url, params, timeout):
            return Resp({"error": "x"})
    with pytest.raises(RuntimeError):
        fetch_history_daily("btcusd", session=Bad(), pause=0,
                            now_s=T0 + 5000 * DAY)


def test_clean_repairs_small_errors_and_rejects_many():
    rows = [row(T0 + i * DAY) for i in range(500)]
    rows[10]["high"] = "50"                        # High unter Close
    df, n = clean_candles(parse_bitstamp(rows))
    assert n == 1 and df["high"].iloc[10] >= df["close"].iloc[10]
    bad = [row(T0 + i * DAY, high=1) for i in range(500)]
    with pytest.raises(ValueError):
        clean_candles(parse_bitstamp(bad))


def test_clean_drops_nonpositive_prices():
    rows = [row(T0 + i * DAY) for i in range(500)]
    rows[5]["open"] = "0"
    df, n = clean_candles(parse_bitstamp(rows))
    assert len(df) == 499


# ---------- Zufallstest ----------

def test_random_timing_detects_perfect_foresight():
    df = daily(1500, seed=2, drift=0.0)
    day = (df["open"].shift(-1) / df["open"] - 1.0)
    cheat = (day > 0).astype(float)            # kennt die Zukunft
    _, p = random_timing_test(df, cheat, ("2012-01-01", "2100-01-01"), n=200)
    assert p < 0.02


def test_random_timing_not_fooled_by_noise():
    pvals = []
    for seed in (1, 2, 3):
        df = daily(1500, seed=seed, drift=0.0)
        pos = to_position(df, sma_trend(df, 50))
        pvals.append(random_timing_test(
            df, pos, ("2012-01-01", "2100-01-01"), n=200)[1])
    assert max(pvals) > 0.1


def test_bollinger_state_machine():
    idx = pd.date_range("2020-01-01", periods=30, freq="D", tz="UTC")
    close = [100.0] * 20 + [100, 100, 80, 85, 95, 105, 106, 107, 108, 109]
    df = pd.DataFrame({"open": close, "high": [c + 1 for c in close],
                       "low": [c - 1 for c in close], "close": close,
                       "volume": 1.0}, index=idx)
    st = bollinger_revert(df, 20, 2.0).tolist()
    assert st[22] is True or st[22] == True          # Einstieg beim Einbruch
    assert not any(st[:22])
    assert st[-1] == False                           # später wieder draußen
