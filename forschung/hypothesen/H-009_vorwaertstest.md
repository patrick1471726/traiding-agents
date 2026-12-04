# H-009: Prospektiver Vorwärtstest Strategie A gegen festen Anteil 23 % (Prüfplan zur Freigabe, Fassung 4)

Stand 04.12.2026. **Freigegeben am 04.12.2026, unverändert** (`forschung/berichte/H-009_freigabe.md`). Vorher: Prüfplan zur abschließenden Freigabe. Frühere Fassungen sind in der
Git-Historie erhalten (Fassung 1 `a82dc52`, Fassung 2 `fe4496d`, Fassung 3 `2be3a8f`). Was sich geändert hat, steht in
`forschung/berichte/H-009_aenderungsbericht.md`. Der Freigabebericht steht in `forschung/berichte/H-009_freigabebericht.md`.

Es wurden keine Daten erhoben und keine Renditen berechnet. Es wurde nichts aktiviert, und auf `main` wurde nichts
geändert. Die Funding-Beobachtung ist Teil F. Sie ist festgelegt in `H-009_ergaenzung_funding.md` (Fassung 5) und bleibt
eine eigenständige Beobachtungsstudie.

## 0. Verbindliche Grenzen

- Live-, Paper- und Risikokonfiguration bleiben unverändert. Es gibt keine Orders, keine Derivatepositionen und keine
  Merges.
- Strategie A bleibt unverändert. H-003 bleibt endgültig „verworfen – P2-3 nicht bestanden“. H-009 ändert daran nichts.
- Es werden keine historischen BTC-Renditen ausgewertet. Daten vor dem 05.12.2026 dienen nur als Vorlauf der Indikatoren
  und für die bereits abgeschlossene Kalibrierung in Abschnitt 5.2. Aus ihnen wird keine Rendite berechnet.
- ETH, LTC und XRP bleiben unberührt. Der Tresor bleibt geschlossen.
- Kein Ergebnis wird automatisch übernommen.
- **Alle Kalibrierungen, Startwerte, Schwellen und Entscheidungsregeln stehen vor der Freigabe fest.** Sie sind als Code
  geschrieben und mit künstlichen Daten getestet (Abschnitt 12). **Nach der Freigabe wird nichts mehr kalibriert,
  geschätzt oder angepasst.**
- **Alle Regeln dieses Plans gelten ab Testbeginn unverändert.**

## 1. Hypothese

**Auf künftigen BTC/USD-Tagesdaten vom 05.12.2026 bis 04.12.2029 erzielt Strategie A (unverändert) nach allen Kosten
eine positive Nettoerwartung und einen höheren Sharpe als (a) Buy-and-hold und (c) der feste BTC-Anteil von 23 %, der
hier zugleich die vorab bestimmte gleiche mittlere Quote (b) ist. Außerdem ist ihr Timing besser als zufälliges
Timing.**

- **Begründung:**
  - In H-003 lag Strategie A auf den verbrauchten Daten bei Sharpe 1,55 gegenüber 1,30 für den festen Anteil. Der
    Unterschied war nicht signifikant (p 0,067).
  - Nur Daten, die es heute noch nicht gibt, können das klären.
- **Ehrliche Erwartung:**
  - Das 90-%-Intervall einer Sharpe-Differenz liegt nach 3 Jahren geschätzt bei etwa ±0,6.
  - Ein Vorsprung in der Größe von H-003 wäre damit wahrscheinlich nicht nachweisbar.

## 2. Die Variante

| Baustein | Festlegung (wie `forschung/referenzen/STRATEGIE_A.md`) |
|---|---|
| Trend | 8 Signale: SMA 50, 100, 150, 200; EMA 20/100, 50/200; Donchian 50/25, 100/50 |
| Schwankung | Faktor min(1; 0,5 ÷ σ20) |
| Bremse | Shock (×0,5 für 5 Tage nach −10 % an einem Tag oder −15 % in 3 Tagen) |
| Risiko | Höchstanteil 0,50, Band 0,05, Kauf- und Verkaufsschritt je 0,05, Tagesverlustgrenze 2 %, **Notbremse 30 % aktiv** (ohne manuelle Freigabe bleibt das Konto danach ohne Position), Mindestorder 5 |
| Konto | Startkapital 300, Gebühr 0,25 %, Slippage 0,05 % je Order. Nur Long, Spot |
| Ausführung | Entscheidung aus Kerzen bis t−1, Order zur Eröffnung t |
| Kontostart | 05.12.2026 zur Eröffnung, 100 % Bargeld. Aufbau in Schritten von höchstens 5 % je Tag, wie in H-003 |
| Code-Stand | Commit der Freigabe, ausgewertet in einem Git-Worktree dieses Commits mit `forschung/code/h009_auswertung.py`. Spätere Änderungen an `core/`, `agents/` oder `config.py` wirken nicht. Kontoführung über `h003_stufe_a.run_bot`, gegen `core/bot_backtest` auf Gleichheit getestet |

## 3. Daten und Renditedefinition

