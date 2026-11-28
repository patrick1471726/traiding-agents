import pandas as pd
import pytest

from core import data
from core.data import fetch_candles, parse_candles, validate_candles

H = 3_600_000
T0 = 1_700_000_000_000 - (1_700_000_000_000 % H)        # volle Stunde


def candle(ts, price=100.0):
    return [ts, str(price), str(price + 1), str(price - 1),
            str(price + 0.5), "10"]


class Resp:
    def __init__(self, payload, status=200):
        self._p, self.status_code = payload, status

    def json(self):
        return self._p

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(f"HTTP {self.status_code}")


class FakeBitvavo:
    """Liefert Kerzen wie die echte Schnittstelle: neueste zuerst."""

    def __init__(self, count, inclusive_end=True):
        self.all = [candle(T0 + i * H, 100 + i * 0.01) for i in range(count)]
        self.inclusive_end = inclusive_end
        self.calls = 0

    def get(self, url, params, timeout):
        self.calls += 1
        rows = self.all
        if "end" in params:
            e = params["end"]
            rows = [c for c in rows if (c[0] <= e if self.inclusive_end
                                        else c[0] < e)]
        rows = sorted(rows, key=lambda c: -c[0])[: params["limit"]]
        return Resp(rows)


def test_parse_sorts_ascending_and_converts():
    raw = [candle(T0 + H), candle(T0)]
    df = parse_candles(raw)
    assert list(df.columns) == ["open", "high", "low", "close", "volume"]
    assert df.index.is_monotonic_increasing
    assert df["close"].dtype == float
    assert str(df.index.tz) == "UTC"


@pytest.mark.parametrize("inclusive", [True, False])
def test_paging_collects_all_without_duplicates(inclusive):
    api = FakeBitvavo(4000, inclusive_end=inclusive)
    now = T0 + 4000 * H + 10
    df = fetch_candles("BTC-EUR", "1h", total=3000, session=api,
                       now_ms=now, pause=0)
    assert len(df) == 3000
    assert api.calls >= 3
    assert not df.index.has_duplicates
    assert df.index.is_monotonic_increasing
    diffs = df.index.to_series().diff().dropna().unique()
    assert len(diffs) == 1                       # lückenlos


def test_drops_unfinished_candle():
    api = FakeBitvavo(100)
    now = T0 + 99 * H + 1000                    # letzte Kerze läuft noch
    df = fetch_candles("BTC-EUR", "1h", total=50, session=api,
                       now_ms=now, pause=0)
    last_open_ms = (df.index[-1] - pd.Timestamp("1970-01-01", tz="UTC")) // \
        pd.Timedelta(milliseconds=1)
    assert last_open_ms == T0 + 98 * H
    assert len(df) == 50


def test_error_dict_raises():
    class Bad:
        def get(self, url, params, timeout):
            return Resp({"errorCode": 205, "error": "market parameter"})
    with pytest.raises(RuntimeError):
        fetch_candles("XXX", "1h", total=10, session=Bad(), pause=0)


def test_rate_limit_is_retried(monkeypatch):
    monkeypatch.setattr(data.time, "sleep", lambda s: None)
    api = FakeBitvavo(50)
    orig, state = api.get, {"n": 0}

    def flaky(url, params, timeout):
        state["n"] += 1
        return Resp([], 429) if state["n"] == 1 else orig(url, params, timeout)

    api.get = flaky
    df = fetch_candles("BTC-EUR", "1h", total=10, session=api,
                       now_ms=T0 + 60 * H, pause=0)
    assert len(df) == 10


def test_unknown_interval():
    with pytest.raises(ValueError):
        fetch_candles("BTC-EUR", "3h", total=10, session=FakeBitvavo(5))


@pytest.mark.parametrize("bad", [
    candle(T0 + H, -1.0),
    [T0 + H, "100", "99", "98", "100", "1"],     # High unter Close
    [T0 + H, "100", "101", "102", "100", "1"],   # Low über Open
    [T0 + H, "100", "101", "99", "100", "-5"],   # negatives Volumen
])
def test_validate_rejects_bad_candles(bad):
    df = parse_candles([candle(T0), bad])
    with pytest.raises(ValueError):
        validate_candles(df, "1h")


def test_validate_counts_gaps():
    df = parse_candles([candle(T0), candle(T0 + 3 * H)])
    assert validate_candles(df, "1h") == 2
