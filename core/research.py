"""
Strategie-Forschung auf Tageskerzen (schnell, vektorisiert).

Regeln gegen Selbsttäuschung:
- Signal am Schluss von Tag t-1 -> Position ab Eröffnung von Tag t (kein Blick
  in die Zukunft).
- Gebühr + Slippage bei jeder Positionsänderung.
- Auswahl nur auf dem Trainingszeitraum, Bewertung auf dem unberührten
  Prüfzeitraum.
"""

import itertools
import math

import numpy as np
import pandas as pd

from core.indicators import ema

COST_PER_SIDE = 0.0025 + 0.0005         # Gebühr + Slippage

TRAIN = ("2012-01-01", "2020-12-31")
HOLDOUT = ("2021-01-01", "2100-01-01")
ERAS = {
    "2012-2016": ("2012-01-01", "2016-12-31"),
    "2017-2020": ("2017-01-01", "2020-12-31"),
    "2021-heute": HOLDOUT,
}


# ---------- Signale: True = "investiert nach dem Schluss von Tag t" ----------

def sma_trend(df, n):
    return df["close"] > df["close"].rolling(n).mean()


def ema_cross(df, fast, slow):
    return ema(df["close"], fast) > ema(df["close"], slow)


def donchian(df, entry, exit_):
    """Einstieg über dem Hoch der letzten `entry` Tage, Ausstieg unter dem
    Tief der letzten `exit_` Tage (jeweils ohne den aktuellen Tag)."""
    up = df["high"].rolling(entry).max().shift(1).to_numpy()
    down = df["low"].rolling(exit_).min().shift(1).to_numpy()
    close = df["close"].to_numpy()
    state = np.zeros(len(df), dtype=bool)
    on = False
    for i in range(len(df)):
        if not on and close[i] > up[i]:          # NaN-Vergleich ist False
            on = True
        elif on and close[i] < down[i]:
            on = False
        state[i] = on
    return pd.Series(state, index=df.index)


def momentum(df, n):
    """Investiert, wenn der Kurs höher als vor n Tagen liegt."""
    return df["close"].pct_change(n) > 0


def bollinger_revert(df, n, k):
    """Gegentrend: Einstieg unter dem unteren Band (Mittel - k*Std),
    Ausstieg, sobald der Kurs wieder über dem Mittelwert liegt."""
    mean = df["close"].rolling(n).mean()
    lower = (mean - k * df["close"].rolling(n).std()).to_numpy()
    mean_v = mean.to_numpy()
    close = df["close"].to_numpy()
    state = np.zeros(len(df), dtype=bool)
    on = False
    for i in range(len(df)):
        if not on and close[i] < lower[i]:
            on = True
        elif on and close[i] > mean_v[i]:
            on = False
        state[i] = on
    return pd.Series(state, index=df.index)


# ---------- Positionsgröße ----------

def to_position(df, state, sizing="full", target_vol=0.5):
    """Position, die ab Eröffnung von Tag t gehalten wird."""
    state = state.astype(float)
    if sizing == "vol":
        vol = df["close"].pct_change().rolling(20).std() * math.sqrt(365)
        scale = (target_vol / vol).clip(upper=1.0).fillna(0.0)
        state = state * scale
    return state.shift(1).fillna(0.0)           # erst am Folgetag wirksam


# ---------- Simulation ----------

def simulate(df, pos, cost=COST_PER_SIDE):
    """Tagesrenditen der Strategie (Eröffnung bis Eröffnung)."""
    day_return = df["open"].shift(-1) / df["open"] - 1.0
    turnover = pos.diff().abs()
    turnover.iloc[0] = abs(pos.iloc[0])
    strat = pos * day_return - turnover * cost
    return strat.iloc[:-1], day_return.iloc[:-1], pos.iloc[:-1]