| Merkmal | Festlegung |
|---|---|
| Quelle | Bitstamp BTC/USD, Tageskerzen, Eröffnung 00:00 UTC |
| Prüfzeitraum | Kerzen 05.12.2026 bis 04.12.2029 einschließlich, also **1 096 Tage** |
| Kontorendite | **R_t = E_t ÷ E_{t−1} − 1**, E_t = Kontowert zum Schlusskurs der Kerze t, für t = 05.12.2026 … 04.12.2029. E am Schluss der letzten Kerze vor Beginn (04.12.2026) = 300 in bar. Die erste Rendite enthält also die erste Order samt Kosten. Gleiche Definition für A, alle Benchmarks, (d), Zufallsstrategien und Stresstests |
| Vorlauf | Kerzen vor dem 05.12.2026, nur für Indikatoren |
| Maßgeblicher Abruf | einmalig **frühestens am 06.12.2029** mit dem bestehenden manuellen Workflow `daten.yml` (dann ist auch die Kerze 05.12.2029 abgeschlossen, die Teil F braucht). Kerzen nach dem 04.12.2029 schneidet die Auswertung ab. Die Prüfsumme wird protokolliert. Fehlt die Kerze 04.12.2029, bricht die Auswertung ab |
| Sicherungsabruf | einmal beim 12-Monats-Zwischenstand, nur zur Sicherung und zum Vergleich. Maßgeblich ist der Endabruf |
| Lücken | Eine fehlende Kerze wird protokolliert, die Position bleibt über die Lücke unverändert, die folgende Rendite umfasst die Lücke. **Mehr als 21 fehlende Tage** (2 % von 1 096 = 21,92): „nicht ausreichend bewertbar“. Kein Wechsel der Kursquelle |
| Stichtag-Regel | Der Prüfzeitraum beginnt am 05.12.2026, auch bei späterer Freigabe. Bedingung: Der Plan wird unverändert freigegeben, und niemand hat die Kerzen ab 05.12.2026 angesehen. Wird der Plan danach inhaltlich geändert, beginnt der Zeitraum am Tag nach der Freigabe der Änderung und endet 3 Jahre später |
| Sichtbarkeit | **Das Repository ist öffentlich.** Kursdaten auf `daten-tag` und Workflow-Protokolle sind öffentlich einsehbar |

## 4. Benchmarks

### 4.1 Feste Vorgaben

| Benchmark | Festlegung |
|---|---|
| (a) Buy-and-hold | 100 % BTC, gekauft zur Eröffnung am 05.12.2026. Kosten einmal beim Kauf |
| (c) fester Anteil 23 % | gekauft zur Eröffnung am 05.12.2026. Zur Eröffnung jedes Tages auf genau 23 % zurückgesetzt, wenn der Anteil um mehr als 5 Prozentpunkte abweicht (`h003_stufe_a.constant_account`). Gleiche Kosten. Der Wert ist unveränderlich |

### 4.2 Gleiche mittlere Quote (b) und fester Anteil 23 % (c)

**Festlegung von (b):**
- q_b = mittlerer BTC-Anteil von Strategie A in H-003 Stufe A = **0,230823**. Quelle: Feld `mittlere_quote` in
  `forschung/ergebnisse/H-003/stufe_a.json`, Daten 24.04.2012–03.12.2026.
- Der Wert steht vor Testbeginn fest. Er wird nicht aus den Testjahren berechnet und nicht angepasst.

**Der feste 23-%-Benchmark (c) bleibt unverändert:**
- 0,23 mit Band 0,05 Prozentpunkte, Code `tagesbewertung.FESTER_ANTEIL = 0.23`, `FESTER_ANTEIL_BAND = 0.05`.
- Er wird für H-009 weder auf 23,082 % gesetzt noch sonst verändert.

**Abweichung von (b) zu (c):**
- absolut 0,082 Prozentpunkte, relativ 0,36 % der Quote, 1,6 % der Bandbreite von 5 Prozentpunkten.

**Warum (c) die Quote (b) ausreichend abbildet:**
1. **Der Sharpe hängt nicht von der Höhe eines festen Anteils ab.** Bei einem konstanten Anteil q ist die Tagesrendite
   q·r. Mittelwert und Streuung skalieren gleich, der Sharpe bleibt gleich. Unterschiede entstehen nur über
   - die Tage, an denen das Band eine Umschichtung auslöst (Schwellen 0,082 Prozentpunkte versetzt),
   - die dadurch minimal anderen Kosten.
2. **Größenordnung mit künstlichen Daten:**
   - 300 Pfade, 1 097 Tage, fette Ränder (t-Verteilung, 3 Freiheitsgrade), Tagesstreuung 3,5 %.
   - Absolute Sharpe-Differenz der beiden Konten: Median **0,00006**, 95-%-Quantil **0,025**, Höchstwert 0,090.
   - Das sind Zahlen zur Größenordnung, keine Marktdaten.
   - Die Auflösung des Tests liegt bei etwa ±0,6 (90-%-Intervall). Der typische Unterschied liegt um Größenordnungen
     darunter.
3. **Folgerung:**
   - Ein eigener Test gegen (b) wäre praktisch derselbe Test wie gegen (c).
   - (b) wird nicht getrennt getestet. Der Vergleich gegen (c) erfüllt P2-3 (b) mit vorab bestimmter Quote.
   - Holm läuft über 3 p-Werte: Mittelwert, (a), (c).

**Grenze:**
- Hält Strategie A in den Testjahren im Mittel deutlich mehr oder weniger als 23 %, ist (c) kein Vergleich mit gleicher
  Quote mehr.
