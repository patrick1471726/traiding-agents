# H-009: Prospektiver Vorwärtstest Strategie A gegen festen Anteil 23 % (Prüfplan zur Freigabe)

Stand 04.12.2026. **Prüfplan zur abschließenden Freigabe.** Es wurden keine Daten geladen, keine Renditen berechnet und
kein Code geschrieben. Es wurde nichts aktiviert. Die Funding-Beobachtung ist Teil F. Sie ist im Detail in
`forschung/hypothesen/H-009_ergaenzung_funding.md` (Fassung 2) festgelegt und bleibt eine eigenständige
Beobachtungsstudie.

## 0. Verbindliche Grenzen

- Live-, Paper- und Risikokonfiguration bleiben unverändert. Es gibt keine Orders, keine Derivatepositionen und keine
  Merges.
- Strategie A bleibt unverändert. H-003 bleibt endgültig „verworfen – P2-3 nicht bestanden“. H-009 kann diesen Status
  nicht rückwirkend ändern.
- Es werden keine historischen BTC-Daten ausgewertet. Daten vor dem 05.12.2026 dienen nur als Vorlauf der Indikatoren
  (Abschnitt 3).
- ETH, LTC und XRP bleiben unberührt. Der Tresor bleibt geschlossen.
- Kein Ergebnis von H-009 wird automatisch übernommen.

## 1. Hypothese

**Auf künftigen BTC/USD-Tagesdaten vom 05.12.2026 bis 04.12.2029 erzielt Strategie A (unverändert) nach allen Kosten
eine positive Nettoerwartung und einen höheren Sharpe als (a) Buy-and-hold, (b) die gleiche mittlere Quote ohne Timing
und (c) den festen BTC-Anteil von 23 %.**

- **Begründung:**
  - In H-003 lag Strategie A auf den verbrauchten Daten bei Sharpe 1,55 gegenüber 1,30 für den festen Anteil. Der
    Unterschied war nicht signifikant (p 0,067).
  - Ob dahinter ein echter Timing-Vorteil steckt, lässt sich nur auf Daten klären, die es heute noch nicht gibt.
  - H-009 ist dafür die **einzige vollständig unabhängige Prüfung** im Projekt.
- **Ehrliche Erwartung:**
  - Nach 3 Jahren ist die Teststärke gering. Das 90-%-Intervall einer Sharpe-Differenz liegt geschätzt bei etwa ±0,6,
    abgeleitet aus H-003.
  - Ein echter Vorsprung in der Größe von H-003 (+0,25 gegenüber dem festen Anteil) wäre damit **wahrscheinlich nicht
    nachweisbar**.
  - Das Ergebnis wird vermutlich „nicht bestätigt“ lauten. Es ist dann aber unverfälscht.

## 2. Die Variante

Strategie A genau wie in `forschung/referenzen/STRATEGIE_A.md`:

| Baustein | Festlegung |
|---|---|
| Trend | 8 Signale: SMA 50, 100, 150, 200; EMA 20/100, 50/200; Donchian 50/25, 100/50 |
| Schwankung | Faktor min(1; 0,5 ÷ σ20) |
| Bremse | Shock (×0,5 für 5 Tage nach −10 % an einem Tag oder −15 % in 3 Tagen) |
| Risiko | `BOT_MAX_EXPOSURE` 0,50, `BOT_REBALANCE_BAND` 0,05, Kauf- und Verkaufsschritt je 0,05, Tagesverlustgrenze 2 %, **Notbremse 30 % aktiv**, Mindestorder 5 |
| Konto | Startkapital 300, Gebühr 0,25 %, Slippage 0,05 % je Order. Nur Long, Spot |
| Ausführung | Entscheidung aus Kerzen bis Tag t−1, Order zur Eröffnung von Tag t |

**Notbremse:** Sie bleibt aktiv wie im Live-Betrieb. Löst sie aus, bleibt das Forschungskonto bis zum Ende ohne Position,
weil es in der Forschung keine manuelle Freigabe gibt. Das ist Teil der Strategie und wird berichtet.

**Code-Stand:**
- Ausgewertet wird mit dem Code-Stand des Commits, mit dem dieser Plan freigegeben wird. Der Hash wird im Ergebnis
  vermerkt.
