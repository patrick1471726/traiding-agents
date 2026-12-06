import datetime as dt

import pytest

import run_fng_observer as fng

NOW = dt.datetime(2026, 12, 6, 1, 12, tzinfo=dt.timezone.utc)


def payload(value="25", label="Extreme Fear", day=dt.date(2026, 12, 6)):
    ts = int(dt.datetime(day.year, day.month, day.day, tzinfo=dt.timezone.utc).timestamp())
    return {"data": [{"value": value, "value_classification": label, "timestamp": str(ts)}]}


def test_parse_ok():
    row = fng.parse(payload(), NOW)
    assert row["wert"] == 25 and row["index_datum"] == "2026-12-06"


@pytest.mark.parametrize("bad", [
    {}, {"data": []}, None,
    payload(value="101"), payload(value="x"), payload(label="=1+1"),
    payload(day=dt.date(2026, 12, 1)), payload(day=dt.date(2026, 12, 8)),
])
def test_parse_rejects(bad):
    with pytest.raises(ValueError):
        fng.parse(bad, NOW)


def test_one_row_per_day(tmp_path):
    p = str(tmp_path / "beobachter" / "fear_greed.csv")
    row = fng.parse(payload(), NOW)
    assert fng.append_row(p, row) is True
    assert fng.append_row(p, {**row, "wert": 99}) is False
    assert len(open(p, encoding="utf-8").read().strip().splitlines()) == 2
