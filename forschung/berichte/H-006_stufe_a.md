# H-006 Stufe A: Ergebnisbericht

Stand 04.12.2026. Status: **verworfen – P2-3 nicht bestanden**. Stufe B entfällt. ETH, LTC und XRP wurden nicht
geladen.

## 1. Ergebnis in einem Satz

Der volatilitätsgesteuerte BTC-Anteil ohne Trendfilter verdient nach Kosten signifikant Geld. Sein Sharpe (1,18) liegt
aber **unter allen drei Benchmarks**: unter Buy-and-hold, unter dem gleichen festen Anteil und unter dem festen Anteil
von 23 %. Die Volatilitätssteuerung hat das Verhältnis von Ertrag zu Risiko auf BTC also nicht verbessert, sondern
eher verschlechtert.

## 2. Durchführung

| | |
|---|---|
| Spezifikation | `forschung/hypothesen/H-006_spezifikation.md`, vor dem Lauf committet |
| Code-Stand | `e847eb2` (Prüfcode und Tests mit künstlichen Daten vorher committet, 310 Tests bestanden) |
| Daten | BTC/USD Bitstamp täglich, vorhandene Datei, SHA-256 `74eff91f…d321209` (geprüft). Keine neuen Daten |
| Prüfzeitraum | 24.04.2012 bis 03.12.2026, 5 336 Tage |
| Läufe | genau einer |
| Notbremse | für diese Forschungsvariante aus. Live, Paper und `config.py` unverändert |

## 3. Rendite, Rückgang, Handel (nach allen Kosten)

| | H-006 | (a) Buy-and-hold | (b) gleiche Quote 40 % | (c) fest 23 % | (d) Strategie A (nur Bericht) |
|---|---|---|---|---|---|
| Sharpe (jährlich) | **1,18** | 1,22 | 1,26 | 1,30 | 1,55 |
| Rendite pro Jahr (CAGR) | 30,4 % | 88,3 % | 40,2 % | 23,6 % | 31,0 % |
| Gesamtrendite | ×48,2 | ×10 385 | ×139 | ×22,1 | ×51,8 |
| größter Rückgang | **44,9 %** | 84,9 % | 47,2 % | 28,5 % | 22,1 % |
| mittlerer BTC-Anteil | 40,1 % | 100 % | 40,1 % | 23 % | 23,1 % |
| Orders | 729 | 1 | 155 | 105 | 780 |

Weitere Angaben zu H-006:
- BTC-Anteil zwischen 4,0 % und 56,6 %. Über 50 % liegt er nur durch Kursbewegung zwischen zwei Anpassungen.
- Die Position war nie null: 1 Einstieg zu Beginn, kein vollständiger Ausstieg. Die 729 Orders sind Anpassungen der
  Größe.
- Gebühren 503 (ohne Slippage) bei 300 Startkapital, Endkapital 14 476.
- Die Notbremse hätte nicht ausgelöst, wäre sie aktiv gewesen. Der größte Rückgang lag bei 44,9 % des Kontos,
  gemessen von Tagesschluss zu Tagesschluss. Die Notbremse prüft dagegen zur Eröffnung, deshalb lässt sich das hier
  nicht sicher sagen. Für das Ergebnis spielt es keine Rolle.

## 4. P2-Hürden

| Hürde | Ergebnis |
|---|---|
| P2-1 Datenmenge | **bestanden**: 14,6 Jahre, 729 Orders |
| P2-2 Nettoerwartung > 0 | **bestanden**: +0,081 % je Tag, p = 0,0004, Holm 0,0032 |
| P2-3 Benchmarks | **nicht bestanden**, siehe Abschnitt 5 |
| P2-4 Zufallstiming | nicht berechnet (Abbruch nach P2-3) |
| P2-5 Kosten × 1,5 und × 2, 1 Tag später | nicht berechnet (Abbruch) |
| P2-6 Phasen | nicht berechnet (Abbruch) |
| P2-7 DSR | nicht berechnet (Abbruch) |
| P2-8 Nachbarn | nicht berechnet (Abbruch) |

Die Stresstests zu Kosten und Verzögerung, die Phasen und die Nachbarn sind deshalb **nicht** im Bericht. Sie
nachträglich zu rechnen, wäre ein zusätzlicher Blick auf die Daten außerhalb des Plans.

## 5. Statistische Ergebnisse und Korrekturen

Sharpe-Differenz H-006 minus Benchmark, gepaarter Kreis-Blockbootstrap (Block 20 Tage, 5 000 Ziehungen), einseitig
„H-006 besser“:

| Vergleich | Differenz | 90-%-Intervall | p (roh) | p (Holm, 8 Vergleiche, streng) |
|---|---|---|---|---|
| Mittelwert > 0 | +0,081 %/Tag | – | 0,0004 | 0,0032 |
| (a) Buy-and-hold | −0,04 | −0,23 bis +0,14 | 0,641 | 1,000 |
| (b) gleiche Quote 40 % | −0,08 | −0,27 bis +0,10 | 0,761 | 1,000 |
| (c) fest 23 % | −0,12 | −0,31 bis +0,06 | 0,874 | 1,000 |
| (d) Strategie A (nur Bericht, keine Hürde) | −0,37 | −0,65 bis −0,10 | 0,988 | – |

- Bei P2-3 sind alle drei Differenzen **negativ**. Die Hürde scheitert deutlich, nicht knapp, und unabhängig von jeder
  Korrektur.
- Holm streng heißt: Die 4 Werte aus Stufe B zählen als p = 1. Das ändert hier nichts.

## 6. Einordnung

- **Die Hypothese ist auf BTC nicht bestätigt.** Ein kleinerer Anteil in unruhigen Phasen hat das Verhältnis von Ertrag
  zu Risiko gegenüber einem festen Anteil nicht verbessert. Die Punktschätzungen sind sogar schlechter.
- **Mögliche Erklärung, nicht geprüft:** Bei BTC fallen hohe Schwankung und starke Aufwärtsbewegungen oft zusammen. Eine
  Volatilitätssteuerung verkauft dann gerade in guten Phasen. Das ist eine Vermutung, kein Ergebnis dieses Tests.
- **Zum Vergleich mit Strategie A (nur berichtet):** Strategie A hat einen deutlich höheren Sharpe als H-006 (+0,37,
  Intervall ohne Null). Da H-006 genau Strategie A ohne Trend-Agent ist, deutet das darauf hin, dass **der Trendfilter**
  den Vorsprung von Strategie A trägt, nicht die Volatilitätssteuerung. Wichtige Einschränkung: Das war keine Hürde
  und kein vorab festgelegter Test. Außerdem bleibt aus H-003 gültig, dass auch Strategie A gegenüber dem festen Anteil
  nicht signifikant besser ist.
- **Datenverbrauch:** Die BTC-Tagesdaten sind jetzt von H-003 und H-006 verbraucht. Künftige Tests auf diesen Daten
  müssen mindestens 37 Versuche zählen: 30 Entwurfskandidaten, H-003 und H-006 sowie die nicht gerechneten Nachbarn,
  vorsichtig mitgezählt.

## 7. Eingehaltene Grenzen

- Keine neuen Marktdaten, kein Abruf von ETH, LTC oder XRP.
- Keine weitere Hypothese gestartet.
- Live, Paper und Risikokonfiguration unverändert.
- Keine Merges, keine Echtgeldorders, keine Übernahme von Ergebnissen.

Rohdaten: `forschung/ergebnisse/H-006/stufe_a.json`.