- Gerechnet wird in einem Git-Worktree dieses Commits.
- Spätere Änderungen an `core/`, `agents/` oder `config.py`, etwa für den Paper-Betrieb, wirken sich auf H-009 **nicht**
  aus.
- Umsetzung über `forschung/code/h003_stufe_a.run_bot`. Es ist gegen `core/bot_backtest` auf Gleichheit getestet.

**Kontostart:**
- Zur Eröffnung am 05.12.2026 besteht das Konto zu 100 % aus Bargeld.
- Die erste Entscheidung nutzt Kerzen bis 04.12.2026.
- Der Anteil baut sich in Schritten von höchstens 5 % je Tag auf. Das war in H-003 genauso.

## 3. Daten

| Merkmal | Festlegung |
|---|---|
| Quelle | Bitstamp BTC/USD, Tageskerzen, Eröffnung 00:00 UTC (wie D1 in P2) |
| Prüfzeitraum | Renditen r_t für t = **05.12.2026 bis 04.12.2029**, also 1 096 Tage. r_t = Eröffnung t+1 ÷ Eröffnung t − 1; der letzte Wert braucht die Eröffnung vom 05.12.2029 |
| Vorlauf | Kerzen vor dem 05.12.2026, nur für die Indikatoren: mindestens 250 Tage, je nach Code bis zu 2011 zurück. Aus diesem Zeitraum wird **keine Rendite ausgewertet** |
| Abruf | einmalig **nach dem 05.12.2029** mit dem bestehenden manuellen Workflow `daten.yml` auf `daten-tag`. Kerzen nach dem 05.12.2029 werden beim Laden abgeschnitten. Prüfsumme wird protokolliert |
| Sicherungsabruf | einmal beim 12-Monats-Zwischenstand (Abschnitt 6), mit Prüfsumme auf `daten-tag`. Er dient nur der Sicherung und dem Vergleich. Weichen die Eröffnungskurse im überlappenden Zeitraum um mehr als 0,01 % ab, wird das dokumentiert. Maßgeblich bleibt der Endabruf |
| Lücken | Einzelne fehlende Kerzen werden protokolliert; die Position bleibt über die Lücke unverändert. Fehlen mehr als 2 % der Tage: „nicht ausreichend bewertbar“. Es gibt **keinen Wechsel** zu einer anderen Kursquelle |
| Stichtag-Regel | Der Prüfzeitraum ist mit diesem Plan festgelegt. Er beginnt am 05.12.2026, auch wenn die Freigabe später erfolgt, solange der Plan unverändert freigegeben wird und niemand die Kerzen ab 05.12.2026 angesehen hat. Wird der Plan nach dem 05.12.2026 inhaltlich geändert, beginnt der Prüfzeitraum am Tag nach der Freigabe der Änderung. Das Ende verschiebt sich entsprechend auf 3 Jahre danach |

## 4. Benchmarks

Alle Benchmarks laufen über denselben Zeitraum, mit gleichen Kosten und gleichem Startkapital.

| Benchmark | Festlegung |
|---|---|
| (a) Buy-and-hold | 100 % BTC, gekauft zur Eröffnung am 05.12.2026 |
| (b) gleiche mittlere Quote | konstanter Anteil gleich dem mittleren BTC-Anteil von Strategie A im Prüfzeitraum, Band 5 Prozentpunkte, wie `tagesbewertung.exposure_matched` und H-003 |
| (c) fester Anteil 23 % | gekauft zur Eröffnung am 05.12.2026, angepasst zur Eröffnung nur bei mehr als 5 Prozentpunkten Abweichung (`h003_stufe_a.constant_account`). Der Wert ist unveränderlich |

**Nur berichtet, ohne Hürde und ohne Einfluss:**
- (d) **Trendfilter allein:** Anteil = Trend-Anteil × 0,5, mit demselben Risiko-Agenten, ohne Schwankungsfaktor und ohne
  Bremse.
- Der laufende Paper-Betrieb auf Bitvavo wird **nicht** ausgewertet. Er nutzt andere Daten und eine andere Ausführung.

## 5. Hürden

Die Hürden werden in dieser Reihenfolge geprüft. Bei der ersten nicht bestandenen wird abgebrochen.