def metrics(returns, pos=None):
    r = returns.dropna()
    if len(r) < 30:
        return None
    equity = (1 + r).cumprod()
    years = len(r) / 365.0
    total = float(equity.iloc[-1] - 1)
    cagr = float(equity.iloc[-1] ** (1 / years) - 1) if equity.iloc[-1] > 0 else -1.0
    max_dd = float((1 - equity / equity.cummax()).max())
    sd = float(r.std())
    out = {
        "total": total,
        "cagr": cagr,
        "max_dd": max_dd,
        "calmar": cagr / max_dd if max_dd > 0 else float("nan"),
        "sharpe": float(r.mean() / sd * math.sqrt(365)) if sd > 0 else 0.0,
    }
    if pos is not None:
        p = pos.loc[r.index]
        out["trades"] = int(((p > 0) & (p.shift(1).fillna(0) == 0)).sum())
        out["invested"] = float((p > 0).mean())
    return out


def slice_period(series, period):
    return series.loc[period[0]:period[1]]


# ---------- Gitter aller Kandidaten ----------

def candidate_grid():
    grid = []
    for sizing in ("full", "vol"):
        for n in (50, 100, 150, 200):
            grid.append((f"SMA({n})", sizing, lambda d, n=n: sma_trend(d, n)))
        for f, s in ((20, 100), (50, 200), (30, 150)):
            grid.append((f"EMA({f}/{s})", sizing,
                         lambda d, f=f, s=s: ema_cross(d, f, s)))
        for e, x in ((20, 10), (50, 25), (100, 50)):
            grid.append((f"Donchian({e}/{x})", sizing,
                         lambda d, e=e, x=x: donchian(d, e, x)))
        for n in (30, 90, 180):
            grid.append((f"Momentum({n})", sizing,
                         lambda d, n=n: momentum(d, n)))
        for n, k in ((20, 2.0), (50, 2.0)):
            grid.append((f"Bollinger({n},{k:g})", sizing,
                         lambda d, n=n, k=k: bollinger_revert(d, n, k)))
    return grid


def find_candidate(name, sizing):
    for n, sz, fn in candidate_grid():
        if n == name and sz == sizing:
            return fn
    raise KeyError((name, sizing))


def random_timing_test(df, pos, period, n=500, seed=0, cost=COST_PER_SIDE):
    """Wie oft schlägt eine zeitlich verschobene Kopie derselben Positionen
    (gleiche Haltedauer und Handelshäufigkeit) die echte Strategie?
    Gibt (Sharpe der Strategie, p-Wert) zurück. Kleiner p-Wert = weniger
    wahrscheinlich nur Zufall."""
    day_return = (df["open"].shift(-1) / df["open"] - 1.0).iloc[:-1]
    r = day_return.to_numpy()
    p = pos.iloc[:-1].to_numpy()
    mask = ((day_return.index >= pd.Timestamp(period[0], tz="UTC")) &
            (day_return.index <= pd.Timestamp(period[1], tz="UTC")))

    def sharpe(position):
        turnover = np.abs(np.diff(position, prepend=position[0]))
        x = (position * r - turnover * cost)[mask]
        sd = x.std()
        return x.mean() / sd if sd > 0 else 0.0

    actual = sharpe(p)
    rng = np.random.default_rng(seed)
    size = len(p)
    hits = sum(
        sharpe(np.roll(p, int(rng.integers(30, size - 30)))) >= actual
        for _ in range(n)
    )
    return actual * math.sqrt(365), (hits + 1) / (n + 1)


def yearly_returns(returns):
    out = {}
    for year, group in returns.dropna().groupby(returns.dropna().index.year):
        out[int(year)] = float((1 + group).prod() - 1)
    return out


def run_grid(df):
    rows = []
    for name, sizing, fn in candidate_grid():
        pos = to_position(df, fn(df), sizing)
        strat, _, held = simulate(df, pos)
        row = {"strategy": name, "sizing": sizing}
        for label, period in {**ERAS, "train": TRAIN, "holdout": HOLDOUT,
                              "all": ("1900-01-01", "2100-01-01")}.items():
            m = metrics(slice_period(strat, period),
                        slice_period(held, period))
            row[label] = m
        rows.append(row)
    return rows


def buy_and_hold(df):
    day_return = df["open"].shift(-1) / df["open"] - 1.0
    r = day_return.iloc[:-1]
    out = {}
    for label, period in {**ERAS, "train": TRAIN, "holdout": HOLDOUT,
                          "all": ("1900-01-01", "2100-01-01")}.items():
        out[label] = metrics(slice_period(r, period))
    return out


