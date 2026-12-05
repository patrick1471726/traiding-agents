# Wie hoch soll der feste BTC-Anteil sein? Entscheidungsanalyse unter Unsicherheit (05.12.2026)

**Keine Marktdaten, kein Backtest.** Die Szenarien sind vorab angenommen. Code: `forschung/code/anteil_analyse.py`,
Tests `tests/test_anteil_analyse.py` (4). Rohdaten: `forschung/ergebnisse/anteil_analyse.json`.

## Kurzantwort

Weiß man nicht, wie hoch die künftige BTC-Rendite ist, und will einen Rückgang von 30 % in drei Jahren eher nicht
erleben, liegt der robuste Anteil bei **etwa 20 %**. Der Benchmark-Anteil von 23 % liegt knapp darüber und ist damit
vertretbar. Höhere Anteile lohnen sich nur, wenn man auf eine hohe künftige Rendite setzt **und** große Rückgänge
akzeptiert.

## Warum diese Frage

Bislang hat keine Timing-Strategie den festen Anteil belegt geschlagen (H-003, H-006, H-011, H-012). Damit ist die
**Höhe des Anteils** die wichtigste Stellgröße des Bots. Sie lässt sich nicht aus den verbrauchten BTC-Daten optimieren,
ohne neue Scheinergebnisse zu erzeugen. Deshalb wird sie hier als Entscheidung unter Unsicherheit behandelt.

## Annahmen

| Punkt | Annahme |
|---|---|
| Tagesrenditen | Student-t mit 4 Freiheitsgraden (dicke Ränder) |
| erwartete Überrendite μ p. a. | −10 %, 0 %, +10 %, +20 %, +40 % |
| Volatilität σ p. a. | 50 %, 65 %, 80 % |
| Rest des Kontos | Bargeld ohne Zins |
| Anpassung | täglich auf den Anteil f. Band und Kosten vernachlässigt; bei 5 Prozentpunkten Band sind sie klein |
| Zeitraum und Umfang | 3 Jahre, 4 000 Pfade je Szenario, Startwert 2026120531 |
| Auswahlregel | kleinstes größtes Bedauern im log-Wachstum über alle 15 Szenarien. Nebenbedingung: Im ungünstigsten Szenario mit μ ≥ 0 tritt ein Rückgang ≥ 30 % in 3 Jahren mit höchstens 50 % Wahrscheinlichkeit auf |

**Bedauern** heißt hier: wie viel Wachstum man in einem Szenario gegenüber dem dort besten Anteil verschenkt.

## Ergebnis

| Anteil | log-Wachstum p. a. (μ +20 %, σ 65 %) | P(Rückgang ≥ 30 % in 3 J.), μ 0 %, σ 80 % | 5-%-Quantil Endvermögen, μ 0 %, σ 80 % | größtes Bedauern |
|---|---|---|---|---|
| 10 % | +1,9 % | 2 % | 0,79 | 0,24 |
| **20 %** | +3,3 % | 40 % | 0,61 | 0,20 |
| 25 % | +3,9 % | 59 % | 0,53 | 0,19 |
| 45 % | +5,0 % | 96 % | 0,29 | **0,12** (Minimum ohne Nebenbedingung) |
| 100 % | −0,7 % | 100 % | 0,04 | 0,42 |

**Wie die Zahlen zu lesen sind:**
- Mit der Rückgangsgrenze sind nur Anteile bis 20 % zulässig. Die Regel wählt **20 %**.
- Ohne Rückgangsgrenze wählt sie 45 %. Dann liegt aber im ungünstigen Fall die Wahrscheinlichkeit eines Rückgangs
  ≥ 30 % bei 96 %.
- 100 % BTC ist nur im günstigsten Szenario (μ +40 %, σ 50 %) das beste Wachstum (+28 % p. a.). Selbst dort tritt ein
  Rückgang ≥ 30 % mit 98 % Wahrscheinlichkeit auf. Schon bei μ +20 % und σ 65 % ist das Wachstum negativ (−0,7 %):
  Zu hohe Anteile vernichten Wachstum.
- Theorie zum Vergleich: Kelly f* = μ/σ². Bei μ 20 % und σ 65 % sind das 47 %. Der halbe Kelly-Anteil (≈ 24 %) liegt
  nahe am Benchmark.

## Bedeutung für den Bot

1. **Der feste Anteil von 23 % ist unter Unsicherheit eine gut begründete Wahl**: etwa halber Kelly-Anteil bei
   moderaten Annahmen, knapp an der Rückgangsgrenze.
2. **Mehr als etwa 25–30 % lässt sich ohne Wissen über einen Renditevorteil nicht begründen.** Hebel erst recht nicht.
3. Das ist eine Folgerung aus Annahmen und **keine Validierung**. Ob BTC künftig eine positive Überrendite hat, misst
   H-009.
4. **Keine Änderung an Paper, Live oder Risikokonfiguration.** Die Analyse stützt den bestehenden Benchmark-Wert.