- Das wird hingenommen, weil eine nachträgliche Anpassung ausgeschlossen ist.
- Der tatsächliche mittlere Anteil von A wird berichtet. Ebenso nachrichtlich der Sharpe eines 23,0823-%-Kontos, ohne
  Test.

### 4.3 Nur berichtet

- (d) **Trendfilter allein:** Zielanteil = Trend-Anteil der Kerze t−1 über denselben Risiko-Agenten (also × 0,5), ohne
  Schwankungsfaktor und Bremse.
- Kennzahlen je Kalenderjahr für A, (a) und (c).
- Der Paper-Betrieb auf Bitvavo wird **nicht** ausgewertet.

## 5. V-4: Zufallsstrategie, vollständig und reproduzierbar festgelegt

**Warum nicht die zyklische Verschiebung aus P2-4:**
- Eine zyklisch verschobene Positionsfolge setzt an Tag t Positionen ein, die erst aus späteren Kursen entstanden sind.
  Das ist Information aus der Zukunft.
- P2 selbst bleibt unverändert. P2-4 wurde auf BTC nie gerechnet.

### 5.1 Was V-4 prüft

V-4 prüft, ob das **Trend-Timing** von A besser ist als ein zufälliger Trend-Anteil mit derselben Verteilung und
Beharrlichkeit. Schwankungsfaktor, Bremse, Risiko-Agent, Umschichtung, Konto und Kosten bleiben identisch. Getestet wird
also gezielt der Trend-Baustein.

### 5.2 Kalibrierung: abgeschlossen vor der Freigabe

| Merkmal | Festlegung und Ergebnis |
|---|---|
| Code | `forschung/code/h009_kalibrierung.py` |
| Eingabe | Datei der H-003-Prüfung (BTC/USD Bitstamp, SHA-256 `74eff91f…d321209`, geprüft), geladen mit `h003_stufe_a.load` (Kerzen ab 04.12.2026 abgeschnitten) |
| Berechnet | nur u = `TrendAgent(MEMBERS).exposure_series(df)` und k = round(8·u). Abbruch bei NaN oder nicht ganzzahligem 8·u (trat nicht auf). **Keine Rendite, kein Kontowert, kein Sharpe** |
| Zeitraum | Kerzen 24.04.2012 bis 03.12.2026 einschließlich: **5 337 Kerzen, 5 336 Übergänge, keine Lücke**. Fassung 3 nannte 5 336 und 5 335; das war ein Zählfehler |
| Ergebnis | `forschung/ergebnisse/H-009/v4_kalibrierung.json` (ganzzahlig, mit Eingabe-SHA, Code-Commit und Python-Version) |
| Prüfsumme aller 9 999 Pfade | SHA-256 **`5e84b30af3526dda555d2582d294c597457a23fea151435d589117060f3d26a9`**. Die Auswertung bricht ab, wenn die Pfade davon abweichen |

**Startverteilung c (Häufigkeit der Stufen):**

| Stufe k | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|---|
| c_k | 1018 | 618 | 225 | 221 | 189 | 262 | 437 | 792 | 1575 |

**Übergänge C (Kerze d−1 → Kerze d):**

| von \ nach | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | Summe |
|---|---|---|---|---|---|---|---|---|---|---|
| **0** | 971 | 44 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 1017 |
| **1** | 43 | 522 | 42 | 6 | 3 | 2 | 0 | 0 | 0 | 618 |
| **2** | 4 | 43 | 148 | 20 | 6 | 4 | 0 | 0 | 0 | 225 |
| **3** | 0 | 7 | 25 | 165 | 18 | 5 | 1 | 0 | 0 | 221 |
| **4** | 0 | 1 | 4 | 15 | 132 | 30 | 6 | 1 | 0 | 189 |
| **5** | 0 | 1 | 2 | 11 | 22 | 184 | 38 | 4 | 0 | 262 |
| **6** | 0 | 0 | 1 | 3 | 6 | 28 | 335 | 59 | 5 | 437 |
| **7** | 0 | 0 | 1 | 0 | 2 | 6 | 49 | 692 | 42 | 792 |
| **8** | 0 | 0 | 0 | 0 | 0 | 3 | 8 | 36 | 1528 | 1575 |

Zeile 0 summiert sich auf 1 017 statt 1 018, weil die letzte Kerze (03.12.2026) Stufe 0 hat und keinen Nachfolger.

### 5.3 Ziehung (Code `forschung/code/h009_zufall.py`)

| Merkmal | Festlegung |
|---|---|
| Zufallsquelle | Python `random.Random(20261205)`, nur `random()`. Laut Python-Dokumentation („Notes on Reproducibility“) liefert `random()` bei gleichem Startwert über Python-Versionen dieselbe Folge. NumPy wird für Zufallszahlen **nicht** verwendet |
| Ziehungsregel | x = `random()`, m = int(x · Summe der Zeile), gewählt wird die erste Stufe mit kumulierter Zahl > m. Nur ganzzahlige Zähler |
| Reihenfolge | Simulation 1 bis 9 999. Je Simulation: eine Zufallszahl für den Start (aus c), dann 1 095 Zahlen für die Übergänge. Jeder Schritt verbraucht genau eine Zahl, auch in einer Zeile ohne Beobachtung; dort bleibt die Stufe gleich |
| Zeitbezug | Pfadstelle j gehört zur Kerze 04.12.2026 + j Tage (j = 0 … 1 095). Die Stufe der Kerze t−1 bestimmt wie bei A den Zielanteil zur Eröffnung t. Fehlt eine Kerze, gilt wie bei A die Stufe der letzten vorhandenen Kerze |
| Prüfbarkeit | Prüfsumme siehe 5.2. Festwerte für eine Testkonfiguration sind als Regressionstest festgeschrieben |

