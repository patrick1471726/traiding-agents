"""Kennzahlen je Kerze (nur pandas/numpy, deterministisch, ohne Look-ahead).
Jede Zeile beschreibt den Stand NACH dem Schluss dieser Kerze. Dieselben Funktionen laufen live und im Backtest."""

import numpy as np
import pandas as pd

OHLCV = {"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"}


def resample_ohlcv(df, rule):
    """Aggregiert feinere Kerzen zu gröberen (z. B. '1h', '4h', '1D'). Nur vollständige Kerzen bleiben."""
    r = df.resample(rule, label="left", closed="left")
    out = r.agg(OHLCV)
    n = r["close"].count()
    full = n.max()
    return out[(n == full) & out["close"].notna()]


def _ema(s, n):
    return s.ewm(span=n, adjust=False, min_periods=n).mean()


def _wilder(s, n):
    return s.ewm(alpha=1.0 / n, adjust=False, min_periods=n).mean()


def ta_features(df):
    c, h, l, v = df["close"], df["high"], df["low"], df["volume"]
    f = pd.DataFrame(index=df.index)
    f["close"] = c
    f["ema9"], f["ema20"], f["ema50"] = _ema(c, 9), _ema(c, 20), _ema(c, 50)
    f["ema100"], f["ema200"] = _ema(c, 100), _ema(c, 200)
    d = c.diff()
    rs = _wilder(d.clip(lower=0), 14) / _wilder((-d).clip(lower=0), 14).replace(0, np.nan)
    f["rsi"] = (100 - 100 / (1 + rs)).fillna(50.0)
    macd = _ema(c, 12) - _ema(c, 26)
    f["macd_hist"] = macd - _ema(macd, 9)
    pc = c.shift(1)
    tr = pd.concat([h - l, (h - pc).abs(), (l - pc).abs()], axis=1).max(axis=1)
    f["atr"] = _wilder(tr, 14)
    f["atr_pct"] = f["atr"] / c
    mid, sd = c.rolling(20).mean(), c.rolling(20).std()
    f["bb_pos"] = ((c - mid) / (2 * sd.replace(0, np.nan))).clip(-1.5, 1.5)
    up, dn = h.diff(), -l.diff()
    pdm = pd.Series(np.where((up > dn) & (up > 0), up, 0.0), index=df.index)
    ndm = pd.Series(np.where((dn > up) & (dn > 0), dn, 0.0), index=df.index)
    atr_s = _wilder(tr, 14).replace(0, np.nan)
    pdi, ndi = 100 * _wilder(pdm, 14) / atr_s, 100 * _wilder(ndm, 14) / atr_s
    dx = 100 * (pdi - ndi).abs() / (pdi + ndi).replace(0, np.nan)
    f["adx"] = _wilder(dx.fillna(0), 14)
    f["di_diff"] = pdi - ndi
    rsi = f["rsi"]
    lo, hi = rsi.rolling(14).min(), rsi.rolling(14).max()
    f["stoch_rsi"] = ((rsi - lo) / (hi - lo).replace(0, np.nan)).fillna(0.5) * 100
    tp = (h + l + c) / 3
    f["vwap_dev"] = (c / ((tp * v).rolling(50).sum() / v.rolling(50).sum().replace(0, np.nan)) - 1)
    return f


def structure_features(df, k=2, memory=20):
    """Marktstruktur: Swing-Hochs/-Tiefs (bestätigt erst k Kerzen später), BOS, CHoCH, Liquidity Sweep, Fair Value Gap."""
    h, l, c = df["high"], df["low"], df["close"]
    win = 2 * k + 1
    is_sh = (h == h.rolling(win, center=True).max())
    is_sl = (l == l.rolling(win, center=True).min())
    last_sh = h.where(is_sh).shift(k).ffill()            # erst k Kerzen später bekannt
    last_sl = l.where(is_sl).shift(k).ffill()
    up_break = (c > last_sh) & (c.shift(1) <= last_sh.shift(1))
    dn_break = (c < last_sl) & (c.shift(1) >= last_sl.shift(1))
    ev = pd.Series(0, index=df.index)
    ev[up_break] = 1
    ev[dn_break] = -1
    ev = ev.where(~(up_break & dn_break), 0)
    state = ev.replace(0, np.nan).ffill().fillna(0)      # Richtung des letzten BOS
    prev_state = state.where(ev != 0).shift(1).ffill().fillna(0)
    flipped = ((ev != 0) & (ev != prev_state) & (prev_state != 0)).astype(int)
    f = pd.DataFrame(index=df.index)
    f["struct"] = state
    f["choch"] = flipped.rolling(10, min_periods=1).max()
    bull_sweep = ((l < last_sl) & (c > last_sl)).astype(int)
    bear_sweep = ((h > last_sh) & (c < last_sh)).astype(int)
    f["sweep"] = bull_sweep.rolling(5, min_periods=1).max() - bear_sweep.rolling(5, min_periods=1).max()
    bull_gap = (l > h.shift(2)).astype(int)
    bear_gap = (h < l.shift(2)).astype(int)
    f["fvg"] = bull_gap.rolling(memory, min_periods=1).max() - bear_gap.rolling(memory, min_periods=1).max()
    f["last_sh"], f["last_sl"] = last_sh, last_sl
    return f


