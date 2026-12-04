# H-006: Volatilitätsgesteuerter BTC-Anteil ohne Trendfilter (Prüfplan, braucht Freigabe)

Stand 04.12.2026. Status: **Prüfplan zur Freigabe vorgelegt**. Es wurde keine Rendite berechnet und es wurden keine
Daten geladen.

## 1. Warum diese Hypothese als nächste

Vergleich der offenen Hypothesen aus der Übersicht:

| ID | Prüfbar mit vorhandenen Mitteln? | Datenlage | Einschätzung |
|---|---|---|---|
| H-004 Limit-Orders | **nein** | Füllquoten lassen sich aus OHLC-Kerzen nicht ehrlich simulieren: Limit-Orders werden bevorzugt dann gefüllt, wenn der Kurs gegen einen läuft. Ein echter Test bräuchte echte Orders, und die sind ausgeschlossen. Die Gebührenstaffel ist nicht verifiziert | zurückstellen. Machbar ist zuerst nur eine Gebührenrecherche ohne Marktdaten |
| H-005 kurzfristige Umkehr | nein, solange H-004 offen ist | Das Signal stammt aus den verbrauchten 15m-Testfenstern (H-001a). Unverbraucht ist nur der 91-Tage-Tresor | Effekt 13–33 bp unter 60 bp Kosten, schwache Grundlage |
| H-007 Trend über mehrere Kryptowerte | eingeschränkt | verbraucht die Prüfmenge X (ETH, LTC, XRP) für eine Strategieklasse, deren Timing-Vorteil auf BTC gerade **nicht** nachgewiesen wurde | geringe Vorab-Wahrscheinlichkeit, verbraucht viel |
| **H-006 Volatilitätssteuerung** | **ja** | BTC-Tageskerzen liegen vor (verbraucht, nur als Vorstufe). X ist unberührt, für die Bestätigung | **Empfehlung** |

Gründe für H-006:
1. **Sie folgt direkt aus H-003.** Strategie A erreicht einen Sharpe von 1,55, der feste Anteil 1,30. Unklar ist,
   **welcher Baustein** den nicht signifikanten Vorsprung liefert. H-006 prüft den zweiten Baustein, die
   Volatilitätssteuerung, als genaue Abwandlung: Strategie A **ohne** Trend-Agent, alles andere gleich.
2. **Theoretische Grundlage.** Schwankung bündelt sich zeitlich und ist besser vorhersagbar als die Rendite.
   Volatilitätsgesteuerte Portfolios (Moreira und Muir 2017, Aktien und andere Faktoren) senken den Anteil in
   unruhigen Phasen, die im Mittel ein schlechteres Verhältnis von Ertrag zu Risiko haben. Für Kryptowerte ist der
   Effekt weniger gut belegt. Das ist eine Einschränkung.
3. **Kein Suchraum.** Alle Zahlen stammen aus Strategie A (Ziel 50 % pro Jahr, 20 Tage, Höchstanteil 0,5). Es wird
   nichts gewählt.
4. **Wenig Handel.** Durch Band und Schrittgrenzen fällt nur ein begrenzter Umschlag an. Kosten wie bei Strategie A.

**Ehrliche Erwartung zur Teststärke** (Schätzung aus den Bootstrap-Intervallen von H-003): Der Standardfehler einer
Sharpe-Differenz liegt bei etwa 0,17. Mit Holm über 8 Vergleiche braucht der stärkste Vergleich p < 0,006. Das
entspricht einer Sharpe-Differenz von ungefähr **0,4 oder mehr**.
- In der Literatur sind die Verbesserungen durch Volatilitätssteuerung meist kleiner.
- **Wahrscheinlich ist deshalb „verworfen“.** Ein solches Ergebnis wäre trotzdem aufschlussreich: Es würde zeigen,
  dass auf BTC weder Trend noch Volatilitätssteuerung einen nachweisbaren Vorteil gegenüber einem festen Anteil
  bringen.

## 2. Die Variante (vorab festgelegt)

`gewünschter Anteil(t) = Volatilitätsfaktor(t) × Bremse(t)`, also Strategie A ohne Trend-Agent.

