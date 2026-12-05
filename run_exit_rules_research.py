"""Forschung: Ausstiegsregeln von System v1 (nur Rückprüfung, ändert nichts am Live-System).
Vergleicht die alte Regel (fester Stop, Ziel, 24-h-Zeitlimit) mit der seit 04.12.2026 laufenden Regel
(nachgezogener Stop, Einstand-Sicherung, Ausstieg bei Signalwechsel, kein Zeitlimit) und deren Einzelteilen.
Daten werden VOR dem 04.09.2026 abgeschnitten: Der 15m-Tresor (ab 04.09.2026) und der H-009-Prüfzeitraum bleiben ungenutzt.
Start: CANDLES_FILE=<candles_15m.csv.gz> python run_exit_rules_research.py"""

import os

import numpy as np
import pandas as pd

from core import risk_gate as rg
from core.system_account import BREAKEVEN_AT, COST_BUFFER
from core.system_backtest import prepare, simulate
from core.system_live import load_params

CUT = "2026-09-04"          # exklusiv
TEST_FROM = "2025-01-01"
VARIANTS = {"alt (24h-Limit)": (False, False, True), "nur Nachziehen": (True, False, True),
            "nur Signalausstieg": (False, True, True), "neu (live)": (True, True, False)}
RULE = ("Regel (vorab festgelegt): Die neue Ausstiegsregel gilt nur dann als klar besser, wenn Rendite UND maximaler "
        "Rückgang in Gesamt- UND Prüfzeit besser sind als bei der alten Regel.")


def sim(prep, start, end, params, trail, sig, timed, best_on="extrem", brake=True, cost_mult=1.0):
    o, h, l, c = (prep["df"][k].to_numpy() for k in ("open", "high", "low", "close"))
    times, th, hold = prep["df"].index, params["threshold"], params["max_hold"]
    eq = peak = day_eq = 300.0
    consec, last_loss_i, day, trades, i, low_dd = 0, -10**9, None, [], start, 0.0
    while i < end - 2:
        if times[i].date() != day:
            day, day_eq = times[i].date(), eq
        s, b, cf, a = prep["score"][i], prep["bias"][i], prep["conflict"][i], prep["atr"][params["atr_tf"]][i]
        if not (abs(s) >= th and cf <= params["max_conflict"] and not (b * s < 0 and abs(b) >= 0.1) and a > 0):
            i += 1
            continue
        side, e0 = (1 if s > 0 else -1), i + 1
        entry = o[e0]
        stop = entry * (1 - side * params["atr_mult"] * a)
        tp = entry * (1 + side * params["rr"] * params["atr_mult"] * a)
        # brake=False: Konto- und Notbremsen aus, um viele Trades zu bewerten (nur Forschung)
        g = rg.evaluate(side, entry, stop, tp, eq if brake else 300.0, day_eq if brake else 300.0,
                        peak if brake else 300.0, consec if brake else 0,
                        minutes_since_loss=(i - last_loss_i) * 15, hold_days=hold / 96)
        if not g.approved:
            i += 1
            continue
        last = min(e0 + hold, end - 1) if timed else end - 1
        exit_px, j, why = c[last], last, "Zeit" if timed else "Ende"
        dist, best = abs(entry - stop) / entry, entry
        for k in range(e0, last + 1):
            if (l[k] <= stop) if side == 1 else (h[k] >= stop):
                exit_px, j, why = (min(o[k], stop) if side == 1 else max(o[k], stop)), k, "Stop"
                break
            if (h[k] >= tp) if side == 1 else (l[k] <= tp):
                exit_px, j, why = tp, k, "Ziel"
                break
            if trail:                                   # gilt erst ab der nächsten Kerze
                seen = c[k] if best_on == "schluss" else (h[k] if side == 1 else l[k])
                best = max(best, seen) if side == 1 else min(best, seen)
                new = best * (1 - side * dist)
                if side * (best / entry - 1) >= BREAKEVEN_AT * dist:
                    floor = entry * (1 + side * COST_BUFFER)
                    new = max(new, floor) if side == 1 else min(new, floor)
                stop = max(stop, new) if side == 1 else min(stop, new)
            if sig and k < last and side * prep["score"][k] <= -th:
                exit_px, j, why = o[k + 1], k + 1, "Signal"
                break
        move = side * (exit_px / entry - 1)
        cost = (2 * rg.COST_ONE_WAY + 0.0003 * ((j - i) / 96)) * cost_mult
        pnl = max(g.notional * (move - cost), -g.margin)
        pct = pnl / (eq if brake else 300.0)
        eq += pnl
        peak = max(peak, eq)
        low_dd = min(low_dd, eq / peak - 1)
        consec = consec + 1 if pnl < 0 else 0
        if pnl < 0:
            last_loss_i = j
        trades.append({"net": move - cost, "eur": pnl, "pct": pct, "grund": why, "bars": j - e0, "ein": times[e0],
                       "aus": times[j]})
        if brake and eq < peak * (1 - rg.MAX_DRAWDOWN):
            break
        i = j + 1
    return trades, eq, low_dd