### 5.4 Position, Umschichtung, Kosten, Vorgriff

- **Zielanteil:** (k/8 × min(1; 0,5 ÷ σ20)) × Bremse, danach wie bei A × 0,5 im Risiko-Agenten. σ20 und Bremse kommen
  aus Kerzen bis t−1.
- **Gleichheit mit A ist getestet:** Setzt man statt des Zufallspfads die Stufen von A ein, entsteht exakt Strategie A
  (gleiche Orders, gleiche Renditen).
- **Umsetzung:** `run_bot` mit Band 5 Prozentpunkten, Kauf- und Verkaufsschritt je 5 %, Mindestorder 5,
  Tagesverlustgrenze 2 %, Notbremse 30 %, Order zur Eröffnung.
- **Kosten und Konto:** 0,25 % Gebühr und 0,05 % Slippage. Start am 05.12.2026 mit 300 in bar. Zielanteile vor diesem
  Tag werden für **alle** Varianten verworfen.
- **Kein Vorgriff:** Der Zufallsanteil hängt von keinem Kurs ab. c und C stammen nur aus Kerzen bis 03.12.2026. σ20 und
  Bremse nutzen nur Kerzen bis t−1. Ein Test prüft, dass spätere Kursänderungen keine frühere Rendite verändern.

### 5.5 p-Wert und Entscheidung

- **Prüfgröße:** Sharpe der Kontorenditen R_t im Prüfzeitraum (`tagesbewertung.sharpe`: Mittel ÷ Standardabweichung
  mit ddof 1, × √365), für A und jede Zufallsstrategie identisch.
- **Treffer:** T = Anzahl der Zufallsstrategien j mit Sharpe_j **≥** Sharpe_A. Ein Gleichstand zählt gegen A.
- **p-Wert:** **p = (T + 1) ÷ (9 999 + 1)**. Nur diese Formel gilt.
- **Entscheidung:** bestanden genau dann, wenn **p < 0,05**, also T ≤ 498 und p ≤ 0,0499. Verglichen wird der
  ungerundete Wert.
- V-4 steht außerhalb der Holm-Familie, wie P2-4.
- **Nur berichtet:** Median und 95-%-Quantil der Zufalls-Sharpes, mittlere Orderzahl und mittlerer Anteil der
  Zufallsstrategien gegenüber A, Monte-Carlo-Intervall (Abschnitt 7.2).

### 5.6 Was 9 999 Simulationen leisten und was nicht

**Korrektur gegenüber Fassung 3:** Dort stand, 9 999 Simulationen hielten das Fehlerniveau exakt ein. Das ist so nicht
richtig.

1. **Exaktheit hängt nicht an der Simulationszahl, sondern an der Austauschbarkeit.** Ein Monte-Carlo-Test hat nur dann
   ein bekanntes Fehlerniveau, wenn die Prüfgröße von A unter der Nullhypothese genauso verteilt ist wie die der
   Zufallsstrategien. Hier ist der Pfad von A aus Kursen gebildet und kein Zug aus der Markov-Kette. Die Annahme gilt
   deshalb nur näherungsweise. **Das wahre Fehlerniveau von V-4 ist unbekannt.** Es kann über oder unter 5 % liegen.
2. **Selbst bei Austauschbarkeit sind es 4,99 %, nicht 5 %.** Unter Austauschbarkeit ist der Rang von A unter den
   10 000 Werten gleichverteilt. Mit der Regel p < 0,05 (T ≤ 498) wird mit Wahrscheinlichkeit 499 ÷ 10 000 = **4,99 %**
   abgelehnt. Genau 5,00 % ergäbe nur die Regel p ≤ 0,05. Die Ganzzahligkeit von 0,05 · 10 000 = 500 spielt bei der
   Regel „<“ keine Rolle. Das ist als Test festgeschrieben.
3. **Was 9 999 tatsächlich verbessern:** die Übereinstimmung des berechneten p mit dem p bei unendlich vielen
   Simulationen. Die Monte-Carlo-Streuung bei p = 0,05 beträgt ±0,0022 (eine Standardabweichung) statt ±0,0069 bei
   1 000.

| Simulationen M | Streuung bei p = 0,05 | Fehlentscheid bei wahrem p = 0,045 | Größe unter Austauschbarkeit (Regel p < 0,05) |
|---|---|---|---|
| 1 000 | ±0,0069 | etwa 25 % | 50 ÷ 1 001 = 4,995 % |
| **9 999** | **±0,0022** | **etwa 1 %** | **499 ÷ 10 000 = 4,99 %** |

