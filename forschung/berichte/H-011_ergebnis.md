# H-011 Ergebnis: Risikoschicht mit mehreren Positionen (Entwicklungsstudie, verbrauchte BTC-Tagesdaten)

Stand 04.12.2026. Ein einziger Lauf nach dem eingefrorenen Plan
`forschung/hypothesen/H-011_risikoschicht_entwurf.md` (Fassung 2, Commit 83b2223). Der Code wurde vor dem Lauf
committet (926ca3d). Rohdaten aller 81 Varianten: `forschung/ergebnisse/H-011/ergebnis.json`.

## Urteil

**Kein Kandidat.** Alle vier vorab festgelegten Bedingungen sind verfehlt:

| Bedingung | Ergebnis | erfüllt |
|---|---|---|
| 1. Beste Variante im log-Wachstum über festem Anteil 23 % | 0,113 gegen 0,212 p. a. | nein |
| 2. Walk-Forward auf denselben Tagen über festem Anteil | 0,078 gegen 0,157 p. a. | nein |
| 3. DSR ≥ 0,95 (N = 118) | 0,913 | nein |
| 4. Alle 6 Nachbarn über festem Anteil | 0 von 6 | nein |

Keine der 81 Varianten liegt über dem festen Anteil von 23 %, auch die Varianten mit Rückgang über 30 % nicht. Das
Ergebnis gilt innerhalb der Stichprobe und ist damit schon optimistisch verzerrt. Ein Nachweis eines Vorteils ist es
nicht. Der Gegenbefund ist dagegen deutlich.

## Daten und Ablauf

- BTC/USD täglich, Bitstamp, SHA-256 `74eff91f…` geprüft. Handel 24.04.2012 bis 03.12.2026, 5 337 Tage.
- 8 Trendsignale, jedes als eigene Long-Position.
  - Größe = Risiko je Trade / Stoppabstand.
  - Kosten 0,25 % + 0,05 % je Seite.
  - Funding 0,03 %/Tag bei Hebel 2 und 3.
  - Notabschaltung bei 30 % Rückgang, dauerhaft.
- Raster: Stopp {4, 8, 12 %} × Ziel {keins, 2R, 3R} × Risiko je Trade {0,5, 1, 2 %} × Hebel {1, 2, 3} = 81 Varianten.

## Benchmarks (gleicher Zeitraum, nach Kosten)

| | log-Wachstum p. a. | größter Rückgang | Sharpe |
|---|---|---|---|
| fester Anteil 23 % (Pflicht) | 0,212 | 28,4 % | 1,30 |
| Buy-and-hold | 0,634 | 84,9 % | 1,22 |
| Strategie A (H-003, nur Referenz) | – | 22,1 % | 1,55 |
| **beste zulässige H-011-Variante** SL 8 % / TP 3R / r 1 % / Hebel 1 | **0,113** | 20,2 % | 1,02 |
| Median der 81 Varianten | 0,041 | – | – |

Beste Variante im Detail:
- 398 Trades, Trefferquote 33 %, Profitfaktor 1,91.
- Ausstiege: 203 durch Signal, 118 durch Ziel, 77 durch Stopp.
- Gebühren 222 bei Startkapital 300.

## Walk-Forward (Training 4 Jahre, Test 1 Jahr, Sperrzone 200 Tage)

- 10 Testjahre, 10.11.2016 bis 07.11.2026.
- Gewählt wurden zuerst dreimal SL 8 % / TP 3R / r 2 % / Hebel 2, dann einmal SL 8 % / r 1 % / Hebel 1 und sechsmal
  SL 12 % / TP 3R / r 1 % / Hebel 1.
- Ergebnis außerhalb der Stichprobe:
  - log-Wachstum **0,078 p. a.**, fester Anteil auf denselben Tagen **0,157 p. a.**;
  - größter Rückgang **32,6 %**, also über der Grenze von 30 %, die im Training eingehalten war.

## Was die Studie über die Stellgrößen zeigt