def main():
    df = pd.read_csv(os.environ["CANDLES_FILE"], index_col=0, parse_dates=True)
    df = df[df.index < pd.Timestamp(CUT, tz=df.index.tz)]
    assert df.index[-1] < pd.Timestamp(CUT, tz=df.index.tz)
    prep, params = prepare(df), load_params()
    warm, n = 250 * 96, len(df)
    test = int(df.index.searchsorted(pd.Timestamp(TEST_FROM, tz=df.index.tz)))

    # Selbstkontrolle: die alte Variante muss den vorhandenen Simulator exakt nachbilden
    for a in (warm, test):
        ref_t, ref_eq = simulate(prep, a, n, params)
        t, eq, _ = sim(prep, a, n, params, False, False, True)
        assert len(t) == len(ref_t) and abs(eq - ref_eq) < 1e-6, (len(t), len(ref_t), eq, ref_eq)

    out = [f"Ausstiegsregeln System v1, {n} 15m-Kerzen {df.index[0]} bis {df.index[-1]}",
           f"Parameter wie live: {params}", f"Gesamt ab {df.index[warm].date()}, Prüfzeit ab {TEST_FROM}", RULE,
           "Selbstkontrolle: Variante 'alt' = vorhandener Simulator (Trades und Endkonto identisch).", "",
           "A) Mit Notbremse wie live (Start 300 EUR, Lauf endet bei 30 % Rückgang)"]
    res = {}
    for pname, a in (("Gesamt", warm), ("Pruefzeit", test)):
        for name, v in VARIANTS.items():
            t, eq, dd = sim(prep, a, n, params, *v)
            res[(pname, name)] = (eq / 300 - 1, dd)
            out.append(f"{pname:<9} {name:<20} Trades {len(t):4d} Rendite {eq / 300 - 1:+7.1%} Rückgang {dd:+7.1%} "
                       f"Ende {t[-1]['aus'].date() if t else '-'}")
    better = all(res[(p, "neu (live)")][0] > res[(p, "alt (24h-Limit)")][0]
                 and res[(p, "neu (live)")][1] > res[(p, "alt (24h-Limit)")][1] for p in ("Gesamt", "Pruefzeit"))
    out += [f"Ergebnis nach Regel: {'neu ist klar besser' if better else 'neu ist NICHT klar besser'}", "",
            "B) Ohne Kontobremsen, feste Positionsgröße: Ergebnis je Trade nach Kosten (in % der Positionsgröße)"]
    for pname, a, b in (("Gesamt", warm, n), ("Pruefzeit", test, n)):
        for name, v in VARIANTS.items():
            for best_on in (("extrem", "schluss") if v[0] else ("extrem",)):
                t, eq, _ = sim(prep, a, b, params, *v, best_on=best_on, brake=False)
                x = np.array([r["net"] for r in t])
                gross = x.mean() + 2 * rg.COST_ONE_WAY
                why = pd.Series([r["grund"] for r in t]).value_counts().to_dict()
                label = name + (" [Bestkurs=Schluss]" if best_on == "schluss" else "")
                out.append(f"{pname:<9} {label:<38} Trades {len(t):4d} je Trade {x.mean():+.3%} "
                           f"(±{1.96 * x.std(ddof=1) / np.sqrt(len(x)):.3%}), vor Kosten ca. {gross:+.3%}, "
                           f"Treffer {np.mean(x > 0):.0%}, Summe {sum(r['eur'] for r in t):+7.0f} EUR, "
                           f"Dauer {np.median([r['bars'] for r in t]) / 4:.1f} h, Ausstiege {why}")
    out += ["", "C) Je Kalenderjahr, Ergebnis je Trade nach Kosten (ohne Kontobremsen)"]
    for y in range(df.index[warm].year, df.index[-1].year + 1):
        a = max(warm, int(df.index.searchsorted(pd.Timestamp(f"{y}-01-01", tz=df.index.tz))))
        b = int(df.index.searchsorted(pd.Timestamp(f"{y + 1}-01-01", tz=df.index.tz)))
        parts = []
        for name in ("alt (24h-Limit)", "neu (live)"):
            t, _, _ = sim(prep, a, b, params, *VARIANTS[name], brake=False)
            parts.append(f"{name}: {np.mean([r['net'] for r in t]):+.3%} ({len(t)})")
        out.append(f"{y}  " + "   ".join(parts))
    text = "\n".join(out) + "\n"
    print(text)
    os.makedirs("results", exist_ok=True)
    open("results/exit_rules_research.txt", "w", encoding="utf-8").write(text)


if __name__ == "__main__":
    main()