**Zur Grenze „4,9 %“:** Eine Grenze von 4,9 % gibt es in diesem Plan nicht. Die wirksame Grenze ist **p ≤ 0,0499
(4,99 %)**. Sie ist keine gewählte Schwelle, sondern der größte erreichbare p-Wert unter 0,05, weil p nur Vielfache von
1 ÷ 10 000 annehmen kann. Statistisch ist das sauber: Unter Austauschbarkeit liegt das Fehlerniveau bei 4,99 % ≤ 5 %. Die
strikte Regel „<“ wird beibehalten, weil alle P2-Hürden sie verwenden. Der Unterschied zu „≤“ beträgt 0,01 Prozentpunkte.
Die Tabelle zeigt auch: Das Niveau unter Austauschbarkeit ist bei 1 000 und 9 999 praktisch gleich. **Der Grund für
9 999 ist allein die geringere Monte-Carlo-Streuung**, nicht ein „exakteres“ Niveau.

**Rechenzeit:** Ein Probelauf auf künstlichen Kursen mit allen 9 999 Simulationen ist in Abschnitt 12 dokumentiert.

### 5.7 Grenzen von V-4

- **Markov-Kette erster Ordnung:** Sie trifft Häufigkeit und mittlere Verweildauer jeder Stufe. Längere Muster des
  echten Trend-Anteils trifft sie nicht. Die Zufallsstrategien können deshalb häufiger umschichten als A. Orderzahl und
  Anteil werden zur Kontrolle berichtet.
- **Austauschbarkeit nur näherungsweise** (5.6, Punkt 1). Ein bestandenes V-4 heißt: A schneidet besser ab als 95 % der
  Zufallsstrategien dieses Modells. Es ist kein exakter Fehlerbeweis.
- **Alternative** (blockweises Ziehen aus dem historischen Trend-Anteil) wird nicht verwendet: künstliche Sprünge an
  Blockgrenzen, schwerer prüfbar.

## 6. V-6: Probabilistic Sharpe Ratio gegen 0

### 6.1 Formel geprüft (`core/significance.py`)

- **PSR(SR*) = Φ( (SR̂ − SR*) · √(T − 1) ÷ √(1 − γ̂₃·SR̂ + (γ̂₄ − 1)/4 · SR̂²) )** nach Bailey und López de Prado (2012).
  - SR̂ = Mittel ÷ Standardabweichung der **täglichen** Renditen, nicht annualisiert. T = Anzahl der Tage.
  - γ̂₃ = Schiefe, γ̂₄ = Wölbung als **vierter standardisierter Moment (nicht Exzess)**; die Normalverteilung hat
    γ̂₄ = 3. Der Code rechnet `mean(z**4)`, also genau diese Größe. Die Formel ist damit richtig umgesetzt.
  - Kleiner Unterschied ohne praktische Bedeutung: SR̂ nutzt ddof 1, Schiefe und Wölbung ddof 0.
- **DSR-Schwelle:** SR* = √V · ( (1 − γ)·Φ⁻¹(1 − 1/N) + γ·Φ⁻¹(1 − 1/(N·e)) ), γ = 0,5772 (Bailey und López de Prado
  2014). V ist die Varianz der Sharpe-Schätzungen der Kandidaten, im selben Tagesmaßstab wie SR̂.

### 6.2 N = 1 ist faktisch eine PSR-Prüfung

- **Ja.** Bei N = 1 ist die Formel für SR* nicht definiert, denn Φ⁻¹(1 − 1/1) = Φ⁻¹(0) = −∞. Der Code setzt für N < 2
  SR* = 0. Das entspricht der Theorie: Das erwartete Maximum eines einzigen Kandidaten ohne Vorteil ist 0.
- Damit ist **DSR(N = 1) = PSR(0)**, rechnerisch identisch (als Test festgeschrieben). V geht nicht ein.
- **V-6 wird deshalb direkt als PSR(0) festgelegt:** `h009_statistik.psr0` ruft `significance.psr(x, 0.0)`. Die
  Bezeichnung „DSR“ entfällt für die Hürde.
- **Begründung für N = 1** (unverändert gegenüber Fassung 3): Der DSR korrigiert eine Auswahl unter Kandidaten auf
  **derselben** Stichprobe. Auf den neuen Daten wird nur die vorab festgelegte Strategie A bewertet. (d), die
  Zufallsstrategien und die 30 Rasterkandidaten werden nicht ausgewählt. Die 37 früheren Versuche fanden auf anderen
  Daten statt und verzerren den Sharpe von A auf neuen Daten nicht. Sie sind ein Grund zur zurückhaltenden Deutung,
  gehören aber nicht in die Formel.

### 6.3 Statistische Deutung von PSR(0)

- PSR(0) ist **keine Wahrscheinlichkeit dafür, dass A einen positiven Sharpe hat**, im Sinne einer
  Bayes-Wahrscheinlichkeit.
- Es ist eins minus dem einseitigen, asymptotischen p-Wert eines z-Tests von H0: SR ≤ 0. Der Standardfehler des Sharpe
  ist dabei um Schiefe und Wölbung korrigiert. **PSR(0) ≥ 0,95 bedeutet: dieser z-Test lehnt H0 zum Niveau 5 % ab.**
- **Annahmen:** unabhängige, gleich verteilte Tagesrenditen und große Stichprobe. Serielle Abhängigkeit wird **nicht**
  berücksichtigt.