| Hürde | Anforderung |
|---|---|
| **V-1** Datenmenge (P2-1) | 3 Jahre Prüfzeitraum und mindestens **30 Orders** von Strategie A darin. Sonst „nicht ausreichend bewertbar“. In H-003 waren es etwa 53 Orders pro Jahr |
| **V-2** Nettoerwartung (P2-2) | mittlere Tagesrendite nach Kosten > 0. Kreis-Blockbootstrap mit Block 20 und 5 000 Ziehungen (`tagesbewertung.mean_test`). Holm-korrigiert p < 0,05 |
| **V-3** Benchmarks (P2-3) | Sharpe-Differenz gegenüber (a), (b) und (c), je gepaarter Kreis-Blockbootstrap mit Block 20 und 5 000 Ziehungen, einseitig (`tagesbewertung.sharpe_diff_test`). **Holm über 4 p-Werte** (V-2 und die drei Vergleiche), jeder korrigiert < 0,05 |
| **V-4** Zufallstiming (P2-4) | zyklisch verschobene Positionsfolge von Strategie A, 1 000 Verschiebungen (`tagesbewertung.random_timing`), p < 0,05 |
| **V-5** Kosten und Verzögerung (P2-5) | Kosten × 1,5, Kosten × 2 und Ausführung 1 Tag später: jeweils Nettoerwartung > 0 und Sharpe ≥ Buy-and-hold (Punktschätzung) |
| **V-6** Mehrfachtest (P2-7) | DSR ≥ 0,95 mit **N = 38** (die mindestens 37 Versuche auf BTC täglich plus H-009). Die Streuung der Versuchs-Sharpes stammt aus denselben 30 Rasterkandidaten wie in H-003 (`h003_stufe_a.trial_sharpes`), gerechnet auf dem Prüfzeitraum. Sie dient **nur** als Eingangsgröße. Kein Kandidat wird berichtet oder ausgewählt |

**Nicht angewendet, mit Begründung:**
- **P2-6 Phasen:** 3 Jahre ergeben keine sinnvollen Teilphasen. Berichtet wird nur je Kalenderjahr, ohne Hürde.
- **P2-8 Nachbarn:** Auf den neuen Daten wird kein Parameter gewählt. Nachbarläufe würden nur zusätzliche Versuche
  erzeugen.
- **P2-9:** H-009 ist selbst die unabhängige Bestätigung auf künftigen Daten.

**Statusbegriffe für H-009:**
- **„bestätigt auf neuen Daten“:** alle Hürden V-1 bis V-6 bestanden.
- **„nicht bestätigt – V-x nicht bestanden“.**
- **„nicht ausreichend bewertbar“:** V-1 nicht erfüllt oder mehr als 2 % fehlende Tage.

**Folge:** Auch bei „bestätigt“ wird nichts automatisch übernommen. Über Paper und Live entscheidest du.

## 6. Zeitplan und Zwischenstand

| Zeitpunkt | Inhalt |
|---|---|
| nach Freigabe | Auswertungscode `forschung/code/h009_auswertung.py` mit Tests auf künstlichen Daten. Committet **vor** jedem Abruf von Kerzen ab 05.12.2026 |
| frühestens 05.12.2027 | **12-Monats-Zwischenstand**, nur beschreibend: Datenabdeckung, Nettorendite, Sharpe und größter Rückgang von Strategie A, (a) und (c). **Keine Tests, keine Statusänderung, kein vorzeitiger Abbruch, keine Änderung an Strategie A.** Funding-Zustände werden dabei **nicht** betrachtet |
| frühestens 05.12.2029 | Endabruf und Hauptauswertung V-1 bis V-6. Bericht `forschung/berichte/H-009_vorwaertstest.md`, committet |
| danach | Auswertung der Funding-Beobachtung (Teil F), eigener Bericht |

## 7. Teil F: Funding-Beobachtung (eigenständige Studie)

Die vollständige Festlegung steht in `H-009_ergaenzung_funding.md`, Fassung 2. Kurzfassung:

- **Quelle:**
  - Binance USDⓈ-M BTCUSDT Perpetual, öffentliche REST-API.
  - Täglicher Abruf um 01:15 UTC für den Vortag, auf Branch `daten-funding`.
  - Beobachtungsbeginn frühestens am 05.12.2026, keine Historie.
