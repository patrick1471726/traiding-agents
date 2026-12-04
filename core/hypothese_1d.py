"""Vorab festgelegte Hypothese H-1d (nur Rückprüfung): System v1, Long-only, ausschließlich Zeitebene 1d, Haltedauer 3 Tage.

Die Variante ist hier EINMAL festgeschrieben und wird nicht variiert. Sie ist bewusst NICHT in TW_VARIANTS/CHOICES des
Optimierers eingetragen, damit die automatische Suche sie nicht als Kandidaten aufnimmt.
Begründung und Prüfplan: docs/HYPOTHESE_1D.md. Kein Bezug zum Live- oder Paper-Betrieb."""

from core.decision_engine import AGENT_W
from core.optimizer import START_PARAMS, Evaluator, make_prep

TW_KEY = "T_nur_1d"
TW_NUR_1D = {"15m": 0.0, "1h": 0.0, "4h": 0.0, "1d": 1.0}
AW = dict(AGENT_W)                      # Live-Gewichte; auf 1d wirken Technik 0,40, Struktur 0,25, Flow 0,10

HYPOTHESE = dict(START_PARAMS, sides="long", tw=TW_KEY, atr_tf="4h", max_hold=3 * 96)
# geändert gegenüber dem Champion (Live-Konfiguration): sides, tw, atr_tf, max_hold. Alles andere unverändert.
AENDERUNG = {k: v for k, v in HYPOTHESE.items() if START_PARAMS.get(k) != v}


class HypEvaluator(Evaluator):
    """Wie Evaluator, kennt zusätzlich die Zeitebenen-Gewichtung 'nur 1d'."""

    def prep(self, params):
        if params.get("tw") != TW_KEY:
            return super().prep(params)
        key = (params.get("aw", "A_basis"), TW_KEY)
        if params.get("aw", "A_basis") != "A_basis":
            raise ValueError("Hypothese H-1d ist nur mit den Live-Agentengewichten definiert")
        if key not in self._preps:
            self._preps[key] = make_prep(self.ops, AW, TW_NUR_1D)
        return self._preps[key]