- Grob nötig wäre nach 3 Jahren ein Jahres-Sharpe von etwa 0,95 (ohne Schiefe und Wölbung: 1,645 ÷ √3).

### 6.4 Verhältnis von V-6 zu V-2: kein unabhängiger Test

- **Dieselbe Nullhypothese:** Mittel ≤ 0 ist gleichbedeutend mit Sharpe ≤ 0.
- **Dieselben Daten, stark abhängige Prüfgrößen:** Beide steigen mit dem Stichprobenmittel. Die Ergebnisse sind daher
  **stark positiv korreliert und nicht unabhängig.** Es wird nicht so getan, als wären es zwei unabhängige Belege.
- **Eigenständiger Informationswert,** gering, aber vorhanden. Beide Verfahren fehlen an verschiedenen Stellen:

| | V-2 (Block-Bootstrap des Mittels) | V-6 (PSR gegen 0) |
|---|---|---|
| Serielle Abhängigkeit | berücksichtigt (Blöcke von 20 Tagen) | nicht berücksichtigt |
| Schiefe und Wölbung | nur implizit über die Stichprobe | ausdrücklich im Standardfehler |
| Verteilungsannahme | keine | asymptotische Normalität |
| Holm-Korrektur | ja (Familie mit V-3) | nein |

- V-6 schlägt also an, wenn das Mittel zwar nach dem Bootstrap signifikant ist, die Renditen aber so schief oder
  dickschwänzig sind, dass der Sharpe unsicherer ist, als das Mittel vermuten lässt. Das ist der einzige Fall, in dem
  V-6 eine andere Entscheidung bringt.
- **Fehlerniveau:** H-009 gilt nur als bestätigt, wenn **alle** Hürden bestehen. Eine weitere verpflichtende Bedingung
  kann das Gesamtfehlerniveau nicht erhöhen, nur die Teststärke senken. Deshalb ist keine zusätzliche Korrektur nötig.
- **Nur berichtet:** DSR mit N = 2 und N = 38. V stammt aus den 30 Rasterkandidaten (`h003_stufe_a.trial_sharpes`)
  auf dem Prüfzeitraum. Sie werden nicht einzeln berichtet und nicht ausgewählt.

## 7. Hürden und Entscheidungsregeln

### 7.1 Hürden

Die Hürden werden in dieser Reihenfolge geprüft. Bei der ersten nicht bestandenen wird abgebrochen. Code:
`h009_auswertung.auswerten`.

| Hürde | Verfahren | Bestanden, wenn |
|---|---|---|
| **V-1** Datenmenge (P2-1) | Zählung | höchstens 21 fehlende Tage und mindestens 30 Orders von A im Prüfzeitraum. Sonst „nicht ausreichend bewertbar“ |
| **V-2** Nettoerwartung (P2-2) | Kreis-Blockbootstrap der R_t von A. **Block 20, 9 999 Ziehungen, Startwert 2026120502.** T₂ = #{m* − m̂ ≥ m̂}, p₂ = (T₂ + 1) ÷ 10 000 | Holm-korrigiertes p₂ < 0,05 |
| **V-3** Benchmarks (P2-3) | gepaarter Kreis-Blockbootstrap (gleiche Tage für A und Benchmark) der Sharpe-Differenz. **Block 20, 9 999 Ziehungen, Startwerte 2026120503 (gegen a) und 2026120504 (gegen c).** T = #{d* − d̂ ≥ d̂}, p = (T + 1) ÷ 10 000 | beide Holm-korrigierten p < 0,05 |
| Holm | über genau **3 p-Werte**: p₂, p₃a, p₃c (`tagesbewertung.holm`), gemeinsam berechnet | |
| **V-4** Zufallstiming | Abschnitt 5: 9 999 Simulationen, Startwert 20261205 | p < 0,05 (T ≤ 498) |
| **V-5** Kosten und Verzögerung (P2-5) | Kosten (Gebühr und Slippage) × 1,5 und × 2, außerdem Zielanteil 1 Tag später; Buy-and-hold mit denselben Kosten | in allen drei Fällen Mittel > 0 und Sharpe ≥ Buy-and-hold (Punktschätzungen) |
| **V-6** PSR (P2-7) | PSR(0) der täglichen R_t von A | PSR(0) ≥ 0,95 |

**Bootstrap-Verfahren (`forschung/code/h009_statistik.py`):**
- Zufallsquelle Python `random.Random(Startwert)`, nur `random()`. NumPy wird nur zum Rechnen verwendet.
- Je Ziehung ⌈1 096 ÷ 20⌉ = 55 Blockstarts s = int(random() · n). Jeder Block umfasst die Tage s, s+1, … s+19,
  über das Ende hinaus wieder vom Anfang (Kreis). Die Folge wird auf n Tage gekürzt.
- **Zentrierung:** Die Bootstrap-Verteilung wird um den beobachteten Wert verschoben, damit sie die Nullhypothese
  darstellt. Gezählt wird, wie oft die verschobene Größe den beobachteten Wert erreicht.
- **Neu gegenüber Fassung 3:** 9 999 statt 5 000 Ziehungen, fester Startwert je Test, Python- statt NumPy-Zufallszahlen
  (wegen der zugesicherten Wiederholbarkeit, wie bei V-4).