def flow_features(df, n=50, p=10):
    c, h, l, v = df["close"], df["high"], df["low"], df["volume"]
    f = pd.DataFrame(index=df.index)
    f["vol_z"] = ((v - v.rolling(n).mean()) / v.rolling(n).std().replace(0, np.nan)).fillna(0)
    rng = (h - l).replace(0, np.nan)
    press = ((2 * c - h - l) / rng).fillna(0) * v
    f["pressure"] = (press.rolling(p).sum() / v.rolling(p).sum().replace(0, np.nan)).fillna(0).clip(-1, 1)
    return f


def all_features(df):
    return pd.concat([ta_features(df), structure_features(df), flow_features(df)], axis=1)


def align_higher(feat, base_index, tf_delta):
    """Bringt Kennzahlen einer gröberen Zeiteinheit auf den Takt der feinen Kerzen, ohne Look-ahead:
    Eine gröbere Kerze mit Start t ist erst ab t + tf_delta bekannt."""
    f = feat.copy()
    f.index = f.index + tf_delta
    return f.reindex(f.index.union(base_index)).ffill().reindex(base_index)


# Handelssitzungen in UTC (Winterzeit grob; Sommerzeit verschiebt London/New York um 1 Stunde)
SESSIONS = {"Tokio": (0, 9), "London": (7, 16), "New York": (13, 21)}


def session_features(df):
    """Handelszeiten: welche Börsenzeiten laufen, Kursbewegung seit Sitzungsbeginn, wie lebhaft ist diese Stunde
    im Vergleich zum Durchschnitt (nur aus bisherigen Daten, ohne Look-ahead)."""
    idx = df.index
    hour = pd.Series(idx.hour + idx.minute / 60.0, index=idx)
    f = pd.DataFrame(index=idx)
    c, o = df["close"], df["open"]
    for name, (a, b) in SESSIONS.items():
        key = {"Tokio": "tokio", "London": "london", "New York": "ny"}[name]
        on = (hour >= a) & (hour < b)
        f[f"{key}_offen"] = on.astype(int)
        day = pd.Series(idx.normalize(), index=idx)
        start_open = o.where(on & ~on.shift(1, fill_value=False)).groupby(day).transform("first").ffill()
        f[f"{key}_ret"] = np.where(on, c / start_open - 1, 0.0)
    ret = c.pct_change().abs()
    h_int = pd.Series(idx.hour, index=idx)
    hour_mean = ret.groupby(h_int).transform(lambda s: s.shift(1).expanding(min_periods=5).mean())
    f["aktiv_rel"] = (hour_mean / ret.shift(1).expanding(min_periods=50).mean()).fillna(1.0)
    return f


def session_opinion(row):
    from agents.opinion import AgentOpinion, _dir
    if row is None:
        return AgentOpinion("sessions", 0, 0.0, 1.0, "unbekannt", ["keine Daten"])
    open_names = [n for n, k in (("Tokio", "tokio"), ("London", "london"), ("New York", "ny")) if row.get(f"{k}_offen", 0)]
    rel = float(row.get("aktiv_rel", 1.0))
    ret = {"Tokio": row.get("tokio_ret", 0.0), "London": row.get("london_ret", 0.0), "New York": row.get("ny_ret", 0.0)}
    lead = open_names[-1] if open_names else None          # zuletzt eröffnete Börse prägt den Moment
    drift = float(ret[lead]) if lead else 0.0
    score = float(np.tanh(drift / 0.01)) * (0.5 if rel < 1 else 1.0)
    why = [("Offen: " + ", ".join(open_names)) if open_names else "Keine der drei Börsen offen",
           f"Lebhaftigkeit dieser Stunde {rel:.2f}x des Durchschnitts"]
    if lead:
        why.append(f"{lead}: {drift * 100:+.2f} % seit Eröffnung")
    return AgentOpinion("sessions", _dir(score, 0.2), min(0.6, abs(score)), 0.7,
                        "+".join(open_names) or "Ruhephase", why, {"aktiv_rel": rel})