- **Berechnung:**
  - Tageswert F_d = Summe aller Abrechnungen des UTC-Tages. Das ist vergleichbar über Intervalle von 8 h, 4 h und 1 h.
  - Unvollständige Tage sind fehlend, nicht null.
  - Signal S_t = Mittel von F über die Tage t−30 bis t−1, nur bei mindestens 27 vorhandenen Werten.
  - „Erhöht“ bedeutet S_t > 0,06 % je Tag.
- **Zeitliche Zuordnung:**
  - Daten eines abgeschlossenen Tages fließen frühestens in das Signal des Folgetags ein.
  - Die Rendite r_t von Eröffnung t bis Eröffnung t+1 wird danach gemessen.
- **Statistik:**
  - Einseitiger Test „Rendite bei erhöhtem Funding niedriger“.
  - Kreis-Blockbootstrap mit Block 30 und 10 000 Ziehungen, α = 0,05, eigene Familie.
  - Getrennte Episoden brauchen mindestens 30 Tage nicht erhöht dazwischen.
  - Mindestens 60 Tage erhöht, 3 Episoden und 90 % Abdeckung.
- **Trennung:**
  - Die Funding-Studie wird **erst nach** dem committeten Hauptbericht ausgewertet.
  - Sie ist **kein Bestandteil** des H-009-Status und keine Entscheidungsgrundlage für Strategie A.
  - Sie hat keinen Einfluss auf Paper, Live oder Risiko.
- **Aktivierung:**
  - Vorher läuft nur ein Verbindungstest (ping und time).
  - Ist die API nicht erreichbar, wird nicht aktiviert. Bei einem Ausfall wird nicht die Börse gewechselt.
  - Für den Zeitplan muss eine einzelne neue Workflow-Datei auf `main` liegen (siehe Abschnitt 9).

## 8. Versuchsregister für die künftigen Daten

| Rechnung | Rolle | zählt als |
|---|---|---|
| Strategie A gegen (a), (b), (c) | Hauptprüfung | 1 Versuch, Familie H-009 (Holm über 4 p-Werte) |
| (d) Trendfilter allein | nur Bericht | 1 Versuch, keine Hürde |
| 30 Rasterkandidaten | nur Eingangsgröße für den DSR | werden nicht bewertet |
| F1 Funding | eigene Studie | 1 Versuch, eigene Familie |

Jede weitere Rechnung auf den Daten ab 05.12.2026 zählt als neuer Versuch und braucht eine Freigabe.

## 9. Benötigte Freigaben

1. **Dieser Prüfplan** einschließlich Abschnitt 5 (Hürden) und der Stichtag-Regel aus Abschnitt 3.
2. **Ergänzung F, Fassung 2** (Funding-Beobachtung).
3. **Eine neue Datei auf `main`:** `.github/workflows/funding.yml`. Sie ist nötig, weil GitHub Zeitpläne nur auf dem
   Standard-Branch ausführt. Sonst wird auf `main` nichts geändert. Ohne diese Zustimmung findet Teil F nicht statt; der
   Hauptteil von H-009 läuft trotzdem.
4. Danach, in getrennten Schritten:
   - Umsetzung und Tests
   - Verbindungstest
   - Aktivierung nur bei erfolgreichem Test

   Über jeden Schritt berichte ich dir, bevor der nächste beginnt.

### Entscheidungspunkt zu V-6

| Möglichkeit | Begründung |
|---|---|
| **N = 38 (im Plan, strenger)** | folgt deiner Vorgabe, die mindestens 37 Versuche bei künftigen Bewertungen zu berücksichtigen |
| N = 2 | statistisch für neue Daten ausreichend: Der DSR gleicht die Auswahl unter Varianten **auf denselben Daten** aus, und auf den künftigen Daten werden nur 2 Varianten gerechnet. Strategie A wurde auf den alten Daten ausgewählt, ihre Messung auf neuen Daten ist davon nicht verzerrt |

Meine Empfehlung: **N = 38 beibehalten.** Es kostet zusätzliche Teststärke, vermeidet aber jeden Streit über die Zählung.
Ändern lässt sich das nur **vor** der Freigabe.

## 10. Eingehaltene Grenzen bei der Erstellung

Keine Kurs- oder Funding-Daten geladen. Keine Rendite berechnet. Kein Code geschrieben, nichts aktiviert. Live, Paper und
Risiko unverändert.