- **Grenze:** Ein Bootstrap-p ist eine Näherung und kein exakter Test. Die Formel (T + 1) ÷ (B + 1) ist eine übliche,
  leicht vorsichtige Schreibweise und begründet keine Exaktheit.

### 7.2 Monte-Carlo-Fehler und Ergebnisse nahe der Schwelle

**Grundsatz:** Entschieden wird ausschließlich über den einen, mit festem Startwert und fester Ziehungszahl berechneten
p-Wert. Der Monte-Carlo-Fehler wird berichtet und kenntlich gemacht, aber er verschiebt keine Schwelle.

**Warum das statistisch vertretbar ist:**
- Bei einem Monte-Carlo-Test hebt die Zufälligkeit der Simulation das Fehlerniveau nicht an. Die Formel (T + 1) ÷ (M + 1)
  berücksichtigt die endliche Simulationszahl bereits (Barnard 1963, Dufour 2006). Unter Austauschbarkeit bleibt das
  Niveau bei höchstens 5 %, für jedes M.
- Der Monte-Carlo-Fehler kostet nur Teststärke und Übereinstimmung mit dem „idealen“ p. Beides ist bei 9 999 klein.
- Eine strengere Regel, zum Beispiel „obere Intervallgrenze < 0,05“, würde das Niveau nicht verbessern, sondern nur die
  Teststärke senken. Sie wird deshalb nicht verwendet.

**Feste Regeln für alle Monte-Carlo- und Bootstrap-Tests (V-2, V-3, V-4, Teil F1):**
1. **Keine Wiederholung** mit anderem Startwert, **keine zusätzlichen Ziehungen**, kein Wechsel des Verfahrens, auch
   nicht knapp an der Schwelle. Das schließt ein nachträgliches Nachrechnen bis zu einem gewünschten Ergebnis aus.
2. **Keine Rundung vor dem Vergleich.**
3. **Monte-Carlo-Intervall wird berichtet:** 99-%-Clopper-Pearson-Intervall für T ÷ M, also das p bei unendlich vielen
   Ziehungen.
4. **Kennzeichnung „grenznah“:**
   - V-4 und F1: wenn das Intervall die Schwelle 0,05 enthält. Bei 9 999 Simulationen gilt das für T = 445 … 557, also
     p = 0,0446 … 0,0558.
   - V-2 und V-3: wenn sich die Holm-Entscheidung ändern würde, falls alle drei Roh-p am unteren oder am oberen Rand
     ihres Intervalls lägen. Holm ist in jedem Roh-p monoton, daher genügen diese beiden Rechnungen.
5. **Folge von „grenznah“:** Der Status bleibt, wie er nach Regel 1 entschieden ist. Im Bericht steht dann zum Beispiel
   „V-3 bestanden (grenznah)“. Ein grenznah bestandenes Ergebnis wird ausdrücklich als schwacher Beleg gedeutet.
6. **Keine Kennzeichnung** bei V-1, V-5 und V-6. Sie enthalten keinen Zufall.

**Status:**
- „bestätigt auf neuen Daten“
- „nicht bestätigt – V-x nicht bestanden“
- „nicht ausreichend bewertbar“

Es wird nichts automatisch übernommen.

**Nicht angewendet:**
- P2-6 Phasen: nur Bericht je Kalenderjahr.
- P2-8 Nachbarn: Auf neuen Daten wird nichts gewählt.
- P2-9 entfällt: H-009 ist selbst die Bestätigung.

## 8. Zeitplan

| Zeitpunkt | Inhalt |
|---|---|
| **vor der Freigabe (erledigt)** | V-4-Kalibrierung, Pfad-Prüfsumme, Statistikverfahren, Auswertungscode `h009_auswertung.py`, F1-Auswertung `funding_auswertung.py`, alle Tests mit künstlichen Daten, Probelauf in voller Größe. **Nach der Freigabe wird nichts mehr kalibriert** |
| frühestens 05.12.2027 | 12-Monats-Zwischenstand mit `h009_auswertung.zwischenstand`, nur beschreibend: Abdeckung, Nettorendite, Sharpe, größter Rückgang von A, (a) und (c). Keine Tests, keine Statusänderung, kein Abbruch, keine Änderung. **Keine Funding-Zustände** |
| frühestens 06.12.2029 | Endabruf, `h009_auswertung.py` im Worktree des Freigabe-Commits, Bericht `forschung/berichte/H-009_vorwaertstest.md`, committet |
| danach | Funding-Auswertung (Teil F) mit `funding_auswertung.py`, eigener Bericht |

## 9. Versuchsregister für die künftigen Daten

| Rechnung | Rolle | zählt als |
|---|---|---|
| Strategie A gegen (a) und (c) | Hauptprüfung | 1 Versuch, Familie H-009 |
| (d) Trendfilter allein | nur Bericht | 1 Versuch |
| 9 999 Zufallsstrategien (V-4) | Nullverteilung | kein Versuch, keine Auswahl |
| 30 Rasterkandidaten | nur Eingangsgröße V für die nachrichtlichen DSR-Werte (N = 2, 38) | kein Versuch, nicht berichtet |
| F1 Funding | eigene Studie | 1 Versuch, eigene Familie |

Jede weitere Rechnung auf Daten ab 05.12.2026 zählt als neuer Versuch und braucht eine Freigabe.

## 10. Teil F (Kurzfassung)

