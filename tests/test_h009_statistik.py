"""H-009: feste Prüfverfahren (Bootstrap, Monte-Carlo-Intervall, Holm mit Grenzkennzeichnung, PSR). Nur künstliche Zahlen."""

import math
import random

import numpy as np
import pytest

from core import significance as S
from forschung.code import h009_statistik as ST
from forschung.code import h009_zufall as Z
from forschung.code import tagesbewertung as T


def _x(seed, mu=0.001, n=300):
    return np.random.default_rng(seed).normal(mu, 0.03, n)


def test_festwerte_und_seeds():
    assert ST.ZIEHUNGEN == 9999 and ST.BLOCK == 20 and ST.BLOCK_F1 == 30 and ST.ALPHA == 0.05
    assert ST.MC_NIVEAU == 0.99 and ST.PSR_SCHWELLE == 0.95 and ST.MAX_UNGUELTIG_F1 == 499
    assert ST.SEEDS == {"V-2": 2026120502, "V-3a": 2026120503, "V-3c": 2026120504, "F1": 2026120510}
    assert len(set(ST.SEEDS.values()) | {Z.SEED}) == 5


def test_bloecke_regression_und_kreis():
    ix = ST.bloecke(50, 20, random.Random(ST.SEEDS["V-2"])).tolist()
    assert ix == [46, 47, 48, 49, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 45, 46, 47, 48, 49, 0, 1, 2, 3,
                  4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29]


def test_bootstrap_regression():
    x, y = _x(5), _x(6, 0.0005)
    a = ST.mittelwert_test(x, ST.SEEDS["V-2"], n=199)
    assert (a["treffer"], a["p"]) == (113, 0.57)
    b = ST.sharpe_diff_test(x, y, ST.SEEDS["V-3a"], n=199)
    assert (b["treffer"], b["p"]) == (148, 0.745)
    assert ST.mittelwert_test(x, ST.SEEDS["V-2"], n=199) == a          # wiederholbar


def test_p_wert_formel_und_zentrierung():
    """p = (Treffer + 1)/(n + 1); Treffer zählen m* − m̂ ≥ m̂ (Verteilung unter H0 um 0 verschoben)."""
    x = _x(1)
    t = ST.mittelwert_test(x, 11, n=99)
    rng = random.Random(11)
    m = [x[ST.bloecke(len(x), 20, rng)].mean() for _ in range(99)]
    assert t["treffer"] == sum((v - x.mean()) >= x.mean() for v in m)
    assert t["p"] == (t["treffer"] + 1) / 100


def test_sharpe_identisch_mit_tagesbewertung():
    x = _x(3)
    assert ST.sharpe(x) == T.sharpe(x)


def test_mc_intervall_clopper_pearson():
    lo, hi = ST.mc_intervall(0, 9999)
    assert lo == 0.0 and hi == pytest.approx(1 - 0.005 ** (1 / 9999), rel=1e-6)
    lo, hi = ST.mc_intervall(498, 9999)
    assert lo < 0.05 < hi and hi - lo == pytest.approx(2 * 2.576 * math.sqrt(0.0498 * 0.9502 / 9999), rel=0.05)
    lo, hi = ST.mc_intervall(9999, 9999)
    assert hi == 1.0


def test_v4_grenze_ist_498_treffer():
    """p < 0,05 bei 9 999 Simulationen: höchstens 498 Treffer, also p ≤ 0,0499. 499 Treffer ergeben p = 0,05."""
    assert ST.monte_carlo_p(1.0, [2.0] * 498 + [0.0] * 9501)["p"] == pytest.approx(0.0499)
    assert ST.einzel_mit_grenze({"p": 499 / 10000, "treffer": 498, "ziehungen": 9999})["bestanden"]
    assert not ST.einzel_mit_grenze({"p": 500 / 10000, "treffer": 499, "ziehungen": 9999})["bestanden"]


def test_groesse_unter_austauschbarkeit():
    """Ist A unter H0 austauschbar, ist P(p < 0,05) = 499/10 000 = 4,99 % (nicht „automatisch exakt 5 %“)."""
    m = 9999
    erlaubt = [t for t in range(m + 1) if (t + 1) / (m + 1) < 0.05]
    assert max(erlaubt) == 498 and len(erlaubt) / (m + 1) == pytest.approx(0.0499)


def test_grenznah_kennzeichnung():
    nah = ST.einzel_mit_grenze({"p": 499 / 10000, "treffer": 498, "ziehungen": 9999})
    fern = ST.einzel_mit_grenze({"p": 101 / 10000, "treffer": 100, "ziehungen": 9999})
    assert nah["grenznah"] and nah["bestanden"] and not fern["grenznah"]
    tests = [{"p": 0.0101, "treffer": 100, "ziehungen": 9999}, {"p": 0.0249, "treffer": 248, "ziehungen": 9999},
             {"p": 0.3, "treffer": 2999, "ziehungen": 9999}]
    h = ST.holm_mit_grenzen(tests)
    assert [x["p_holm"] for x in h] == pytest.approx([0.0303, 0.0498, 0.3])
    assert h[0]["bestanden"] and not h[0]["grenznah"]
    assert h[1]["bestanden"] and h[1]["grenznah"]             # 2 × 0,0249 liegt knapp unter 0,05
    assert not h[2]["bestanden"] and not h[2]["grenznah"]


def test_holm_entscheidet_nur_ueber_feste_p_werte():
    tests = [{"p": 0.016, "treffer": 159, "ziehungen": 9999}] * 3
    h = ST.holm_mit_grenzen(tests)
    assert all(x["bestanden"] == (x["p_holm"] < 0.05) for x in h)


def test_psr0_ist_dsr_mit_n_1():
    x = _x(5)
    assert ST.psr0(x) == S.dsr(x, 1, [0.1, 0.2, 0.3])["dsr"] == S.psr(x, 0.0)
    assert S.expected_max_sharpe(1, 0.04) == 0.0


def test_gruppen_diff_test_regel_und_ungueltige_ziehungen():
    rng = np.random.default_rng(2)
    r = rng.normal(0, 0.02, 400)
    z = np.zeros(400, bool)
    z[100:160] = True
    t = ST.gruppen_diff_test(r, z, ST.SEEDS["F1"], n=199)
    assert t["p"] == (t["treffer"] + 1) / 200 and t["ungueltig"] >= 0 and len(t["intervall90"]) == 2
    assert ST.gruppen_diff_test(r, z, ST.SEEDS["F1"], n=199) == t
    z2 = np.zeros(400, bool)
    z2[0] = True                                                    # fast nie in einer Ziehung → viele ungültig
    u = ST.gruppen_diff_test(r, z2, ST.SEEDS["F1"], n=199, max_ungueltig=10)
    assert u["p"] is None and u["ungueltig"] == 11


def test_niveau_mittelwert_test_unter_h0():
    """Grobe Kontrolle mit künstlichen Daten: Ablehnungsrate unter H0 (Mittel 0) nicht über 5 % + Zufallsrand."""
    ab = 0
    for s in range(200):
        x = np.random.default_rng(1000 + s).standard_t(4, 400) * 0.02
        ab += ST.mittelwert_test(x, s, n=99)["p"] < 0.05
    assert ab / 200 <= 0.05 + 3 * math.sqrt(0.05 * 0.95 / 200)
