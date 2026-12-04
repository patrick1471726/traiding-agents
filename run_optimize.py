"""Kontinuierliche Walk-Forward-Optimierung von System v1 (NUR Rückprüfung; kein Handel, kein Echtgeld).

Ein Start = ein Lauf mit harter Zeit- und Iterationsgrenze. Der Stand liegt in OUT (Standard results/opt) und wird beim
nächsten Start exakt an der letzten gespeicherten Iteration fortgesetzt. Der Live-/Paper-Betrieb wird nie verändert:
Das Ergebnis ist höchstens ein VORSCHLAG (champion.json), den nur der Mensch übernehmen kann.

Umgebungsvariablen:
  OUT               Ausgabeordner (nie Projektwurzel, nie paper/)
  CANDLES_FILE      Kerzen aus Datei statt von Bitvavo (CSV, Index = Zeit)
  N_CANDLES         so viele 15-Minuten-Kerzen höchstens laden (Standard 250000, Bitvavo liefert, was es hat)
  MAX_ITER          höchstens so viele Iterationen in diesem Lauf (Standard 400)
  MAX_SECONDS       harte Rechenzeit dieses Laufs in Sekunden (Standard 15000 = 4 h 10 min)
  MAX_RUNS_WEEK     Budget: höchstens so viele Läufe in 7 Tagen (Standard 1)
  FORCE             1 = Budget von Hand übergehen (wird protokolliert)
  SAVE_CMD          Befehl zum Zwischensichern (z. B. bash scripts/save_opt.sh), alle SAVE_EVERY_S Sekunden
  Stopp: Datei OUT/STOP anlegen (oder Lauf in GitHub abbrechen). Fortsetzen: Datei entfernen, neu starten.
"""

import copy
import datetime as dt
import itertools
import json
import os
import signal
import subprocess
import sys
import time

from config import CONFIG
from core import opt_store as store
from core import optimizer as O
from core.walkforward import check_plan, make_plan

OUT = os.environ.get("OUT", "results/opt")
N_CANDLES = int(os.environ.get("N_CANDLES", "250000"))
MAX_ITER = int(os.environ.get("MAX_ITER", "400"))
MAX_SECONDS = float(os.environ.get("MAX_SECONDS", "15000"))
MAX_RUNS_WEEK = int(os.environ.get("MAX_RUNS_WEEK", "1"))
FORCE = os.environ.get("FORCE", "0") in ("1", "true", "yes")
SAVE_CMD = os.environ.get("SAVE_CMD", "")
SAVE_EVERY_S = float(os.environ.get("SAVE_EVERY_S", "600"))
COMMIT = os.environ.get("GITHUB_SHA", "lokal")
# Walk-Forward-Fenster (Standard für den Betrieb; kleinere Werte nur für Tests mit künstlichen Daten)
WF = {"warmup_bars": int(os.environ.get("WF_WARMUP_DAYS", "250")) * 96, "train_days": int(os.environ.get("WF_TRAIN_DAYS", "180")),
      "test_days": int(os.environ.get("WF_TEST_DAYS", "30")), "tresor_days": int(os.environ.get("WF_TRESOR_DAYS", "90")),
      "embargo_bars": 2 * 480}                       # >= größte mögliche Haltedauer (max_hold 480 Kerzen) mit Reserve

_stop = {"flag": False}


def _on_signal(signum, frame):
    _stop["flag"] = True
    raise KeyboardInterrupt


def guard():
    """Harte Sicherheitsprüfung vor jedem Lauf."""
    if CONFIG.LIVE_TRADING or not CONFIG.PAPER_TRADING:
        raise SystemExit("ABBRUCH: LIVE_TRADING ist eingeschaltet. Die Optimierung läuft nur im reinen Paper-Modus.")
    return store.assert_safe_out(OUT)


def load_data():
    import pandas as pd
    if os.environ.get("CANDLES_FILE"):
        df = pd.read_csv(os.environ["CANDLES_FILE"], index_col=0, parse_dates=True)
        if df.index.tz is None:
            df.index = df.index.tz_localize("UTC")
        return df[["open", "high", "low", "close", "volume"]].astype(float)
    from core.data import fetch_candles
    return fetch_candles(CONFIG.MARKET, "15m", N_CANDLES, pause=0.12)


