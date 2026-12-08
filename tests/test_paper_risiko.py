"""Risikoprüfung Paper-Konten: nur künstliche Zahlen."""

import pandas as pd

from forschung.code import paper_risiko as R


def test_kennzahlen_und_warnungen():
    df = pd.DataFrame({"t": range(4), "p": [100, 110, 120, 120], "k": [300, 330, 280, 270]})
    r = R.pruefe(df, "t", "p", "k")
    assert r["rendite"] == -0.1 and r["btc"] == 0.2 and r["fest_23"] == round(0.23 * 0.2, 4)
    assert r["rueckgang_vom_hoch"] == round(1 - 270 / 330, 4) == r["max_rueckgang"]
    assert len(r["warnungen"]) == 3


def test_keine_warnung_bei_ruhigem_konto():
    df = pd.DataFrame({"t": range(3), "p": [100, 99, 101], "k": [300, 301, 302]})
    assert R.pruefe(df, "t", "p", "k")["warnungen"] == []