| Baustein | Wert | Quelle |
|---|---|---|
| Volatilitätsfaktor | min(1; 0,5 ÷ Jahresschwankung der letzten 20 Tagesrenditen), Schwankung aus Schlusskursen | `VolatilityAgent(0.5, 20)`, unverändert |
| Bremse | Shock wie Strategie A | `make_brakes(("shock",))` |
| Risiko-Agent | Höchstanteil 0,5, Band 0,05, Schritte 0,05, Tagesverlustgrenze 2 %, Mindestorder 5, Notbremse 30 % | `make_risk_agent(CONFIG)`, unverändert |
| Ausführung | Entscheidung aus Kerzen bis zum Vortag, Order zur Eröffnung, nur Long | wie `core/bot_backtest.py` |

**Entscheidungspunkt Notbremse** (braucht deine Wahl vor dem Start): Ohne Trendfilter ist der Anteil auch in langen
Abwärtsphasen nicht null. Der Rückgang von 30 % kann deshalb erreicht werden. Dann sperrt die Notbremse dauerhaft, und
der Rest des Zeitraums ist Bargeld.
- **Empfehlung: Notbremse wie live lassen.** Das hält die Variante realistisch und vergleichbar mit Strategie A, und
  es ist keine Regeländerung. Löst sie aus, wird das mit Datum dokumentiert und so bewertet.
- Alternative: Notbremse für die Prüfung aus. Das prüft die Idee reiner, entspricht aber nicht mehr dem Betrieb.

Es wird nur **eine** der beiden Varianten gerechnet, die andere nicht.

## 3. Datenbedarf

| Stufe | Daten | Stand | Laden |
|---|---|---|---|
| A (Vorstufe, nicht unabhängig) | BTC/USD Bitstamp täglich 18.08.2011–03.12.2026, SHA-256 `74eff91f…` | schon vorhanden (Branch `daten-tag`), durch H-003 verbraucht | **kein neuer Abruf** |
| B (Bestätigung) | ETH/USD, LTC/USD, XRP/USD Bitstamp täglich, Ende 03.12.2026 | im Projekt nie geladen | **nur wenn Stufe A vollständig besteht**, eigener Workflow-Lauf mit Prüfsummen. Das Skript erlaubt bisher nur BTC und wird erst nach Freigabe von Stufe B erweitert |
| nicht verwendet | Bitvavo 15m einschließlich Tresor, BTC ab 04.12.2026 | – | – |

Prüfzeitraum Stufe A: erster Tag mit vollständigem Vorlauf (wie H-003: 24.04.2012) bis 03.12.2026. Stufe B je Wert:
max(01.01.2018; erste Kerze + 250 Tage) bis 03.12.2026, mindestens 3 Jahre (P2-1), sonst wird der Wert ausgeschlossen
und nicht ersetzt.

**Datennutzung offengelegt:** Die BTC-Daten sind seit H-003 bekannt. Das H-003-Ergebnis („nicht besser als fester
Anteil“) hat die Wahl von H-006 mit beeinflusst. Stufe A ist deshalb nur eine **Vorstufe**, die X schützt. Über die
Bestätigung entscheidet Stufe B.

## 4. Kostenmodell

- Gebühr 0,25 % und Slippage 0,05 % je Order auf den gehandelten Betrag, wie das Papierkonto (`PaperAccount`).
- Nur Long, deshalb keine Leihgebühr.
- Stresstests (P2-5): Gebühr und Slippage × 1,5 und × 2. Außerdem eine Ausführung 1 Tag später.
- Die Benchmarks tragen dieselben Kosten.

## 5. Benchmarks (alle nach denselben Kosten)

| | Benchmark | Rolle |
|---|---|---|
| (a) | Buy-and-hold | Hauptvergleich P2-3 |
| (b) | gleiche mittlere Quote wie H-006, fest, Band 5 Prozentpunkte | Hauptvergleich P2-3: Timing gegen Quote |
| (c) | **fester BTC-Anteil 23 %**, Band 5 Prozentpunkte | Hauptvergleich P2-3 (neu seit 04.12.2026) |
| (d) | Strategie A (archivierte Referenz) | nur berichtet, keine Hürde |
| (e) | Zufallstiming: zyklisch verschobene Folge der gewünschten Anteile, gleicher Risiko-Agent, 1 000 Läufe | P2-4 |