def ranked_by_train(rows):
    ranked = [r for r in rows if r["train"]]
    ranked.sort(key=lambda r: -(r["train"]["calmar"]
                                if r["train"]["calmar"] == r["train"]["calmar"]
                                else -9))
    return ranked


# ---------- Bericht ----------

def _fmt(m):
    if m is None:
        return "   -   "
    return (f"{m['cagr'] * 100:+6.1f}%/J  Rückgang {m['max_dd'] * 100:4.0f}%  "
            f"Calmar {m['calmar']:5.2f}")


def format_report(df, rows, repaired=0):
    bh = buy_and_hold(df)
    out = []
    out.append(
        f"Daten: {df.index[0].date()} bis {df.index[-1].date()}, "
        f"{len(df)} Tageskerzen, {repaired} korrigiert\n"
        f"Kosten: {COST_PER_SIDE * 100:.2f} % pro Positionsänderung "
        f"(Gebühr + Slippage)\n"
        "Calmar = Jahresrendite / maximaler Rückgang (höher = besser)\n")

    out.append("--- Kaufen und Halten ---")
    for label in list(ERAS) + ["train", "holdout", "all"]:
        out.append(f"{label:>11}: {_fmt(bh[label])}")

    ranked = ranked_by_train(rows)

    out.append("\n--- Beste 8 nach TRAININGSZEITRAUM (2012-2020) ---")
    out.append("Prüfzeitraum 2021-heute wurde NICHT zur Auswahl benutzt.")
    for r in ranked[:8]:
        out.append(f"{r['strategy']:<18} {r['sizing']:<4}")
        out.append(f"    Training : {_fmt(r['train'])}")
        out.append(f"    Prüfung  : {_fmt(r['holdout'])}   "
                   f"Trades {r['holdout'].get('trades', 0) if r['holdout'] else 0}")

    out.append("\n--- Zufallstest für die 3 besten (Prüfzeitraum) ---")
    out.append("p-Wert = Anteil zeitlich verschobener Kopien, die gleich gut "
               "oder besser sind (klein = unwahrscheinlich Zufall).")
    out.append(f"Getestete Kandidaten insgesamt: {len(rows)} "
               "(bei vielen Tests sind einzelne kleine p-Werte erwartbar)")
    for r in ranked[:3]:
        fn = find_candidate(r["strategy"], r["sizing"])
        pos = to_position(df, fn(df), r["sizing"])
        sharpe, pval = random_timing_test(df, pos, HOLDOUT)
        strat, day, _ = simulate(df, pos)
        yearly = yearly_returns(slice_period(strat, HOLDOUT))
        hold = yearly_returns(slice_period(day, HOLDOUT))
        out.append(f"{r['strategy']} {r['sizing']}: Sharpe {sharpe:5.2f}, "
                   f"p = {pval:.3f}")
        out.append("    Jahre Strategie : " + ", ".join(
            f"{y}: {v * 100:+.0f}%" for y, v in yearly.items()))
        out.append("    Jahre Halten    : " + ", ".join(
            f"{y}: {v * 100:+.0f}%" for y, v in hold.items()))

    cal = [r["holdout"]["calmar"] for r in rows
           if r["holdout"] and r["holdout"]["calmar"] == r["holdout"]["calmar"]]
    if cal:
        out.append(f"\nMedian Calmar aller {len(cal)} Kandidaten im Prüfzeitraum: "
                   f"{float(np.median(cal)):.2f}  "
                   f"(Kaufen und Halten: {bh['holdout']['calmar']:.2f})")

    out.append("\n--- Robustheit: Calmar je Zeitraum (alle Kandidaten) ---")
    out.append(f"{'Strategie':<18}{'Pos':<5}" +
               "".join(f"{k:>12}" for k in ERAS))
    for r in sorted(rows, key=lambda r: r["strategy"]):
        vals = "".join(
            f"{(r[k]['calmar'] if r[k] else float('nan')):>12.2f}"
            for k in ERAS)
        out.append(f"{r['strategy']:<18}{r['sizing']:<5}{vals}")
    return "\n".join(out) + "\n"