def new_state(fp, df):
    return {"schema": store.SCHEMA, "iter": 0, "versuche": 0, "champion": dict(O.START_PARAMS), "champion_seit": 0,
            "champion_status": "Startwert = aktuelle Live-Konfiguration", "tried": [], "queue": [], "near": [],
            "datenversion": fp, "daten": {"von": str(df.index[0]), "bis": str(df.index[-1]), "kerzen": len(df)},
            "tresor_blicke": {}, "laeufe": [], "trial_srs_diff": [], "trial_srs_abs": [], "status": "läuft",
            "hinweis": "Nur Rückprüfung. champion.json ist ein Vorschlag und wird nie automatisch übernommen."}


def event(kind, **kw):
    store.append_jsonl(OUT, "ereignisse.jsonl", {"zeit": dt.datetime.now(dt.timezone.utc).isoformat(), "art": kind, **kw})


def next_candidate(S, champ, hints):
    tried = set(S["tried"])
    for ch in S["queue"]:
        if O.change_key(ch) not in tried and any(champ.get(k) != v for k, v in ch.items()):
            return ch, "Warteschlange (aus Analyse)"
    for key, v in O.candidates(champ, set(), hints):
        ch = {key: v}
        if O.change_key(ch) not in tried:
            return ch, "Einzeländerung"
    for a, b in itertools.combinations(S["near"], 2):
        if set(a) & set(b):
            continue
        ch = {**a, **b}
        if O.change_key(ch) not in tried:
            return ch, "Kombination knapper Kandidaten"
    return None, ""


def strip(ev):
    return {k: v for k, v in ev.items() if not k.startswith("_") and k != "daily"}


