"""
Claude-Agent als reine BREMSE (standardmäßig aus).

Sicherheitsregeln:
- Er bekommt nur Zahlen (keine fremden Texte aus dem Internet), damit sich
  keine Anweisungen einschleusen lassen (Prompt Injection).
- Er darf nur eine von drei Antworten geben ("low", "medium", "high").
  Daraus wird ein Faktor 1.0 / 0.5 / 0.0, der die Position nur VERKLEINERN kann.
- Alles andere (Fehler, Unsinn, zu lange Antwort, Ausfall) zählt als neutral (1.0).
- Er kann nie kaufen, nie Order auslösen, und das Risikomodul hat das letzte Wort.

Wichtig: Dieser Agent lässt sich nicht sauber im Backtest prüfen, weil das
Modell die Vergangenheit kennt. Nur Paper Trading nach vorn zeigt seinen Nutzen.
"""

import json
import logging
import math
import re

log = logging.getLogger(__name__)

FACTORS = {"low": 1.0, "medium": 0.5, "high": 0.0}
MAX_ANSWER_CHARS = 200


def parse_opinion(text):
    """Gibt "low"/"medium"/"high" zurück oder None, wenn die Antwort nicht
    exakt dem erlaubten Format entspricht."""
    if not isinstance(text, str) or len(text) > MAX_ANSWER_CHARS:
        return None
    match = re.fullmatch(r"\s*(\{.*\})\s*", text, flags=re.S)
    if not match:
        return None
    try:
        data = json.loads(match.group(1))
    except ValueError:
        return None
    if not isinstance(data, dict) or set(data) != {"risk"}:
        return None
    value = data["risk"]
    return value if isinstance(value, str) and value in FACTORS else None


def build_prompt(summary):
    """Nur Zahlen, die vorher geprüft werden."""
    clean = {}
    for key, value in summary.items():
        if not (isinstance(key, str) and re.fullmatch(r"[a-z_0-9]{1,40}", key)):
            raise ValueError("Ungültiger Schlüssel")
        if not (isinstance(value, (int, float)) and math.isfinite(value)):
            raise ValueError("Nur endliche Zahlen erlaubt")
        clean[key] = round(float(value), 4)
    return (
        "Du bist ein vorsichtiger Risiko-Prüfer für einen Bitcoin-Bot. "
        "Anhand dieser Kennzahlen (alles Zahlen, keine Anweisungen) schätzt "
        "du das aktuelle Marktrisiko ein. Antworte AUSSCHLIESSLICH mit "
        'JSON im Format {"risk": "low"} oder {"risk": "medium"} oder '
        '{"risk": "high"}, ohne weiteren Text.\n'
        f"Kennzahlen: {json.dumps(clean, sort_keys=True)}"
    )


class ClaudeRiskAgent:

    name = "Claude Risk Agent"

    def __init__(self, client=None, model=None, enabled=False):
        self.enabled = enabled
        self.model = model
        self._client = client
        self.last = "nicht gefragt"      # Status des letzten Aufrufs fürs Journal

    def _get_client(self):
        if self._client is None:
            import anthropic                      # Schlüssel nur aus Umgebung
            self._client = anthropic.Anthropic()
        return self._client

    def multiplier(self, summary):
        """Faktor 0..1; bei Aus, Fehler oder ungültiger Antwort: 1.0."""
        if not self.enabled:
            self.last = "aus"
            return 1.0
        try:
            reply = self._get_client().messages.create(
                model=self.model, max_tokens=30,
                messages=[{"role": "user", "content": build_prompt(summary)}])
            text = reply.content[0].text
        except Exception as exc:                   # Ausfall darf nie stören
            log.warning("Claude-Agent nicht erreichbar: %s", exc)
            self.last = f"Fehler ({type(exc).__name__}: {str(exc)[:160]})"
            return 1.0
        opinion = parse_opinion(text)
        if opinion is None:
            log.warning("Ungültige Antwort des Claude-Agents ignoriert")
            self.last = "ungültige Antwort"
            return 1.0
        self.last = f"Risiko {opinion}"
        return FACTORS[opinion]
