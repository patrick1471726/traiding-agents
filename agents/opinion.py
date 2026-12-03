"""Einheitliche Meinung eines Agenten (Richtung, Stärke, Unsicherheit, Begründung) und die vier Analyse-Agenten.
Alle Agenten sind deterministisch und arbeiten auf Kennzahl-Zeilen aus core.ta."""

from dataclasses import dataclass, field

import numpy as np


@dataclass
class AgentOpinion:
    agent: str
    direction: int            # +1 Long, -1 Short, 0 keine Meinung
    strength: float           # 0..1
    uncertainty: float        # 0..1 (1 = sehr unsicher)
    regime: str = ""
    reasons: list = field(default_factory=list)
    data: dict = field(default_factory=dict)

    @property
    def value(self):
        """Signal -1..+1, gewichtet mit Stärke und Verlässlichkeit."""
        return self.direction * self.strength * (1.0 - self.uncertainty)


def _dir(score, dead=0.15):
    return 0 if abs(score) < dead else (1 if score > 0 else -1)


def ta_opinion(row):
    if row is None or any(np.isnan(row.get(k, np.nan)) for k in ("ema50", "rsi", "adx", "macd_hist", "atr")):
        return AgentOpinion("technical", 0, 0.0, 1.0, "unbekannt", ["zu wenig Daten"])
    adx = float(row["adx"])
    regime = "Trend" if adx >= 25 else "Seitwärts" if adx < 20 else "Übergang"
    t = (float(row["ema9"] > row["ema20"]) + float(row["ema20"] > row["ema50"])) - 1.0
    mom = float(np.tanh(2 * row["macd_hist"] / max(row["atr"], 1e-9)))
    rsi_s = (float(row["rsi"]) - 50) / 50
    if row["rsi"] > 75 or row["rsi"] < 25:
        rsi_s *= -0.5                                    # überdehnt: eher Umkehrgefahr
    vw = 1.0 if row.get("vwap_dev", 0) > 0 else -1.0
    bb = float(row["bb_pos"]) if not np.isnan(row["bb_pos"]) else 0.0
    if regime == "Trend":
        score = 0.4 * t + 0.3 * mom + 0.2 * rsi_s + 0.1 * vw
        unc = 1.0 - min(1.0, adx / 40)
        why = [f"Trend (ADX {adx:.0f})", f"EMA-Stapel {t:+.0f}", f"MACD {mom:+.2f}", f"RSI {row['rsi']:.0f}"]
    else:
        score = 0.5 * (-bb / 1.5) + 0.3 * (-(float(row["stoch_rsi"]) - 50) / 50) + 0.2 * mom
        unc = 0.45 if regime == "Seitwärts" else 0.6
        why = [f"{regime} (ADX {adx:.0f})", f"Bollinger {bb:+.2f}", f"StochRSI {row['stoch_rsi']:.0f}"]
    return AgentOpinion("technical", _dir(score), min(1.0, abs(score)), unc, regime, why,
                        {"adx": adx, "rsi": float(row["rsi"]), "atr_pct": float(row["atr_pct"])})


def structure_opinion(row):
    if row is None:
        return AgentOpinion("structure", 0, 0.0, 1.0, "unbekannt", ["keine Daten"])
    struct, choch, sweep, fvg = (float(row.get(k, 0) or 0) for k in ("struct", "choch", "sweep", "fvg"))
    w = 0.25 if choch else 0.5
    score = w * struct + 0.25 * sweep + 0.25 * fvg
    why = [f"Struktur {'aufwärts' if struct > 0 else 'abwärts' if struct < 0 else 'offen'} (BOS)"]
    if choch:
        why.append("CHoCH: Strukturwechsel in den letzten 10 Kerzen")
    if sweep:
        why.append("Liquidity Sweep " + ("nach unten (bullisch)" if sweep > 0 else "nach oben (bärisch)"))
    if fvg:
        why.append("Fair Value Gap " + ("bullisch" if fvg > 0 else "bärisch"))
    return AgentOpinion("structure", _dir(score, 0.2), min(1.0, abs(score)), 0.5 if choch else 0.4,
                        "Umbruch" if choch else "Struktur", why)


def flow_opinion(row):
    if row is None:
        return AgentOpinion("flow", 0, 0.0, 1.0, "unbekannt", ["keine Daten"])
    z, p = float(row.get("vol_z", 0)), float(row.get("pressure", 0))
    if z < 1.0:
        return AgentOpinion("flow", 0, 0.0, 0.8, "ruhig", [f"kein Volumen-Ausschlag (z {z:.1f})"])
    strength = min(1.0, abs(p) * min(z, 4) / 3)
    return AgentOpinion("flow", _dir(p, 0.1), strength, 0.5, "Volumenschub",
                        [f"Volumen z {z:.1f}", f"Kauf-/Verkaufsdruck {p:+.2f}",
                         "Funding/Open Interest/Liquidationen: keine Datenquelle"])


NEG = ("hack", "ban", "crash", "plunge", "tumble", "slide", "lawsuit", "sell-off", "selloff", "liquidat", "fraud")
POS = ("etf inflow", "approval", "approves", "surge", "rally", "adoption", "record high", "rebound")
SPEC = ("could", "may ", "might", "fears", "worries", "rumor", "rumour", "forecast", "predict", "traders")


def sentiment_opinion(fear_greed=None, headlines=()):
    """Fear-and-Greed als schwacher Gegenindikator an den Extremen, Schlagzeilen nach Schlüsselwörtern;
    spekulative Formulierungen zählen weniger. Bewusst klein gewichtet (nicht rückprüfbar)."""
    score, why, unc = 0.0, [], 0.7
    if fear_greed is not None:
        fg = float(fear_greed)
        if fg <= 20:
            score += 0.3; why.append(f"Fear & Greed {fg:.0f}: extreme Angst (Gegenindikator leicht bullisch)")
        elif fg >= 80:
            score -= 0.3; why.append(f"Fear & Greed {fg:.0f}: extreme Gier (Gegenindikator leicht bärisch)")
        else:
            why.append(f"Fear & Greed {fg:.0f}: neutral")
        unc = 0.6
    pos = neg = 0.0
    for h in headlines or ():
        t = h.lower()
        w = 0.5 if any(s in t for s in SPEC) else 1.0
        neg += w * any(k in t for k in NEG)
        pos += w * any(k in t for k in POS)
    if headlines:
        news = float(np.tanh((pos - neg) / 3))
        score += 0.4 * news
        why.append(f"Schlagzeilen: {pos:.1f} positiv, {neg:.1f} negativ (Spekulatives halb gewichtet)")
    if fear_greed is None and not headlines:
        return AgentOpinion("sentiment", 0, 0.0, 1.0, "unbekannt", ["keine Stimmungsdaten"])
    return AgentOpinion("sentiment", _dir(score, 0.1), min(0.5, abs(score)), unc, "", why)
