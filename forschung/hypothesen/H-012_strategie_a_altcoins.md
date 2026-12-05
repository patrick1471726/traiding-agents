# H-012: Strategie A auf unberührten Kryptowerten gegen festen Anteil 23 % (Prüfplan, Fassung 1, eingefroren)

Stand 05.12.2026.
- Festgelegt **vor** jedem Datenabruf und vor jeder Rendite. Keine dieser Kursreihen wurde im Projekt je geladen.
- Entschieden in eigener Verantwortung nach dem Ziel des Nutzers vom 05.12.2026 („Du entscheidest selbst“).
- Nach dem Einfrieren wird nichts mehr geändert. Jede Abweichung wäre eine neue Hypothese.

## 1. Frage und Begründung

**Frage:** Schlägt Strategie A, **unverändert** (genau der Bot, der in H-009 vorwärts getestet wird), nach Kosten auf
Kryptowerten, die das Projekt nie gesehen hat, den festen Anteil von 23 % im Sharpe?

| Aspekt | Begründung |
|---|---|
| Warum diese Frage | Auf BTC hat A einen höheren Sharpe als der feste Anteil (1,55 gegen 1,30), aber nicht signifikant (H-003). H-009 klärt das erst 2029. Unberührte Werte sind die einzige sofort verfügbare unabhängige Prüfung |
| Warum A und nicht nur der Trendfilter | A ist der Kandidat für den Betrieb. Eine Prüfung von A ergänzt H-009 direkt. Ein zweiter Prüfling würde die Mehrfachtest-Last verdoppeln |
| Warum nicht ETH, LTC, XRP | bleiben als Reserve unberührt (Entscheidung E5) |
| Warum nicht BTC | Daten verbraucht; Kerzen ab 05.12.2026 gehören zu H-009 |

## 2. Daten (vor dem Abruf festgelegt)

| Punkt | Festlegung |
|---|---|
| Quelle | Bitstamp `/api/v2/ohlc/<paar>/`, step 86 400, wie bei BTC. Abruf einmal über den manuellen Workflow `daten.yml` (Modus `h012`) |
| Menge | alle Paare aus `/api/v2/trading-pairs-info/` mit Endung `usd` und Status „Enabled“ zum Abrufzeitpunkt |
| Ausgeschlossen vor dem Abruf | `btcusd`, `ethusd`, `ltcusd`, `xrpusd` (werden nie abgerufen). Stablecoins, Gold-Token und Fiat: Basis in {usdc, usdt, pax, pyusd, gusd, dai, tusd, busd, fdusd, usds, rlusd, eurc, eurt, eurr, paxg, xaut, eur, gbp, chf, jpy, aud, cad} |
| Ausgeschlossen durch Regel (Code, vor jeder Rendite) | (a) Standardabweichung der log-Tagesrenditen im Vorlauf < 1 % (fängt übersehene Stablecoins); (b) weniger als 250 Kerzen vor dem 01.01.2022; (c) mehr als 2 % fehlende Kalendertage im Prüfzeitraum; (d) nicht positive Kurse |
| Prüfzeitraum | **01.01.2022 bis 04.12.2026** (1 799 Tage). Kerzen danach werden verworfen |
| Vorlauf | alle Kerzen vor dem 01.01.2022, nur für die Indikatoren |
| Fehlende Tage | Wie bei A: Ohne Kerze gibt es keine Entscheidung. Tagesrenditen nur an vorhandenen Kerzen. Für das Pooling werden fehlende Tage eines Werts mit Rendite 0 gefüllt |

**Bekannte Verzerrung:** Nur heute noch gelistete Werte sind enthalten (Überlebensverzerrung). Gestrichene Werte sind
meist stark gefallen. Dort hätte ein Trendfilter eher geschützt als der feste Anteil. Die Verzerrung wirkt also
voraussichtlich **gegen** A, die Prüfung ist dadurch eher streng.

## 3. Strategie und Benchmarks (unverändert aus dem Projekt)

| | Festlegung |
|---|---|
| A | `h009_auswertung.ziel_a` und `h009_auswertung.konto` mit Start 01.01.2022, Startkapital 300 in bar, `CONFIG` des Plan-Commits. Kosten 0,25 % + 0,05 % je Order, Notbremse aktiv |
| (c) fester Anteil 23 % | `h009_auswertung.fester_anteil(df, 0.23, 0.05, start)`, gleiche Kosten |
| (a) Buy-and-hold | `fester_anteil(df, 1.0, 1.0, start)`, nur berichtet |
| Pooling | gleich gewichtetes Mittel der Tagesrenditen über alle eingeschlossenen Werte, je für A, (c) und (a) |

## 4. Entscheidung

| Prüfung | Festlegung |
|---|---|
| **Haupttest** | gepoolter Sharpe A > gepoolter Sharpe (c). `h009_statistik.sharpe_diff_test`, einseitig, Block 20, 9 999 Ziehungen, **Startwert 2026120521** |
| Mindestumfang | mindestens 5 eingeschlossene Werte, sonst „nicht ausreichend bewertbar“ |
| Robustheit (Pflicht) | Kosten × 2 und 1 Tag Verzögerung: gepoolter Sharpe A ≥ gepoolter Sharpe (c) jeweils als Punktschätzung |
| **Urteil „bestanden (historisch, unabhängig)“** | Mindestumfang erfüllt, Haupttest p < 0,05 und beide Robustheitsprüfungen erfüllt |
| Sonst | „nicht bestanden“. Liegt der Sharpe-Unterschied über 0, aber p ≥ 0,05: „Richtung wie BTC, nicht signifikant“ |

**Nur berichtet, nicht entscheidend:**
- Nettoerwartung von A (`mittelwert_test`, Startwert 2026120522);
- Ergebnisse je Wert;
- Anzahl der Werte mit Sharpe A > (c);
- je Jahr;
- größter Rückgang;
- mittlerer Anteil;
- Buy-and-hold.

**Versuchszählung:** Auf diesen Daten ist das der erste Versuch (N = 1). Auf BTC ändert sich nichts.

## 5. Teststärke und Erwartung (ehrlich)

Zum Vergleich BTC: 4,9 Jahre, Korrelation zwischen A und (c) um 0,7, Mindestvorsprung nach
`teststaerke.mindestvorsprung` etwa 0,9 Sharpe p. a.

Das Pooling vieler Werte senkt das wertspezifische Rauschen. Wie stark, hängt von der unbekannten Korrelation der
Differenzen ab. Die Kryptowerte laufen stark gemeinsam, deshalb ist die Ersparnis vermutlich begrenzt.

Daraus folgt:
- „Nicht bestanden“ ist kein Gegenbeweis.
- „Bestanden“ wäre dagegen ein deutlicher unabhängiger Beleg.

## 6. Ablauf

1. Diesen Plan committen (eingefroren).
2. Code für Auswertung und Abruf schreiben, Tests auf künstlichen Kursen, committen.
3. Einmaliger Abruf über `daten.yml` (Modus `h012`), Ablage auf `daten-tag` mit SHA-256.
4. Ein Lauf der Auswertung, Ergebnis-JSON und Bericht committen.
