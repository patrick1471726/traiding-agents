# H-006 Stufe A: verbindliche Spezifikation (vor dem Start festgelegt)

Stand 04.12.2026. Grundlage: Prüfplan `H-006_volatilitaetssteuerung.md` und die Freigabe vom 04.12.2026 (nur Stufe A).
Diese Festlegung wird **nicht** nachträglich geändert oder optimiert. Code: `forschung/code/h006_stufe_a.py`.

## 1. Volatilität und Positionsgröße

| Größe | Festlegung |
|---|---|
| Tagesrendite | r(t) = Schluss(t) ÷ Schluss(t−1) − 1 |
| Historische Volatilität | σ(t) = Standardabweichung (Stichprobe, n−1) der letzten **20** Tagesrenditen r(t−19) bis r(t) × √365 (`agents/volatility_agent.realized_vol`) |
| Zielvolatilität | **0,50** (50 % pro Jahr) |
| Volatilitätsfaktor | v(t) = min(1; 0,50 ÷ σ(t)). Ist σ nicht positiv oder fehlt, gilt v = 0 |
| Bremse (wie Strategie A) | b(t) = 0,5 für 5 Tage, wenn Schluss(t) ÷ Schluss(t−1) − 1 ≤ −10 % oder Schluss(t) ÷ Schluss(t−3) − 1 ≤ −15 %, sonst 1 |
| Gewünschter Anteil | w(t) = v(t) × b(t), zwischen 0 und 1. **Kein Trendfilter** |
| BTC-Positionsgröße (Ziel) | Ziel = w × 0,50 (Höchstanteil), also **mindestens 0 % und höchstens 50 %** des Kontos. Ohne Bremse gilt: bei σ ≤ 0,50 Ziel = 50 %, bei σ > 0,50 Ziel = 0,25 ÷ σ (σ als Dezimalzahl). Beispiel: σ = 0,80 ergibt 31,25 % des Kontos; mit aktiver Bremse die Hälfte |
| Begrenzungen auf dem Weg zum Ziel | Kauf je Tag höchstens +5 Prozentpunkte, Verkauf je Tag höchstens −5 Prozentpunkte. Kein Handel, wenn die Änderung unter 5 Prozentpunkten (Band) oder unter 5 Geldeinheiten liegt. Keine Käufe an einem Tag nach ≥ 2 % Kontoverlust zum Vortag |
| **Notbremse** | **für H-006 deaktiviert** (Risiko-Agent mit `max_drawdown = 1,0`, löst nur bei Totalverlust aus). Gilt nur für diese Forschungsvariante. Live, Paper und `config.py` bleiben unverändert |
| Startkapital und Kosten | 300; Gebühr 0,25 % und Slippage 0,05 % je Order (`PaperAccount`). Nur Long, keine Leihe |

## 2. Ausführungszeitpunkt

- Entscheidung für Tag t nur aus Kerzen bis einschließlich t−1 (Schluss des Vortags).
- Order zur **Eröffnung von Tag t**, Bewertung des Kontos zum Schluss von Tag t.
- Erster Prüftag wie bei H-003: Kerze Nr. 251 (Index 250), also **24.04.2012**. Die Volatilität bräuchte nur
  21 Tage. Der längere Vorlauf hält den Prüfzeitraum gleich mit H-003 und Strategie A.
- Letzter Tag: 03.12.2026.

## 3. Benchmark (c): fester BTC-Anteil 23 % (unveränderlich)

- Konto mit 300 Startkapital und denselben Kosten (0,25 % Gebühr, 0,05 % Slippage je Order).
- Zur Eröffnung des ersten Prüftags (24.04.2012): Kauf auf genau **23 %** des Kontos.
- An jedem folgenden Tag wird zur Eröffnung der BTC-Anteil zum Eröffnungskurs berechnet. **Weicht er um mehr als 5
  Prozentpunkte von 23 % ab** (unter 18 % oder über 28 %), wird zur Eröffnung genau auf 23 % zurückgeführt. Sonst
  passiert nichts.
- Keine Schrittgrenzen, keine Notbremse, kein Timing.
- Code: `h003_stufe_a.constant_account(df, start, 0.23, band=0.05)`. Die Konstanten `FESTER_ANTEIL = 0.23` und
  `FESTER_ANTEIL_BAND = 0.05` stehen in `forschung/code/tagesbewertung.py`.

Weitere Benchmarks, ebenfalls fest:
- **(a) Buy-and-hold:** 100 % zur Eröffnung des ersten Prüftags, danach kein Handel.
- **(b) Gleiche mittlere Quote:** fester Anteil = mittlerer BTC-Anteil von H-006 (Tagesschluss) im Prüfzeitraum.
  Gleiche Regel wie (c), Band 5 Prozentpunkte.
- **(d) Strategie A:** nur berichtet, keine Hürde.

## 4. Ablauf (P2, Abbruch bei der ersten nicht bestandenen Hürde)

| Hürde | Festlegung |
|---|---|
| P2-1 | ≥ 3 Jahre und ≥ 30 ausgeführte Orders |
| P2-2 | mittlere Tagesrendite > 0. Kreis-Blockbootstrap (Block 20, 5 000 Ziehungen), Holm-korrigiert p < 0,05 |
| P2-3 | Sharpe > (a), (b) und (c). Gepaarter Blockbootstrap, je Holm-korrigiert p < 0,05 |
| Holm | über 8 Hauptvergleiche (4 BTC und 4 gepoolt aus Stufe B). Die 4 fehlenden Werte zählen als p = 1 |
| P2-4 | Zufallstiming: 1 000 zyklische Verschiebungen der Folge w(t) (Abstand 30 Tage bis Länge − 30), gleicher Risiko-Agent, p < 0,05 |
| P2-5 | Gebühr und Slippage × 1,5 und × 2, außerdem 1 Tag spätere Ausführung. Je Mittelwert > 0, Sharpe ≥ (a) und Sharpe ≥ (c). Die Benchmarks tragen dieselben Kosten |
| P2-6 | 2012–2016, 2017–2020, 2021–2026: Sharpe ≥ Sharpe(a) − 0,5 |
| P2-7 | DSR ≥ 0,95 bei 36 und bei 100 Versuchen. Die Varianz stammt aus den 30 Entwurfskandidaten von Strategie A. Der kleinere Wert entscheidet |
| P2-8 | Nachbarn Ziel 0,4 und 0,6 sowie Fenster 10 und 40 Tage, sonst gleich. Je Mittelwert, (a), (b) und (c) unkorrigiert p < 0,05 |

Sharpe = Mittel ÷ Standardabweichung der täglichen Kontorenditen (Schluss zu Schluss) × √365. Startwerte der
Zufallsgeneratoren sind fest.

## 5. Daten

BTC/USD Bitstamp täglich, Datei `btcusd_1d.csv` vom Branch `daten-tag` (Abruf 04.12.2026 10:35 UTC).
SHA-256 `74eff91f10ae8fcf7e1ff3a2bd5cf8c55986b5dee4163ddb2a42f1736d321209`. Bei abweichender Prüfsumme bricht der
Lauf ab. Keine weiteren Daten.