## 6. Statistische Hürden (P2, Abbruch bei der ersten nicht bestandenen)

| Hürde | Stufe A (BTC) |
|---|---|
| P2-1 | ≥ 3 Jahre und ≥ 30 Positionswechsel |
| P2-2 | mittlere Tagesrendite > 0, Blockbootstrap (20 Tage, 5 000 Ziehungen) |
| P2-3 | Sharpe > (a), (b) und (c), gepaarter Blockbootstrap |
| P2-4 | Zufallstiming p < 0,05 |
| P2-5 | Kosten × 1,5, × 2 und 1 Tag später: Mittelwert > 0 **und** Sharpe ≥ Buy-and-hold **und** ≥ (c) |
| P2-6 | Phasen 2012–2016, 2017–2020, 2021–2026: Sharpe nicht mehr als 0,5 unter Buy-and-hold |
| P2-7 | DSR ≥ 0,95 mit 36 Versuchen (30 Entwurfskandidaten von Strategie A, H-003, H-006 und 4 Nachbarn) und mit 100. Der strengere Wert gilt |
| P2-8 | Nachbarn, je ±1 Rasterschritt: Ziel 0,4 und 0,6; Fenster 10 und 40 Tage. Jeweils P2-2 und P2-3 unkorrigiert p < 0,05 |

**Mehrfachtest:** Holm über alle 8 Hauptvergleiche des Plans. Das sind Mittelwert sowie (a), (b) und (c) auf BTC,
dasselbe gepoolt auf X. In Stufe A zählen die vier fehlenden Werte als p = 1, die strengste Annahme wie bei H-003.

**Stufe B (P2-9, nur nach vollständig bestandener Stufe A und eigener Freigabe):**
- Gleich gewichtete Tagesrendite der drei Konten: P2-2 und P2-3, Holm über alle 8.
- Zusätzlich müssen mindestens 2 von 3 Werten einzeln einen besseren Sharpe als ihr Buy-and-hold **und** als ihren
  festen Anteil von 23 % haben.
- Der Benchmark (c) gilt dabei je Wert ebenfalls mit 23 %. Es gibt keine Anpassung je Wert.

**Status:** verworfen, nicht ausreichend bewertbar, vorläufig (Stufe A bestanden) oder belastbar (Stufe B bestanden),
wie in P2 definiert.

## 7. Schutz vor Datenleckage und Data-Snooping

- **Kein Vorgriff:**
  - Die Schwankung am Tag t nutzt nur Schlusskurse bis t.
  - Die Order folgt zur Eröffnung t+1 (`desired_exposures` nimmt den Wert des Vortags).
  - Eine Präfix-Invarianz-Prüfung (Rechnung auf abgeschnittenen Daten gleich) wird als Test geschrieben, bevor echte
    Daten angefasst werden.
- **Feste Daten:** Prüfsumme und Datenende 03.12.2026 sind festgelegt. Die Datei wird abgelehnt, wenn die Prüfsumme
  abweicht.
- **Gestufter Zugang:** Stufe B lädt X erst nach bestandener Stufe A. Das Abrufskript erlaubt dafür nur genau diese drei
  Werte, und das erst nach Freigabe.
- **Ein Blick je Stufe:** Jede weitere Rechnung auf denselben Daten zählt als Versuch. Nachbarn und Stresstests sind
  vorab festgelegt.
- **Vorher festgelegter Code:**
  - Der Prüfcode wird mit künstlichen Daten getestet und committet, bevor echte Daten gelesen werden.
  - Der Code-Stand steht im Ergebnis.
  - Vorhandene Ergebnisse werden nicht überschrieben.
- **Keine Rückwirkung:** Strategie A, Live, Paper und Risikogrenzen bleiben unverändert. Ein Ergebnis wird nicht
  automatisch übernommen.

## 8. Benötigte Entscheidungen

1. Freigabe dieses Prüfplans (nur Stufe A).
2. Notbremse in der Prüfung: **wie live** (Empfehlung) oder aus.
3. Stufe B bleibt wie bei H-003 eine eigene, spätere Freigabe.
