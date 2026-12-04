# H-008: Trendfilter allein auf ETH, LTC und XRP (Prüfplan-Entwurf, braucht Freigabe)

Stand 04.12.2026. Status: **Entwurf, nicht freigegeben**.
- Keine Daten geladen.
- Keine Rendite berechnet.
- ETH, LTC und XRP sind im Projekt weiterhin unberührt.

Nach einer Freigabe wird dieser Plan nicht mehr verändert. Jede Abweichung wäre eine neue Hypothese.

## 1. Hypothese

Das Trend-Ensemble aus Strategie A, **ohne** Volatilitätssteuerung, **ohne** Notbremse und **ohne** Notabschaltung,
erzielt auf ETH/USD, LTC/USD und XRP/USD nach Kosten einen höheren Sharpe als ein fester Anteil von 23 % am selben Wert.
Geprüft wird gepoolt über die drei Werte.

- **Warum:** Der Trendfilter ist der einzige Baustein mit einem Hinweis auf einen eigenen Timing-Beitrag
  (Bestandsaufnahme vom 04.12.2026, Abschnitt 1). Dieser Hinweis ist nicht abgesichert.
- **Warum diese Daten:** Die Signale wurden 2012–2020 auf BTC entworfen. Auf ETH, LTC und XRP sind sie ein Test außerhalb
  der Stichprobe, ohne neuen Suchraum.
- **Theorie:** Zeitreihen-Momentum (Moskowitz, Ooi und Pedersen 2012). Für Kryptowerte ist es beschrieben, aber
  schwächer abgesichert.

## 2. Variante (vollständig festgelegt)

| Baustein | Festlegung |
|---|---|
| Signale | die 8 Mitglieder von `agents/trend_agent.MEMBERS`: SMA 50, 100, 150, 200; EMA 20/100, 50/200; Donchian 50/25, 100/50 |
| Zielanteil | Mittel der 8 Stimmen × 0,5, also 0 bis 50 % |
| Ausführung | Entscheidung zum Tagesschluss t, Order zur Eröffnung t+1 (Schluss t), Band 5 Prozentpunkte, je Tag höchstens 5 Prozentpunkte Kauf und 5 Prozentpunkte Verkauf, wie Strategie A |
| Nicht enthalten | Volatilitätsskalierung, Notbremse („shock“), Notabschaltung bei 30 % |
| Kosten | Gebühr 0,25 % und Slippage 0,05 % je Seite, nur Long, keine Leihe |
| Start | 300 in bar, Vorlauf 250 Kerzen |

## 3. Daten

| Punkt | Festlegung |
|---|---|
| Quelle | Bitstamp, Tageskerzen ETH/USD, LTC/USD, XRP/USD, wie BTC in H-003 |
| Laden | einmal, über einen manuellen Workflow auf einen eigenen Daten-Branch, mit SHA-256-Prüfsumme. Erst nach Freigabe |
| Vorlauf | ab 01.01.2018 (nur für die Signale) |
| Prüfzeitraum | 01.01.2019 bis 03.12.2026, rund 7,9 Jahre |
| Fehlende Tage | > 2 % fehlende Tage im Prüfzeitraum eines Werts → dieser Wert „nicht ausreichend bewertbar“. Mehr als einer → H-008 „nicht ausreichend bewertbar“ |
| Gepoolt | gleich gewichtetes Mittel der drei Tagesrenditen (Strategie bzw. Benchmark je Wert) |

**Vorab bekannte Einschränkungen:**
- Die drei Werte laufen stark mit BTC und untereinander. Die Bestätigung ist nur teilweise unabhängig.
- Die Auswahl ist nicht frei von Überlebensverzerrung: Gewählt sind Werte, die bei Bitstamp seit vor 2018 handelbar
  sind.
- Ob es bei XRP regulatorisch bedingte Handelslücken gab, weiß ich nicht sicher. Die Regel für fehlende Tage fängt das
  ab.

## 4. Hürden (P2, Abbruch bei der ersten nicht bestandenen)