def iterate(E, S, champ_ev):
    """Eine Iteration: Kandidat bewerten, Hürden der Reihe nach, Entscheidung. Gibt (Protokollzeile, neuer Champion-ev)."""
    champ = S["champion"]
    train_trades = champ_ev["_train"]
    for t in train_trades:
        t["idx"] = t["i_ein"]
    hints = O.hints_from(O.breakdown(train_trades, E.df, E.prep(champ)))      # NUR Trainingsdaten (kein Leakage)
    change, source = next_candidate(S, champ, hints)
    if change is None:
        return None, champ_ev
    cand = dict(champ, **change)
    S["versuche"] += 1
    n_trials = S["versuche"]
    ev = O.base_eval(E, cand)
    sep = O.separate_sides(E, cand)
    a, b = ev["daily"].align(champ_ev["daily"], fill_value=0.0)
    sr_diff = O.sharpe((a - b).to_numpy())
    gates, extra, status = [], {}, None
    g = O.h1_data(ev)
    gates.append(g)
    passed = g["ok"]
    if passed:
        g = O.h2_champion(ev, champ_ev)
        gates.append(g)
        passed = g["ok"]
    if passed:
        g, bad_sides = O.h5_sides(ev, cand)
        gates.append(g)
        passed = g["ok"]
        for sd in bad_sides:                                      # Analyse: schwache Seite abschalten als nächster Versuch
            other = {"long": "short", "short": "long"}[sd]
            q = dict(change, sides=other) if cand.get("sides", "both") == "both" else None
            if q and O.change_key(q) not in S["tried"] and q not in S["queue"]:
                S["queue"].append(q)
    if passed:
        g = O.h4_phases(ev, champ_ev)
        gates.append(g)
        passed = g["ok"]
    if passed:
        g = O.h3_costs(E, cand, champ)
        gates.append(g)
        passed = g["ok"]
    if passed:
        g, extra["statistik"] = O.h6_stats(ev, champ_ev, S["trial_srs_diff"], n_trials)
        gates.append(g)
        passed = g["ok"]
    if passed:
        g = O.h7_plateau(E, champ, change, champ_ev)
        gates.append(g)
        passed = g["ok"]
    if passed:
        key = E.plan.tresor_von
        looks = S["tresor_blicke"].get(key, 0)
        if looks >= O.GATES["tresor_max_looks"]:
            g = O.gate("H8 Tresor", False, f"Tresor ab {key} schon {looks}x angesehen: verbraucht, wartet auf neue Daten",
                       "wartet auf neue Daten")
        else:
            S["tresor_blicke"][key] = looks + 1
            g, extra["tresor"] = O.h8_tresor(E, cand, champ)
            g["detail"] += f" (Blick {looks + 1} von {O.GATES['tresor_max_looks']})"
        gates.append(g)
        passed = g["ok"]
    if gates[0]["ok"] and len(change) == 1 and ev["fit_oos"] > champ_ev["fit_oos"] and change not in S["near"]:
        S["near"].append(change)                                 # knapper Kandidat (für spätere Kombinationen)

    S["tried"].append(O.change_key(change))
    S["queue"] = [q for q in S["queue"] if O.change_key(q) != O.change_key(change)]
    S["trial_srs_diff"].append(sr_diff)
    S["trial_srs_abs"].append(ev["sr_oos"])
    failed = next((x for x in gates if not x["ok"]), None)
    if passed:
        absolute = O.absolute_check(ev, S["trial_srs_abs"], n_trials)
        status = "belastbar" if absolute["ok"] else "Forschungs-Champion (besser, aber ohne nachgewiesenen Vorteil)"
        extra["absolut"] = absolute
        decision = "neuer Champion"
    else:
        status = failed.get("status") or "verworfen"
        decision = "verworfen"
    rec = {"iteration": S["iter"] + 1, "versuch": n_trials, "zeit": dt.datetime.now(dt.timezone.utc).isoformat(),
           "commit": COMMIT, "datenversion": S["datenversion"], "quelle": source, "aenderung": change, "kandidat": cand,
           "champion_vorher": champ, "entscheidung": decision, "status": status,
           "gescheitert_an": failed["huerde"] if failed else None, "huerden": gates,
           "nicht_geprueft": [h for h in ("H1", "H2", "H5", "H4", "H3", "H6", "H7", "H8")
                              if not any(x["huerde"].startswith(h) for x in gates)],
           "kandidat_bewertung": strip(ev), "champion_bewertung": {"fit_oos": champ_ev["fit_oos"], "fit_is": champ_ev["fit_is"],
                                                                   "oos": champ_ev["oos"]},
           "seiten_getrennt": sep, "sr_diff": sr_diff, "sr_oos": ev["sr_oos"], "live_faehig": O.live_faehig(cand), **extra}
    return rec, (ev if passed else champ_ev)


def save_point(S, rec, new_champ):
    """Reihenfolge: Protokoll -> (Champion-Protokoll) -> Spielstand. Der Spielstand zählt; Überhang wird beim Fortsetzen verworfen."""
    store.append_jsonl(OUT, "iterations.jsonl", rec)
    if new_champ:
        store.append_jsonl(OUT, "champions.jsonl", {"iteration": rec["iteration"], "zeit": rec["zeit"], "params": rec["kandidat"],
                                                    "vorher": rec["champion_vorher"], "status": rec["status"],
                                                    "live_faehig": rec["live_faehig"], "huerden": rec["huerden"],
                                                    "absolut": rec.get("absolut")})
        S["champion"], S["champion_seit"], S["champion_status"] = rec["kandidat"], rec["iteration"], rec["status"]
        S["tried"], S["near"], S["queue"] = [], [], []           # neue Basis: alle Einzeländerungen wieder offen
    S["iter"] = rec["iteration"]
    store.atomic_json(OUT, "opt_state.json", S)
    store.atomic_json(OUT, "champion.json", {"params": S["champion"], "status": S["champion_status"],
                                             "seit_iteration": S["champion_seit"], "live_faehig": O.live_faehig(S["champion"]),
                                             "hinweis": "VORSCHLAG. Wird nie automatisch in den Paper-Betrieb übernommen."})


