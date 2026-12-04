"""Ablauf der Optimierung mit künstlichen Daten: Fortsetzung, Budget, Stopp, Sicherheitsgrenzen, Champion-Wechsel."""

import json
import os

import numpy as np
import pandas as pd
import pytest

import run_optimize as R
from config import CONFIG
from core import opt_store as store
from core import optimizer as O

SMALL_WF = {"warmup_bars": 30 * 96, "train_days": 60, "test_days": 20, "tresor_days": 40, "embargo_bars": 960}


def _trend_csv(path, days=330, seed=3):
    n = days * 96
    rng = np.random.default_rng(seed)
    drift = np.repeat(rng.choice([-1, 1], size=n // (96 * 6) + 1) * 0.00045, 96 * 6)[:n]
    c = 30000 * np.exp(np.cumsum(drift + rng.normal(0, 0.0022, n)))
    o = np.r_[c[0], c[:-1]]
    w = np.abs(rng.normal(0, 0.001, n))
    idx = pd.date_range("2021-01-01", periods=n, freq="15min", tz="UTC")
    pd.DataFrame({"open": o, "high": np.maximum(o, c) * (1 + w), "low": np.minimum(o, c) * (1 - w), "close": c,
                  "volume": rng.uniform(1, 50, n)}, index=idx).to_csv(path)
    return str(path)


@pytest.fixture(scope="module")
def candles(tmp_path_factory):
    return _trend_csv(tmp_path_factory.mktemp("daten") / "kerzen.csv")


@pytest.fixture
def run(monkeypatch, tmp_path, candles):
    monkeypatch.setenv("CANDLES_FILE", candles)
    monkeypatch.setattr(R, "WF", dict(SMALL_WF))
    monkeypatch.setattr(R, "SAVE_CMD", "")

    def go(out="out", max_iter=10, force=False):
        monkeypatch.setattr(R, "OUT", str(tmp_path / out))
        monkeypatch.setattr(R, "MAX_ITER", max_iter)
        monkeypatch.setattr(R, "FORCE", force)
        R._stop["flag"] = False
        assert R.main() == 0
        return str(tmp_path / out)
    return go


def _rows(out):
    return [{k: v for k, v in r.items() if k != "zeit"} for r in store.read_jsonl(out, "iterations.jsonl")]


def test_fortsetzung_exakt(run):
    a = run("a", max_iter=12)
    b = run("b", max_iter=5)
    run("b", max_iter=7, force=True)
    assert len(_rows(a)) == 12 and _rows(a) == _rows(b)
    sa, sb = store.load_state(a), store.load_state(b)
    for k in ("champion", "versuche", "tried", "queue", "near", "trial_srs_diff", "iter"):
        assert sa[k] == sb[k], k


def test_abbruch_zwischen_protokoll_und_spielstand(run):
    out = run("c", max_iter=4)
    ref = _rows(run("d", max_iter=6))
    # Abbruch simulieren: Protokollzeile einer nicht gespeicherten Iteration + halbe Zeile
    with open(os.path.join(out, "iterations.jsonl"), "a") as f:
        f.write(json.dumps({"iteration": 5, "kaputt": True}) + "\n" + '{"iteration": 6, "halb')
    run("c", max_iter=2, force=True)
    assert _rows(out) == ref
    assert any(e["art"] == "fortsetzung_abgleich" for e in store.read_jsonl(out, "ereignisse.jsonl"))


def test_budget_sperrt_zweiten_lauf(run):
    out = run("e", max_iter=2)
    run("e", max_iter=2)                                   # ohne FORCE: kein Lauf
    st = store.load_state(out)
    assert st["iter"] == 2 and len(st["laeufe"]) == 1
    ev = store.read_jsonl(out, "ereignisse.jsonl")
    assert ev[-1]["art"] == "budget" and not ev[-1]["erlaubt"]


def test_stopp_datei(run, tmp_path):
    out = run("f", max_iter=2)
    open(os.path.join(out, "STOP"), "w").close()
    run("f", max_iter=5, force=True)
    assert store.load_state(out)["iter"] == 2
    os.remove(os.path.join(out, "STOP"))
    run("f", max_iter=3, force=True)
    assert store.load_state(out)["iter"] == 5


def test_zu_wenig_daten_nicht_bewertbar(run, monkeypatch):
    monkeypatch.setattr(R, "WF", dict(SMALL_WF, train_days=200))
    out = run("g", max_iter=5)
    st = store.load_state(out)
    assert st["iter"] == 0 and "nicht ausreichend bewertbar" in st["status"]


def test_alter_stand_wird_archiviert(run, tmp_path):
    out = tmp_path / "h"
    out.mkdir()
    (out / "opt_state.json").write_text(json.dumps({"iter": 100, "best_params": {"sides": "short"}}))
    (out / "REPORT.md").write_text("Lauf 1")
    run("h", max_iter=1)
    assert (out / "archiv" / "lauf1" / "opt_state.json").exists()
    assert json.loads((out / "archiv" / "lauf1" / "opt_state.json").read_text())["best_params"] == {"sides": "short"}
    st = store.load_state(str(out))
    assert st["schema"] == store.SCHEMA and st["champion"] == O.START_PARAMS     # Live-Konfiguration, nicht "nur Short"


def test_erster_champion_ist_live_konfiguration():
    from core.system_live import DEFAULT_PARAMS
    for k, v in DEFAULT_PARAMS.items():
        assert O.START_PARAMS[k] == v
    assert O.live_faehig(O.START_PARAMS)
    assert not O.live_faehig(dict(O.START_PARAMS, sides="short"))


def test_ganzer_weg_bis_champion_wechsel_mit_gelockerten_huerden(run, monkeypatch):
    """Nur im Test gelockert, damit der Erfolgsweg (H1-H8, Tresor, Champion-Protokoll) einmal durchlaufen wird."""
    for k, v in {"min_oos_trades": 5, "min_fold_trades": 0, "tol_fitness": -1e9, "fold_win_share": 0.0,
                 "regime_tol": 1e9, "p_boot": 1.01, "dsr_min": -1.0, "tresor_min_trades": 1, "tresor_p": 1.0}.items():
        monkeypatch.setitem(O.GATES, k, v)
    monkeypatch.setattr(O, "h3_costs", lambda E, a, b, g=None: O.gate("H3 Kosten und Verzögerung", True, "im Test aus"))
    monkeypatch.setattr(O, "h5_sides", lambda ev, p, g=None: (O.gate("H5 Long/Short getrennt", True, "im Test aus"), []))
    out = run("i", max_iter=6)
    champs = store.read_jsonl(out, "champions.jsonl")
    assert champs, "kein Champion-Wechsel"
    rows = store.read_jsonl(out, "iterations.jsonl")
    first = next(r for r in rows if r["entscheidung"] == "neuer Champion")
    assert [g["huerde"][:2] for g in first["huerden"]] == ["H1", "H2", "H5", "H4", "H3", "H6", "H7", "H8"]
    st = store.load_state(out)
    assert sum(st["tresor_blicke"].values()) >= 1
    ch = json.load(open(os.path.join(out, "champion.json")))
    assert ch["params"] == st["champion"] and "VORSCHLAG" in ch["hinweis"]


def test_tresor_hoechstens_dreimal(run, monkeypatch):
    for k, v in {"min_oos_trades": 5, "min_fold_trades": 0, "tol_fitness": -1e9, "fold_win_share": 0.0,
                 "regime_tol": 1e9, "p_boot": 1.01, "dsr_min": -1.0, "tresor_min_trades": 10 ** 6}.items():
        monkeypatch.setitem(O.GATES, k, v)                 # Tresor nie bewertbar -> jeder Kandidat schaut hinein
    monkeypatch.setattr(O, "h3_costs", lambda E, a, b, g=None: O.gate("H3", True, ""))
    monkeypatch.setattr(O, "h5_sides", lambda ev, p, g=None: (O.gate("H5", True, ""), []))
    monkeypatch.setattr(O, "h7_plateau", lambda E, c, ch, ev: O.gate("H7", True, ""))
    monkeypatch.setattr(O, "h2_champion", lambda ev, ch, g=None: O.gate("H2", True, ""))
    out = run("j", max_iter=6)
    st = store.load_state(out)
    assert max(st["tresor_blicke"].values()) == 3
    rows = store.read_jsonl(out, "iterations.jsonl")
    assert any("verbraucht" in r["huerden"][-1]["detail"] for r in rows)
    assert not store.read_jsonl(out, "champions.jsonl")


# ---------------- Sicherheit ----------------

def test_kein_lauf_bei_live_trading(monkeypatch, tmp_path):
    monkeypatch.setattr(R, "OUT", str(tmp_path / "x"))
    object.__setattr__(CONFIG, "LIVE_TRADING", True)
    try:
        with pytest.raises(SystemExit):
            R.main()
    finally:
        object.__setattr__(CONFIG, "LIVE_TRADING", False)
    assert not CONFIG.LIVE_TRADING and CONFIG.PAPER_TRADING


def test_ausgabe_nie_in_live_oder_paper_pfade(tmp_path):
    with pytest.raises(store.UnsafeOutput):
        store.assert_safe_out(store.REPO_ROOT)
    with pytest.raises(store.UnsafeOutput):
        store.assert_safe_out(os.path.join(store.REPO_ROOT, "paper"))
    with pytest.raises(store.UnsafeOutput):
        store.assert_safe_out(os.path.join(store.REPO_ROOT, "paper", "system"))
    for name in ("system_params.json", "state.json"):
        with pytest.raises(store.UnsafeOutput):
            store.atomic_json(str(tmp_path), name, {})
    store.assert_safe_out(os.path.join(store.REPO_ROOT, "results", "opt"))


def test_optimierung_beruehrt_live_code_nicht():
    """Die Optimierung importiert weder den Live-Lauf noch Konten oder Orderfunktionen (geprüft am Syntaxbaum)."""
    import ast
    root = store.REPO_ROOT
    forbidden_mods = {"core.system_live", "run_system", "core.system_account", "core.margin_account", "core.paper_account",
                      "core.short_account", "core.execution", "run_paper", "run_short", "run_leverage"}
    forbidden_calls = {"rebalance", "open_trade", "close_trade", "open_position", "close_position"}
    for f in ("run_optimize.py", "core/optimizer.py", "core/walkforward.py", "core/significance.py", "core/opt_store.py",
              "core/system_backtest.py"):
        tree = ast.parse(open(os.path.join(root, f), encoding="utf-8").read())
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                assert not {a.name for a in node.names} & forbidden_mods, (f, node.names)
            if isinstance(node, ast.ImportFrom):
                assert node.module not in forbidden_mods, (f, node.module)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                assert node.func.attr not in forbidden_calls, (f, node.func.attr)
    assert "system_params" not in open(os.path.join(root, "run_optimize.py"), encoding="utf-8").read()
    assert not os.path.exists(os.path.join(root, "system_params.json"))


def test_ausgaben_nur_erlaubte_dateien(run):
    out = run("k", max_iter=3)
    allowed = {"REPORT.md", "champion.json", "ereignisse.jsonl", "iterations.jsonl", "opt_state.json", "plan.json"}
    assert set(os.listdir(out)) <= allowed | {"champions.jsonl"}


def test_fehler_wird_im_stand_festgehalten(run, monkeypatch):
    def boom(*a, **k):
        raise AssertionError("Embargo verletzt (Test)")
    monkeypatch.setattr(R, "check_plan", boom)
    with pytest.raises(AssertionError):
        run("l", max_iter=2)
    out = R.OUT
    st = store.load_state(out)
    assert st["laeufe"][-1]["grund"].startswith("Fehler: AssertionError")
    assert store.read_jsonl(out, "ereignisse.jsonl")[-1]["art"] == "fehler"
