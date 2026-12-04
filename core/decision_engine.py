"""Decision Engine: kombiniert die Meinungen aller Agenten über mehrere Zeiteinheiten zu EINER Entscheidung.
Standard ist KEIN TRADE. Doppelte Information wird nicht mehrfach gezählt (je Agent und Zeiteinheit eine Stimme)."""

from dataclasses import dataclass, field

AGENT_W = {"technical": 0.40, "structure": 0.25, "flow": 0.10, "sessions": 0.08, "sentiment": 0.07}
TF_W = {"1m": 0.0, "5m": 0.0, "15m": 0.20, "1h": 0.30, "4h": 0.25, "1d": 0.25}   # Grundlage der Rückprüfung (unverändert)
# Live-Gewichte mit allen sieben Zeiteinheiten. 30m: rückgeprüft (leichte, unsichere Verbesserung, siehe docs/OPTIMIERUNG_lauf1.md).
# 1m/5m: nur live, keine Historie zum Prüfen -> kleines Gewicht, unvalidiert.
TF_W_LIVE = {"1m": 0.03, "5m": 0.05, "15m": 0.12, "30m": 0.15, "1h": 0.22, "4h": 0.215, "1d": 0.215}
HIGHER = ("1h", "4h", "1d")


@dataclass
class Decision:
    direction: int = 0
    score: float = 0.0
    bias: float = 0.0
    conflict: float = 0.0
    regime: str = ""
    reasons: list = field(default_factory=list)
    no_trade: str = ""


def combine(opinions, threshold=0.25, max_conflict=0.5, agent_w=None, tf_w=None, reliability=None):
    """opinions: Liste (zeiteinheit, AgentOpinion). reliability: optional {agent: 0..1} aus der Trefferquote."""
    aw, tw = agent_w or AGENT_W, tf_w or TF_W
    rel = reliability or {}
    num = den = 0.0
    bnum = bden = 0.0
    pos = neg = 0.0
    regime, reasons = "", []
    for tf, op in opinions:
        w = aw.get(op.agent, 0.0) * tw.get(tf, 0.0) * rel.get(op.agent, 1.0)
        if w <= 0:
            continue
        num += w * op.value
        den += w
        if tf in HIGHER:
            bnum += w * op.value
            bden += w
        if op.value > 0.02:
            pos += w
        elif op.value < -0.02:
            neg += w
        if op.agent == "technical" and tf == "1h":
            regime = op.regime
        if abs(op.value) > 0.15:
            reasons.append(f"{tf} {op.agent}: {op.direction:+d} ({op.value:+.2f}) " + "; ".join(op.reasons[:2]))
    if den <= 0:
        return Decision(no_trade="keine Daten", regime=regime)
    score, bias = num / den, (bnum / bden if bden else 0.0)
    conflict = min(pos, neg) / max(pos + neg, 1e-9)
    d = Decision(score=score, bias=bias, conflict=conflict, regime=regime, reasons=reasons)
    if abs(score) < threshold:
        d.no_trade = f"Signal zu schwach ({score:+.2f}, nötig ±{threshold:.2f})"
    elif conflict > max_conflict:
        d.no_trade = f"Agenten widersprechen sich (Konflikt {conflict:.2f})"
    elif bias * score < 0 and abs(bias) >= 0.1:
        d.no_trade = f"gegen den übergeordneten Trend (Bias {bias:+.2f})"
    else:
        d.direction = 1 if score > 0 else -1
    return d