def resume_consistency(S):
    k = S["iter"]
    dropped = store.truncate_jsonl(OUT, "iterations.jsonl", lambda r: r.get("iteration", 0) <= k)
    dropped += store.truncate_jsonl(OUT, "champions.jsonl", lambda r: r.get("iteration", 0) <= k)
    return dropped


def stop_requested():
    return _stop["flag"] or os.path.exists(os.path.join(OUT, "STOP"))


def main():
    """Wie run(), hält aber einen Fehlerabbruch im Spielstand und im Bericht fest (gespeicherter Stand bleibt gültig)."""
    try:
        return run_once()
    except (KeyboardInterrupt, SystemExit):
        raise
    except Exception as exc:
        S = store.load_state(OUT) if os.path.isdir(OUT) else None
        if S and S.get("laeufe") and "ende" not in S["laeufe"][-1]:
            S["laeufe"][-1].update(ende=dt.datetime.now(dt.timezone.utc).isoformat(), grund=f"Fehler: {type(exc).__name__}: {str(exc)[:200]}")
            store.atomic_json(OUT, "opt_state.json", S)
            event("fehler", text=f"{type(exc).__name__}: {str(exc)[:500]}", iteration=S["iter"])
            write_report(S)
        raise


def run_once():
    t0 = time.time()
    guard()
    os.makedirs(OUT, exist_ok=True)
    signal.signal(signal.SIGTERM, _on_signal)
    if store.archive_old_run(OUT):
        event("archiviert", text="Alter Stand (Lauf 1, Schema 1) vollständig nach archiv/lauf1 verschoben")
    if os.path.exists(os.path.join(OUT, "STOP")):
        print("STOP-Datei vorhanden: kein Lauf.", flush=True)
        return 0
    df = load_data()
    fp = store.data_fingerprint(df)
    S = store.load_state(OUT) or new_state(fp, df)
    dropped = resume_consistency(S)
    if dropped:
        event("fortsetzung_abgleich", verworfene_protokollzeilen=dropped, iteration=S["iter"])
    now = dt.datetime.now(dt.timezone.utc)
    ok, why = store.budget_check(S["laeufe"], now, MAX_RUNS_WEEK, FORCE)
    event("budget", erlaubt=ok, begruendung=why)
    if not ok:
        print("Kein Lauf:", why, flush=True)
        store.atomic_json(OUT, "opt_state.json", S)
        write_report(S)
        return 0
    run = {"start": now.isoformat(), "commit": COMMIT, "kerzen": len(df), "von": str(df.index[0]), "bis": str(df.index[-1]),
           "datenversion": fp, "erzwungen": FORCE, "iter_start": S["iter"], "zaehlt": True}
    S["laeufe"].append(run)
    if S["datenversion"] != fp:
        event("neue_daten", alt=S["datenversion"], neu=fp, bis=str(df.index[-1]))
        S["datenversion"], S["tried"], S["near"], S["queue"] = fp, [], [], []
        S["daten"] = {"von": str(df.index[0]), "bis": str(df.index[-1]), "kerzen": len(df)}
    store.atomic_json(OUT, "opt_state.json", S)

    plan = make_plan(df.index, **WF)
    check_plan(plan, len(df))
    store.atomic_json(OUT, "plan.json", plan.to_dict())
    print(f"Kerzen {len(df)} {df.index[0]} bis {df.index[-1]}; {len(plan.folds)} Folds; Tresor ab {plan.tresor_von}", flush=True)
    end_reason = ""
    if len(plan.folds) < O.GATES["min_folds"]:
        end_reason = f"nicht ausreichend bewertbar: nur {len(plan.folds)} Testfenster (nötig {O.GATES['min_folds']})"
        S["status"] = end_reason
    else:
        ops = O.prepare_ops(df)
        E = O.Evaluator(ops, plan)
        run["sekunden_vorbereitung"] = round(time.time() - t0, 1)
        champ_ev = O.base_eval(E, S["champion"])
        S["champion_bewertung"] = {"fit_oos": champ_ev["fit_oos"], "fit_is": champ_ev["fit_is"], "oos": champ_ev["oos"],
                                   "folds": champ_ev["folds"], "seiten": champ_ev["seiten"], "phasen": champ_ev["phasen"],
                                   "seiten_getrennt": O.separate_sides(E, S["champion"]),
                                   "h1": O.h1_data(champ_ev)}
        last_save, done, it_times = time.time(), 0, []
        try:
            while True:
                elapsed = time.time() - t0
                avg = sum(it_times) / len(it_times) if it_times else 0.0
                if done >= MAX_ITER:
                    end_reason = f"Iterationsgrenze {MAX_ITER} erreicht"
                    break
                if elapsed + 1.5 * avg > MAX_SECONDS:
                    end_reason = f"Zeitgrenze {MAX_SECONDS:.0f} s erreicht"
                    break
                if stop_requested():
                    end_reason = "Stopp angefordert"
                    break
                ti = time.time()
                S2 = copy.deepcopy(S)                    # Iteration arbeitet auf einer Kopie: Abbruch mittendrin ändert nichts
                rec, new_ev = iterate(E, S2, champ_ev)
                if rec is None:
                    end_reason = "ausgeschöpft: keine ungeprüften Änderungen mehr (wartet auf neue Daten)"
                    S["status"] = end_reason
                    store.atomic_json(OUT, "opt_state.json", S)
                    break
                save_point(S2, rec, rec["entscheidung"] == "neuer Champion")
                S, run, champ_ev = S2, S2["laeufe"][-1], new_ev     # erst jetzt gilt die Iteration als erledigt
                done += 1
                it_times.append(time.time() - ti)
                print(f"#{rec['iteration']:4d} {json.dumps(rec['aenderung'], ensure_ascii=False)[:60]:60s} -> {rec['status']}"
                      f"{' @ ' + rec['gescheitert_an'] if rec['gescheitert_an'] else ''} ({it_times[-1]:.1f}s)", flush=True)
                if SAVE_CMD and time.time() - last_save > SAVE_EVERY_S:
                    write_report(S)
                    subprocess.run(SAVE_CMD, shell=True, check=False)
                    last_save = time.time()
        except KeyboardInterrupt:
            end_reason = "abgebrochen (Signal); Stand der letzten vollständigen Iteration ist gespeichert"
        run["iterationen"] = done
        run["sek_je_iteration"] = round(sum(it_times) / len(it_times), 2) if it_times else None
    run["ende"] = dt.datetime.now(dt.timezone.utc).isoformat()
    run["sekunden"] = round(time.time() - t0, 1)
    run["grund"] = end_reason
    store.atomic_json(OUT, "opt_state.json", S)
    write_report(S)
    print(f"Ende: {end_reason}. Iterationen in diesem Lauf: {run.get('iterationen', 0)}, Dauer {run['sekunden']} s", flush=True)
    return 0