- **Quelle:** Binance BTCUSDT-Perpetual, öffentliche API, ab Beobachtungsbeginn (frühestens 05.12.2026).
- **Signal:**
  - Tageswert = Summe der Abrechnungen eines vollständigen UTC-Tages, sonst fehlend.
  - Signal = Mittel der **gültigen** Tageswerte aus t−30 … t−1, geteilt durch ihre Anzahl, mindestens 27.
  - „Erhöht“ bedeutet über 0,06 % je Tag.
- **Test:** einseitig, Kreis-Blockbootstrap mit Block 30, **9 999 Ziehungen, Startwert 2026120510**, gleiche Regeln
  wie 7.2, eigene Familie.
- **Reihenfolge:** Ausgewertet wird erst nach dem committeten H-009-Bericht. Teil F ist kein Bestandteil des H-009-Status.
- **Ablage:** in einem **eigenen privaten Repository** mit getrennten Rechten für Abruf (nur Lesen) und Ablage (nur
  dieses Repository). Im Handels-Repository und auf dessen `main` wird nichts geändert.
- **Workflow:** liegt nur als inaktiver Entwurf vor. Einzelheiten in der Ergänzung, Fassung 5.

## 11. Benötigte Entscheidungen und Freigaben

1. **Dieser Plan (Fassung 4)** einschließlich:
   - V-6 = PSR(0), also N = 1,
   - fester Quote (b) = 0,230823, getestet über den unveränderten 23-%-Benchmark,
   - V-2 und V-3 mit 9 999 Ziehungen und festen Startwerten,
   - V-4 mit der abgeschlossenen Kalibrierung und der Pfad-Prüfsumme aus 5.2,
   - Entscheidungsregeln aus 7.2,
   - Stichtag-Regel.
2. **Ergänzung F, Fassung 5.**
3. **Später und getrennt, jeweils mit deiner ausdrücklichen Zustimmung:**
   - Anlegen des privaten Repositorys
   - Übertragung von Code und Workflow
   - Verbindungstest
   - Aktivierung

Eine Kalibrierung ist nach der Freigabe nicht mehr vorgesehen und nicht zulässig.

## 12. Festwerte und Nachweise vor der Freigabe

| Größe | Wert | Ort |
|---|---|---|
| Prüfzeitraum | 05.12.2026 – 04.12.2029, 1 096 Tage | `h009_auswertung.START`, `ENDE`, `TAGE` |
| Fehlende Tage höchstens | 21 | `MAX_FEHLEND` |
| Orders mindestens | 30 | `MIN_ORDERS` |
| Benchmark (c) | 0,23, Band 0,05 | `tagesbewertung.FESTER_ANTEIL`, `FESTER_ANTEIL_BAND` |
| (b) nur Bericht | 0,230823, Band 0,05 | `h009_auswertung.auswerten` |
| Bootstrap | Block 20, 9 999 Ziehungen | `h009_statistik.BLOCK`, `ZIEHUNGEN` |
| Startwerte | V-2 2026120502, V-3a 2026120503, V-3c 2026120504, V-4 20261205, F1 2026120510 (Block-60-Bericht 2026120511) | `h009_statistik.SEEDS`, `h009_zufall.SEED` |
| Holm | 3 p-Werte, α = 0,05 | `h009_statistik.holm_mit_grenzen` |
| V-4 | 9 999 Simulationen, p < 0,05, Pfad-Prüfsumme `5e84b30a…3d26a9` | `h009_zufall`, `v4_kalibrierung.json` |
| V-5 | Kosten × 1,5, × 2; 1 Tag später | `h009_auswertung.STRESS` |
| V-6 | PSR(0) ≥ 0,95 | `h009_statistik.PSR_SCHWELLE` |
| Monte-Carlo-Intervall | 99 %, Clopper-Pearson | `h009_statistik.MC_NIVEAU` |
| DSR nur Bericht | N = 2 und N = 38 | `h009_auswertung.DSR_NUR_BERICHT` |
| Rechenumgebung | Python 3.13.18, NumPy 2.5.3, pandas 3.0.5 (Stand der Tests und der Kalibrierung) | Endauswertung in einer Umgebung mit genau diesen Versionen. Sind sie 2029 nicht installierbar, gelten die nächstliegenden; die Abweichung wird berichtet. Die Zufallspfade sichert die Prüfsumme unabhängig davon ab |

**Tests mit künstlichen Daten** (`tests/test_h009_statistik.py`, `tests/test_h009_auswertung.py`,
`tests/test_h009_zufall.py`, `tests/test_funding_auswertung.py`): Festwerte, Regressionswerte der Ziehungen,
p-Formeln, Grenze T ≤ 498, Größe 4,99 % unter Austauschbarkeit, Clopper-Pearson-Intervall, Grenzkennzeichnung, PSR(0) =
DSR(N = 1), Gleichheit der Zufallsstrategie mit A bei A-Pfad, kein Vorgriff, Kontostart in bar, Hürdenreihenfolge,
V-1-Abbruch, Abbruch bei falscher Pfad-Prüfsumme und bei fehlender Kerze 04.12.2029, Zwischenstand ohne Tests,
Wiederholbarkeit. Ergebnisse und Probelauf: `forschung/berichte/H-009_freigabebericht.md`.