| Stellgröße | Befund |
|---|---|
| Hebel | Bei Größe aus Risiko verändert der Hebel die Positionsgröße nicht, nur die gebundene Margin. Hebel 2 und 3 bringen deshalb nur Funding-Kosten: In 20 von 27 Paaren ist Hebel 1 besser als Hebel 2, in 22 von 27 sind Hebel 2 und 3 gleich. **Hebel über 1 hat hier keinen Nutzen** |
| Risiko je Trade | 1 % liegt im Median vorn (log-Wachstum 0,06). Bei 2 % liegt der Median-Rückgang bei 31 %, und die Notabschaltung beendet viele Läufe vorzeitig |
| Stopp | 8 % im Mittel am besten (0,067), 4 % am schlechtesten (0,034). Mehrdeutige Ausstiege höchstens 0,3 %, alle Varianten bewertbar |
| Ziel | 3R im Mittel besser (0,067) als 2R (0,048) und kein Ziel (0,043) |
| Notabschaltung 30 % | in 45 von 81 Varianten ausgelöst, oft schon 2012 oder 2013. Danach bleibt das Konto für den Rest des Zeitraums flach |
| Exposure | Das mittlere Brutto-Exposure liegt in allen Varianten bei höchstens 14 %. Der feste Anteil hält immer 23 %. Die Risikoschicht ist im Mittel **weniger investiert** als die Benchmark und schlägt sie deshalb auch im Wachstum nicht |

## Risiko getrennt von der Größe (beste Variante)

| Kennzahl | Wert |
|---|---|
| offenes Risiko bis Stopp, Mittel / Maximum | 1,1 % / 6,7 % des Kontos |
| Liquidationen | 0 (über alle 81 Varianten: 4) |
| VaR / CVaR 99 % historisch, je Tag | 1,6 % / 2,7 % |
| VaR 99 % Cornish-Fisher, je Tag | 4,8 % |
| Ruin (Rückgang 50 % in 3 Jahren, Bootstrap) | 0,0 % (fester Anteil: 0,0 %). Median Endwert 1,39 (fester Anteil 1,89) |
| vorsichtiger Kelly-Anteil auf die Differenz zum festen Anteil | 0: Die mittlere Differenz ist negativ, die obere Grenze liegt unter 0 |

**Einschränkung der Kennzahl „offenes Risiko“:** Sie misst den Verlust bis zum Stopp gegenüber dem **Einstieg**. Das
Risiko, aufgelaufene Buchgewinne wieder abzugeben, erfasst sie nicht.

Ein Beispiel ist die Variante SL 8 % / kein Ziel / r 0,5 %:
- Ihr offenes Risiko lag nie über 3,2 %.
- Trotzdem verlor sie im April 2013 an zwei Tagen 61 %.
- Ursache: Positionen, die 2012 bei etwa 5 USD eröffnet wurden, hatten keinen Nachlaufstopp und standen bei über
  200 USD.

Ich habe den Simulator geprüft: Das ist korrekte Mechanik, kein Rechenfehler. Bei einer Risikoschicht ohne
Nachlaufstopp unterschätzt die Kennzahl das tatsächliche Risiko.

## Einordnung

1. Die Hypothese, dass Stopp, Ziel, Risiko je Trade und Hebel auf die Trendsignale einen Mehrwert gegenüber dem festen
   23-%-Anteil bringen, ist auf diesen Daten **nicht gestützt**. Das gilt sogar ohne Abschlag für die Suche.
2. Hebel ist bei risikobasierter Größe wirkungslos und kostet Funding. Das bestätigt die Theorie: Die Größe bestimmt
   das Risiko, der Hebel nur die Margin.
3. Die Schwäche ist strukturell. Risikobasierte Größen mit Stopps von 4–12 % und 0,5–2 % Risiko ergeben auf
   8 Signale im Mittel weniger als 14 % Exposure. Eine Fassung mit höherem Exposure oder Nachlaufstopp wäre eine
   **neue** Hypothese. Auf denselben verbrauchten BTC-Tagesdaten wäre sie weitere Suche (N ≥ 118) und könnte höchstens
   wieder einen Kandidaten liefern.

## Folgen

- Versuchszählung BTC täglich: **mindestens 118** (37 + 81).
- **Für H-008 gibt es keinen H-011-Kandidaten.** Falls ETH, LTC und XRP einmal genutzt werden, dann für den
  Trendfilter allein, wie im Entwurf H-008.
- Paper-, Live- und Risikokonfiguration sowie `main` sind unverändert.