| Hürde | Festlegung |
|---|---|
| P2-1 | mindestens 3 Jahre je Wert und mindestens 30 Positionswechsel gepoolt |
| P2-2 | gepoolte mittlere Tagesrendite > 0, `h009_statistik.mittelwert_test`, Block 20, 9 999 Ziehungen |
| P2-3 | gepoolter Sharpe besser als (a) Buy-and-hold, (b) gleiche mittlere Quote ohne Timing, (c) **fester Anteil 23 %** (Band 5 Prozentpunkte, gleiche Kosten). Je `sharpe_diff_test`, Block 20, 9 999 Ziehungen. Holm über die 4 p-Werte aus P2-2 und P2-3, alle < 0,05 |
| P2-4 | Zufallstiming: zyklisch verschobene Positionsfolgen je Wert (Verschiebung ≥ 60 Tage), p < 0,05 |
| P2-5 | Kosten × 1,5, × 2 und 1 Tag später: gepoolte Nettoerwartung > 0 und Sharpe ≥ fester Anteil 23 % |
| P2-6 | Phasen 2019–2020, 2021–2022, 2023–03.12.2026: in keiner Phase gepoolter Sharpe mehr als 0,5 unter dem festen Anteil 23 % |
| P2-7 | PSR(0) ≥ 0,95 auf der gepoolten Differenz zum festen Anteil. Auf diesen Daten ist es der erste Versuch, N = 1 |
| P2-8 | Nachbarn: Höchstanteil 0,4 und 0,6. Nur berichtet, P2-3 (c) unkorrigiert. Zählt als 2 weitere Versuche |
| P2-9 | unabhängige Bestätigung durch einen Vorwärtstest. Ohne sie lautet das beste mögliche Ergebnis „vorläufig“ |

**Feste Startwerte:** P2-2 2026120801, P2-3 (a) 2026120802, (b) 2026120803, (c) 2026120804, P2-4 2026120805.

**Berichtet, aber nicht entscheidend:**
- Ergebnisse je Wert;
- Anzahl der Werte mit Sharpe > fester Anteil;
- größter Rückgang, CAGR und Sortino;
- Anteil der Tage im Markt.

## 5. Teststärke (vorab, aus `forschung/ergebnisse/teststaerke.json`)

Bei 7,9 Jahren ist bei einer Korrelation von 0,7 zum Benchmark ein Vorsprung von etwa **0,69 Sharpe pro Jahr** mit
80 % Wahrscheinlichkeit nachweisbar (`teststaerke.mindestvorsprung(7.9, 0.7)`). Bei 0,8 sind es 0,56, bei 0,5 sind es
0,89. Die Annahmen sind optimistisch: normalverteilt und unabhängig.

Das Poolen über drei stark korrelierte Werte erhöht die Teststärke nur wenig. Auf BTC lag der Vorsprung von
Strategie A gegenüber dem festen Anteil bei rund 0,25. **Ein ähnlich großer Effekt würde mit hoher Wahrscheinlichkeit
nicht nachgewiesen.**

Ehrliche Erwartung: Das wahrscheinlichste Ergebnis ist „nicht bestätigt“, auch wenn der Trendfilter einen kleinen echten
Vorteil hätte. Das ist der Preis für eine faire Prüfung. Den Daten-Verbrauch rechtfertigt die Prüfung trotzdem nur, wenn
du ein negatives Ergebnis als Information akzeptierst.

## 6. Bedeutung des Ergebnisses

- **Bestanden (vorläufig):** erster unabhängiger Hinweis auf einen Timing-Beitrag. Daraus ergeben sich keine Änderungen
  an Paper oder Live, nur ein Vorschlag für einen Vorwärtstest.
- **Nicht bestanden:** Trendfolge im Tageshorizont ist im Projekt als eigener Vorteil gegenüber einem festen Anteil
  nicht nachweisbar. ETH, LTC und XRP sind danach verbraucht.

## 7. Benötigte Freigaben

1. dieser Prüfplan;
2. das einmalige Laden der Tageskerzen ETH, LTC und XRP über einen manuellen Workflow (Datenerhebung);
3. Auswertungscode und Tests werden **vor** dem Laden geschrieben und mit künstlichen Kursen geprüft, wie bei H-009.
