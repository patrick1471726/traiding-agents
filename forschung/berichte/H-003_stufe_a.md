# H-003 Stufe A: Ergebnisbericht

Stand 04.12.2026. Status: **verworfen – P2-3 nicht bestanden (endgültig)**. Laut Ergänzung 1 entfällt damit Stufe B: ETH, LTC und
XRP wurden nicht geladen und bleiben für spätere Hypothesen unberührt. Stufe C (Vorwärtstest) ist gegenstandslos.

## 1. Ergebnis in einem Satz

Strategie A verdient nach Kosten signifikant Geld und hat viel kleinere Rückgänge als Buy-and-hold. **Dass ihr Timing
besser ist als ein einfacher fester BTC-Anteil von 23 %, ist statistisch nicht nachgewiesen.**

## 2. Durchführung

| | |
|---|---|
| Daten | Bitstamp BTC/USD täglich, 18.08.2011 bis 03.12.2026, 5 587 Kerzen. Die Kerze vom 04.12. war beim Abruf nicht abgeschlossen |
| Prüfsumme | SHA-256 `74eff91f10ae8fcf7e1ff3a2bd5cf8c55986b5dee4163ddb2a42f1736d321209`, Abruf 04.12.2026 10:35 UTC, Branch `daten-tag` |
| Code-Stand | `6d0250b`, `forschung/code/h003_stufe_a.py` |
| Strategie | unverändert: `TradingBot` und `RiskAgent` mit Live-Konfiguration (Anteil ≤ 50 %, Schwankungsziel 50 %, Band 5 %, Schritte 5 %, Notbremse 30 %, Shock-Bremse, Gebühr 0,25 % und Slippage 0,05 % je Order). Gleichheit mit `core/bot_backtest.py` ist getestet |
| Prüfzeitraum | 24.04.2012 (nach 250 Tagen Vorlauf) bis 03.12.2026, 5 336 Tage |
| Nicht verwendet | ETH, LTC, XRP, Bitvavo-15m-Daten, Tresor |

## 3. Kennzahlen (nach allen Kosten)

| | Strategie A | Buy-and-hold | Gleicher fester Anteil (23 %) |
|---|---|---|---|
| Sharpe (jährlich) | **1,55** | 1,22 | 1,30 |
| Rendite pro Jahr (CAGR) | 31,0 % | 88,3 % | 23,7 % |
| größter Rückgang | **22 %** | 85 % | 29 % |
| mittlere Tagesrendite | +0,079 % | +0,253 % | +0,062 % |
| mittlerer BTC-Anteil | 23,1 % | 100 % | 23,1 % |
| Orders | 780 | 1 | 105 |
| Gebühren (ohne Slippage, Startkapital 300, Endkapital 15 561) | 663,54 | – | – |
| Notbremse ausgelöst | nie | – | – |

Der feste Anteil wird nur nachgekauft oder verkauft, wenn er um mehr als das Band der Strategie (5 Prozentpunkte)
abweicht. Er hat dieselben Kosten und dieselbe mittlere Quote, aber kein Timing.

## 4. Hürden

| Hürde | Ergebnis |
|---|---|
| P2-1 Datenmenge | **bestanden**: 14,6 Jahre, 780 Positionswechsel |
| P2-2 Nettoerwartung > 0 | **bestanden**: +0,079 % je Tag, Bootstrap p = 0,0002, Holm-korrigiert 0,0012 |
| P2-3 Benchmarks | **nicht bestanden** (Details unten) |
| P2-4 bis P2-8 | nicht berechnet (Abbruch) |

Die Vergleiche in P2-3:

| Vergleich | Sharpe-Differenz | 90-%-Intervall | p (roh) | p (Holm, streng) |
|---|---|---|---|---|
| gegen Buy-and-hold | +0,33 | +0,04 bis +0,62 | 0,027 | 0,136 |
| gegen gleichen festen Anteil | +0,25 | −0,05 bis +0,52 | **0,067** | 0,270 |

**Das Ergebnis hängt nicht an der strengen Korrektur.** Der Vergleich mit dem festen Anteil verfehlt die Schwelle schon
**ohne jede Korrektur** (p = 0,067). Holm streng heißt: Die drei noch fehlenden Vergleiche aus Stufe B zählen als
p = 1. Diese Wahl ändert das Ergebnis also nicht.

## 5. Einordnung

- **Was Strategie A leistet:** Sie verdient nach Kosten signifikant Geld. Ihr größter Rückgang liegt bei 22 % statt
  85 %, und ihr Sharpe ist höher als der von Buy-and-hold. Den Sharpe-Vorsprung gegenüber Buy-and-hold liefert aber
  zum größten Teil schon der kleinere, feste Anteil: 1,30 statt 1,22, ganz ohne Timing.
- **Was nicht nachgewiesen ist:** dass die Trendsignale einen eigenen Beitrag leisten. Der Vorsprung von +0,25
  Sharpe gegenüber dem festen Anteil ist positiv, aber mit dieser Datenmenge nicht von Zufall zu unterscheiden. Das
  Intervall schließt null ein.
- **Data-Snooping:** BTC ab 2021 war schon zuvor ausgewertet. Diese Verzerrung würde die Strategie eher **begünstigen**.
  Trotz dieses Vorteils besteht sie nicht.
- **Was das nicht heißt:** Strategie A ist nicht schädlich. Wer einen festen Anteil von etwa 23 % hält, erreicht nach
  diesen Daten aber einen statistisch nicht unterscheidbaren Sharpe, mit 105 statt 780 Orders und ohne Signale. Der
  feste Anteil hatte einen etwas größeren Rückgang (29 % statt 22 %) und eine etwas kleinere Rendite (23,7 % statt
  31,0 % pro Jahr).

## 6. Datenverbrauch

| Daten | Stand nach Stufe A |
|---|---|
| BTC/USD Bitstamp täglich 2011–03.12.2026 | **für H-003 verbraucht**. Jede weitere Hypothese auf diesen Daten muss die Versuche mitzählen |
| ETH, LTC, XRP täglich | **unberührt**, nicht geladen |
| BTC ab 04.12.2026 | Zukunft, unberührt |
| Bitvavo 15m einschließlich Tresor | unverändert. Der Tresor ist nie geöffnet |

## 7. Was offen bleibt (keine Entscheidung ohne Freigabe)

- Am Paper-Betrieb von Strategie A ändert sich nichts. Ob ein fester Anteil die einfachere Alternative wäre, ist eine
  Frage des Risikoprofils und entscheidest du.
- Mögliche nächste Forschungsrichtungen nennt die Übersicht. Bearbeitet wird keine ohne Freigabe.

## Korrekturen

- 04.12.2026: In Abschnitt 3 stand „Gebühren und Slippage 663 (bei 100 Startkapital)“. Richtig ist: 663,54 sind nur
  die Gebühren, ohne Slippage. Das Startkapital beträgt 300 (`config.START_CAPITAL`), das Endkapital 15 561. Alle
  Hürden und p-Werte sind davon nicht berührt. Die Slippage ist in jedem Ergebnis enthalten.
