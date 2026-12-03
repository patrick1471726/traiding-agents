import numpy as np
import pandas as pd

from core.optimizer import START_PARAMS, accept, candidates, make_prep, prepare_ops
from core.system_backtest import prepare, simulate


def _df(n=96 * 40, seed=1):
    rng = np.random.default_rng(seed)
    c = 30000 * np.exp(np.cumsum(rng.normal(0, 0.002, n)))
    idx = pd.date_range("2025-01-01", periods=n, freq="15min", tz="UTC")
    return pd.DataFrame({"open": np.r_[c[0], c[:-1]], "high": c * 1.002, "low": c * 0.998, "close": c,
                         "volume": rng.uniform(1, 5, n)}, index=idx)


def test_schnelle_gewichtung_gleich_wie_combine():
    df = _df()
    a, b = make_prep(prepare_ops(df)), prepare(df)
    for k in ("score", "bias", "conflict"):
        assert np.abs(a[k] - b[k]).max() < 1e-12


def test_filter_parameter_wirken():
    df = _df()
    p = make_prep(prepare_ops(df))
    base, _ = simulate(p, 3000, len(df), dict(START_PARAMS))
    nur_long, _ = simulate(p, 3000, len(df), dict(START_PARAMS, sides="long"))
    assert all(t["seite"] == 1 for t in nur_long) and len(nur_long) <= len(base)
    nie, _ = simulate(p, 3000, len(df), dict(START_PARAMS, skip_hours=list(range(24))))
    assert nie == []


def test_auswahl_und_kandidaten():
    best = {"f_train": 1.0, "f_val": 1.0, "val": {"max_drawdown": -0.05}, "phasen_pos": 3}
    gut = {"f_train": 1.0, "f_val": 1.5, "val": {"max_drawdown": -0.05}, "phasen_pos": 3}
    assert accept(gut, best)[0]
    assert not accept(dict(gut, f_train=0.5), best)[0]            # Training schlechter
    assert not accept(dict(gut, f_val=1.05), best)[0]             # Verbesserung zu klein
    assert not accept(dict(gut, phasen_pos=2), best)[0]           # Marktphasen verloren
    assert not accept(dict(gut, val={"max_drawdown": -0.3}), best)[0]
    c = candidates(START_PARAMS, {("sides", "'long'")}, hints=("sides",))
    assert ("sides", "long") not in c and ("sides", "short") in c and c[0][0] == "sides"


# ---------------- Hürden der Walk-Forward-Optimierung ----------------

from core import optimizer as O  # noqa: E402


def _ev(fit_oos=1.0, fit_is=1.0, folds=(0.01, 0.01, 0.01, 0.01, 0.01), n=80, long_e=0.001, short_e=0.001, phasen=None):
    return {"fit_oos": fit_oos, "fit_is": fit_is, "oos": {"trades": n},
            "folds": [{"nr": i + 1, "test_trades": n // len(folds), "test_summe": s} for i, s in enumerate(folds)],
            "seiten": {"long": {"anteil_im_system": {"trades": 40, "expectancy": long_e}},
                       "short": {"anteil_im_system": {"trades": 40, "expectancy": short_e}}},
            "phasen": phasen or {}}


def test_h1_zu_wenig_daten_ist_nicht_bewertbar():
    g = O.h1_data(_ev(n=30))
    assert not g["ok"] and g["status"] == "nicht ausreichend bewertbar"
    assert O.h1_data(_ev(n=80))["ok"]


def test_h2_braucht_training_test_und_mehrheit_der_folds():
    ch = _ev(fit_oos=1.0, fit_is=1.0, folds=(0.0,) * 5)
    assert O.h2_champion(_ev(fit_oos=1.5, fit_is=1.2, folds=(0.01,) * 5), ch)["ok"]
    assert not O.h2_champion(_ev(fit_oos=1.5, fit_is=0.9, folds=(0.01,) * 5), ch)["ok"]          # Training schlechter
    assert not O.h2_champion(_ev(fit_oos=1.05, fit_is=1.2, folds=(0.01,) * 5), ch)["ok"]         # zu knapp
    assert not O.h2_champion(_ev(fit_oos=1.5, fit_is=1.2, folds=(0.05, 0.05, -0.01, -0.01, -0.01)), ch)["ok"]  # nur 2/5 Folds


def test_h4_phase_deutlich_schlechter():
    ch = _ev(phasen={"auf/hoch": {"n": 20, "summe": 0.05}})
    assert O.h4_phases(_ev(phasen={"auf/hoch": {"n": 20, "summe": 0.04}}), ch)["ok"]
    assert not O.h4_phases(_ev(phasen={"auf/hoch": {"n": 20, "summe": 0.0}}), ch)["ok"]


def test_h5_negative_seite_faellt_durch_und_wird_benannt():
    g, bad = O.h5_sides(_ev(short_e=-0.001), START_PARAMS)
    assert not g["ok"] and bad == ["short"]
    g, bad = O.h5_sides(_ev(short_e=-0.001), dict(START_PARAMS, sides="long"))
    assert g["ok"] and bad == []


def test_nachbarn_nur_fuer_zahlen():
    nb = O.neighbours(START_PARAMS, {"rr": 3.5})
    assert sorted(p["rr"] for p in nb) == [4.0]                # 3.0 ist der Champion selbst
    assert O.neighbours(START_PARAMS, {"sides": "long"}) == []
