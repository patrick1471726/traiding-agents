import numpy as np
import pandas as pd

from agents.opinion import AgentOpinion, flow_opinion, sentiment_opinion, structure_opinion, ta_opinion
from core import risk_gate as rg
from core.decision_engine import combine
from core.quant import monte_carlo, trade_stats
from core.system_backtest import prepare, simulate
from core.ta import all_features, align_higher, resample_ohlcv, session_features, session_opinion


def _df(n=96 * 30, seed=0, drift=0.0):
    rng = np.random.default_rng(seed)
    idx = pd.date_range("2024-01-01", periods=n, freq="15min", tz="UTC")
    c = 20000 * np.exp((rng.normal(drift, 0.002, n)).cumsum())
    o = np.r_[c[0], c[:-1]]
    return pd.DataFrame({"open": o, "high": np.maximum(o, c) * 1.001, "low": np.minimum(o, c) * 0.999,
                         "close": c, "volume": rng.uniform(1, 5, n)}, index=idx)


def test_features_haben_keinen_look_ahead():
    df = _df()
    a = all_features(df)
    b = all_features(df.iloc[:2000])
    cols = [x for x in a.columns if x not in ("last_sh", "last_sl")]
    pd.testing.assert_frame_equal(a.iloc[:1990][cols], b.iloc[:1990][cols], check_exact=False, rtol=1e-9, atol=1e-9)
    s1, s2 = session_features(df), session_features(df.iloc[:2000])
    pd.testing.assert_frame_equal(s1.iloc[:1990], s2.iloc[:1990], check_exact=False, rtol=1e-9, atol=1e-9)


def test_hoehere_zeiteinheit_erst_nach_schluss():
    df = _df()
    h = all_features(resample_ohlcv(df, "1h"))
    al = align_higher(h, df.index, pd.Timedelta(hours=1))
    t = df.index[40]                        # irgendwo mitten in einer Stunde
    hour_start = t.floor("1h")
    assert al.loc[t, "close"] == h["close"].loc[hour_start - pd.Timedelta(hours=1)]


def test_sessions_zeigen_offene_boersen():
    df = _df()
    f = session_features(df)
    t = pd.Timestamp("2024-01-05 14:00", tz="UTC")
    r = f.loc[t]
    assert r["tokio_offen"] == 0 and r["london_offen"] == 1 and r["ny_offen"] == 1
    op = session_opinion(r)
    assert "London" in op.regime and "New York" in op.regime


def test_agenten_liefern_meinungen():
    f = all_features(_df()).iloc[-1].to_dict()
    for fn in (ta_opinion, structure_opinion, flow_opinion):
        op = fn(f)
        assert isinstance(op, AgentOpinion) and -1 <= op.value <= 1 and op.reasons
    assert ta_opinion(None).direction == 0


def test_sentiment_trennt_spekulation():
    a = sentiment_opinion(None, ["Bitcoin crash after hack"])
    b = sentiment_opinion(None, ["Bitcoin could crash, traders fear hack"])
    assert a.direction == -1 and abs(a.value) > abs(b.value)
    assert sentiment_opinion(10, []).direction == 1 and sentiment_opinion(None, []).direction == 0


def test_decision_engine_kein_trade_standard():
    weak = [("1h", AgentOpinion("technical", 1, 0.1, 0.5))]
    assert combine(weak).direction == 0 and combine(weak).no_trade
    strong = [(tf, AgentOpinion("technical", 1, 0.9, 0.1, "Trend")) for tf in ("15m", "1h", "4h", "1d")]
    assert combine(strong).direction == 1
    clash = strong[:2] + [(tf, AgentOpinion("technical", -1, 0.9, 0.1)) for tf in ("4h", "1d")]
    assert combine(clash, max_conflict=0.3).direction == 0
    counter = [("15m", AgentOpinion("technical", 1, 0.9, 0.1)), ("1h", AgentOpinion("technical", -1, 0.3, 0.1)),
               ("4h", AgentOpinion("technical", -1, 0.9, 0.1)), ("1d", AgentOpinion("technical", -1, 0.9, 0.1))]
    assert combine(counter, threshold=0.05).direction != 1


def _gate(**kw):
    a = dict(side=1, entry=50000.0, stop=49000.0, take_profit=53000.0, equity=300.0, day_start_equity=300.0,
             peak_equity=300.0, consec_losses=0)
    a.update(kw)
    return rg.evaluate(**a)


def test_gate_regeln():
    ok = _gate()
    assert ok.approved and ok.margin <= 300 * rg.MARGIN_SHARE + 1e-9 and ok.leverage <= 10
    assert ok.risk_eur <= 300 * rg.RISK_PER_TRADE + 1e-9
    assert not _gate(stop=None).approved                                  # Stop Pflicht
    assert not _gate(stop=51000.0).approved                               # falsche Seite
    assert not _gate(take_profit=50300.0).approved                        # Kosten fressen das Ziel
    assert not _gate(equity=200.0).approved                               # Notbremse (30 % unter Höchststand)
    assert not _gate(equity=280.0, day_start_equity=300.0).approved       # Tagesverlust
    assert not _gate(consec_losses=3, minutes_since_loss=10).approved     # Pause
    assert not _gate(open_positions=1).approved and not _gate(halted=True).approved
    assert not _gate(stop=46000.0).approved                               # Stop zu nah an der Liquidation
    assert _gate(consec_losses=2).margin < ok.margin                      # kleiner nach Verlusten, nie größer
    assert _gate(leverage=50).leverage == 10


def test_gate_groesse_aus_stopabstand():
    wide, narrow = _gate(stop=48000.0, take_profit=56000.0), _gate(stop=49500.0, take_profit=51500.0)
    assert wide.approved and narrow.approved
    assert abs(wide.risk_eur - narrow.risk_eur) < 0.5 or wide.margin <= 15 and narrow.margin <= 15


def test_quant_kennzahlen():
    st = trade_stats([0.02, -0.01, 0.03, -0.01, 0.01])
    assert st["trades"] == 5 and abs(st["win_rate"] - 0.6) < 1e-9 and st["profit_factor"] > 1
    mc = monte_carlo([0.02, -0.01, 0.03, -0.01, 0.01] * 4)
    assert mc["end_p5"] <= mc["end_p50"] <= mc["end_p95"]


def test_systemsimulation_laeuft_und_haelt_grenzen():
    df = _df(96 * 400, seed=3)
    p = prepare(df)
    params = {"threshold": 0.15, "max_conflict": 0.8, "atr_mult": 2.0, "rr": 3.0, "atr_tf": "1h", "max_hold": 96}
    trades, eq = simulate(p, 250 * 96, len(df), params)
    assert eq > 0
    for t in trades:
        assert t["pct"] >= -rg.RISK_PER_TRADE * 3 - 0.05
        assert t["grund"] in ("Stop", "Ziel", "Zeit")