# ---------------- Bericht ----------------

def _pct(x):
    return f"{x:+.2%}" if isinstance(x, (int, float)) else "-"


def write_report(S):
    rows = store.read_jsonl(OUT, "iterations.jsonl")
    champs = store.read_jsonl(OUT, "champions.jsonl")
    plan = json.load(open(os.path.join(OUT, "plan.json"))) if os.path.exists(os.path.join(OUT, "plan.json")) else None
    L = ["# Optimierung System v1: Bericht (Walk-Forward)", "",
         "> Nur Rückprüfung. Kein Handel, kein Echtgeld. `champion.json` ist ein Vorschlag; der Paper-Betrieb wird nie "
         "automatisch geändert.", "",
         f"- Status: **{S.get('status', '')}**",
         f"- Daten: {S['daten']['von']} bis {S['daten']['bis']} ({S['daten']['kerzen']} Kerzen, Version {S['datenversion']})",
         f"- Iterationen gesamt: {S['iter']}, Versuche gesamt (für die Mehrfachtest-Korrektur): {S['versuche']}"]
    if plan:
        L.append(f"- Walk-Forward: {len(plan['folds'])} Testfenster, Embargo {plan['embargo_bars']} Kerzen, "
                 f"Tresor {plan['tresor_von']} bis {plan['tresor_bis']} (Blicke: {S['tresor_blicke'].get(plan['tresor_von'], 0)}"
                 f" von {O.GATES['tresor_max_looks']})")
    L += ["", "## Champion", "", "```json", json.dumps(S["champion"], ensure_ascii=False), "```",
          f"- Status: {S['champion_status']} (seit Iteration {S['champion_seit']})",
          f"- Live 1:1 umsetzbar: {'ja' if O.live_faehig(S['champion']) else 'nein (Parameter, die der Live-Code nicht kennt)'}"]
    cb = S.get("champion_bewertung")
    if cb:
        o = cb["oos"]
        L += [f"- Testfenster gesamt: {o.get('trades', 0)} Trades, Summe {_pct(o.get('total_return'))}, Profitfaktor "
              f"{o.get('profit_factor', 0):.2f}, Max-Drawdown {_pct(o.get('max_drawdown'))}, Bewertung {cb['fit_oos']:.3f}",
              f"- Datenmenge (H1): {cb['h1']['detail']}" + ("" if cb["h1"]["ok"] else " → **nicht ausreichend bewertbar**"),
              "", "| Fold | Test-Trades | Test-Summe | Train-Trades | Train-Summe |", "|---|---|---|---|---|"]
        for f in cb["folds"]:
            L.append(f"| {f['nr']} | {f['test_trades']} | {_pct(f['test_summe'])} | {f['train_trades']} | {_pct(f['train_summe'])} |")
        L += ["", "Long/Short (Anteil im System | getrennt gerechnet):", ""]
        for sd in ("long", "short"):
            a, b = cb["seiten"][sd]["anteil_im_system"], cb["seiten_getrennt"][sd]
            L.append(f"- {sd}: {a.get('trades', 0)} Trades, Erwartung {_pct(a.get('expectancy'))} | getrennt: "
                     f"{b.get('trades', 0)} Trades, Summe {_pct(b.get('total_return'))}")
        L += ["", "Marktphasen (Testfenster):", ""] + [f"- {k}: {v['n']} Trades, Summe {_pct(v['summe'])}" for k, v in cb["phasen"].items()]
    L += ["", "## Champion-Wechsel", ""]
    L += [f"- Iteration {c['iteration']}: {json.dumps(c['params'], ensure_ascii=False)} → {c['status']}" for c in champs] or ["- keiner"]
    fails = {}
    for r in rows:
        fails[r["gescheitert_an"] or "bestanden"] = fails.get(r["gescheitert_an"] or "bestanden", 0) + 1
    L += ["", "## Wo Versuche scheitern", ""] + [f"- {k}: {v}" for k, v in sorted(fails.items(), key=lambda kv: -kv[1])]
    L += ["", "## Läufe (Laufzeit und Budget)", "", "| Start | Kerzen | Iterationen | s/Iteration | Dauer s | Ende |", "|---|---|---|---|---|---|"]
    for r in S["laeufe"]:
        L.append(f"| {r['start'][:16]} | {r['kerzen']} | {r.get('iterationen', '-')} | {r.get('sek_je_iteration', '-')} | "
                 f"{r.get('sekunden', '-')} | {r.get('grund', 'läuft/abgebrochen')} |")
    L += ["", "## Alle Versuche (auch verworfene)", "", "| # | Änderung | Entscheidung | Status | gescheitert an | Test-Bewertung | Champion |",
          "|---|---|---|---|---|---|---|"]
    for r in rows:
        L.append(f"| {r['iteration']} | `{json.dumps(r['aenderung'], ensure_ascii=False)}` | {r['entscheidung']} | {r['status']} | "
                 f"{r['gescheitert_an'] or '-'} | {r['kandidat_bewertung']['fit_oos']:.3f} | {r['champion_bewertung']['fit_oos']:.3f} |")
    L += ["", "Details je Versuch (alle Hürden, Folds, Phasen, Long/Short): `iterations.jsonl`."]
    store.atomic_text(OUT, "REPORT.md", "\n".join(L) + "\n")


if __name__ == "__main__":
    sys.exit(main())
