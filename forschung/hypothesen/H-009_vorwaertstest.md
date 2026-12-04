# H-009: Prospektiver Vorwärtstest Strategie A gegen festen Anteil 23 % (Prüfplan zur Freigabe, Fassung 3)

Stand 04.12.2026. **Prüfplan zur abschließenden Freigabe, noch nicht freigegeben.** Frühere Fassungen sind in der Git-Historie
erhalten (Fassung 1 `a82dc52`, Fassung 2 `fe4496d`). Was sich geändert hat, steht in `forschung/berichte/H-009_aenderungsbericht.md`.

Es wurden keine Daten geladen und keine Renditen berechnet. Es wurde nichts aktiviert, und auf `main` wurde nichts
geändert. Die Funding-Beobachtung ist Teil F. Sie ist festgelegt in `H-009_ergaenzung_funding.md` (Fassung 4) und bleibt
eine eigenständige Beobachtungsstudie.

## 0. Verbindliche Grenzen

- Live-, Paper- und Risikokonfiguration bleiben unverändert. Es gibt keine Orders, keine Derivatepositionen und keine
  Merges.
- Strategie A bleibt unverändert. H-003 bleibt endgültig „verworfen – P2-3 nicht bestanden“. H-009 ändert daran nichts.
- Es werden keine historischen BTC-Renditen ausgewertet. Daten vor dem 05.12.2026 dienen nur als Vorlauf der Indikatoren
  und für die vorab festgelegten Eingangsgrößen in Abschnitt 4 und 5. Aus ihnen wird keine Rendite berechnet.
- ETH, LTC und XRP bleiben unberührt. Der Tresor bleibt geschlossen.
- Kein Ergebnis wird automatisch übernommen.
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
| Code-Stand | Commit der Freigabe, ausgewertet in einem Git-Worktree dieses Commits. Spätere Änderungen an `core/`, `agents/` oder `config.py` wirken nicht. Umsetzung über `h003_stufe_a.run_bot`, gegen `core/bot_backtest` auf Gleichheit getestet |

## 3. Daten

| Merkmal | Festlegung |
|---|---|
| Quelle | Bitstamp BTC/USD, Tageskerzen, Eröffnung 00:00 UTC |
| Prüfzeitraum | r_t = Eröffnung t+1 ÷ Eröffnung t − 1 für t = 05.12.2026 bis 04.12.2029, also 1 096 Tage |
| Vorlauf | Kerzen vor dem 05.12.2026, nur für Indikatoren und die festen Eingangsgrößen aus Abschnitt 4 und 5 |
| Abruf | einmalig nach dem 05.12.2029 mit dem bestehenden manuellen Workflow `daten.yml`. Kerzen danach werden abgeschnitten. Die Prüfsumme wird protokolliert |
| Sicherungsabruf | einmal beim 12-Monats-Zwischenstand, nur zur Sicherung und zum Vergleich. Maßgeblich ist der Endabruf |
| Lücken | Einzelne fehlende Kerzen werden protokolliert, die Position bleibt über die Lücke unverändert. Bei mehr als 2 % fehlenden Tagen: „nicht ausreichend bewertbar“. Kein Wechsel der Kursquelle |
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
   - Die Auflösung des Tests liegt bei etwa ±0,6 (90-%-Intervall). Der typische Unterschied liegt also um Größenordnungen
     darunter, auch der seltene Höchstwert ist klein.
   - Diese Streuung stammt allein aus der Zufälligkeit der Band-Tage. Sie steckt in jedem Band-Benchmark, auch in (c).
3. **Folgerung:**
   - Ein eigener Test gegen (b) wäre praktisch derselbe Test wie gegen (c).
   - (b) wird nicht getrennt getestet. Der Vergleich gegen (c) erfüllt P2-3 (b) mit vorab bestimmter Quote.
   - Holm läuft über 3 p-Werte: Mittelwert, (a), (c).

**Grenze:**
- Hält Strategie A in den Testjahren im Mittel deutlich mehr oder weniger als 23 %, ist (c) kein Vergleich mit gleicher
  Quote mehr.
- Das wird hingenommen, weil eine nachträgliche Anpassung ausgeschlossen ist.
- Der tatsächliche mittlere Anteil von A wird berichtet. Ebenso nachrichtlich der Sharpe eines 23,082-%-Kontos, ohne Test.

### 4.3 Nur berichtet

- (d) **Trendfilter allein:** Anteil = Trend-Anteil × 0,5 über denselben Risiko-Agenten, ohne Schwankungsfaktor und
  Bremse.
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

### 5.2 Kalibrierung: Startverteilung und Übergänge

| Merkmal | Festlegung |
|---|---|
| Eingabe | Datei der H-003-Prüfung (BTC/USD Bitstamp, SHA-256 `74eff91f…d321209`), geladen mit `h003_stufe_a.load` (Prüfsumme geprüft, Kerzen ab 04.12.2026 abgeschnitten) |
| Trend-Anteil | u = `TrendAgent(MEMBERS).exposure_series(df)`, Stufe k = round(8·u). Alle 8 Signale sind ja/nein, also k ∈ {0, …, 8}. Tritt ein anderer Wert oder NaN auf, wird abgebrochen und dir berichtet |
| Zeitraum | Kerzen vom 24.04.2012 bis 03.12.2026 einschließlich, also 5 336 Kerzen und 5 335 Übergänge |
| Startverteilung π | **ganzzahlige** Häufigkeiten c_k der Stufen über diese Kerzen |
| Übergänge P | **ganzzahlige** Zählungen C[k][l] aller Paare (Kerze d−1 → Kerze d) in diesem Zeitraum |
| Keine Rendite | Es wird keine Rendite berechnet, nur das Signal |
| Ablage | c und C als Ganzzahlen in `forschung/ergebnisse/H-009/v4_kalibrierung.json`, mit Eingabe-SHA, Code-Commit und Python-Version. Committet **vor** jedem Abruf von Kerzen ab 05.12.2026 |

### 5.3 Ziehung (Code `forschung/code/h009_zufall.py`, Tests `tests/test_h009_zufall.py`)

| Merkmal | Festlegung |
|---|---|
| Zufallsquelle | Python `random.Random(20261205)`. Laut Python-Dokumentation („Notes on Reproducibility“) liefert `random()` bei gleichem Startwert über Python-Versionen dieselbe Folge. NumPy wird bewusst **nicht** verwendet, weil dessen `Generator` keine solche Garantie über Versionen gibt |
| Ziehungsregel | x = `random()`, m = int(x · Summe der Zeile), gewählt wird die erste Stufe mit kumulierter Zahl > m. Gerechnet wird nur mit den ganzzahligen Zählern, ohne gerundete Wahrscheinlichkeiten |
| Reihenfolge | Simulation 1 bis 9 999. Je Simulation: eine Zufallszahl für den Start (aus c), dann 1 095 Zahlen für die Übergänge. Jeder Schritt verbraucht genau eine Zahl, auch in einer Zeile ohne Beobachtung; dort bleibt die Stufe gleich |
| Zeitbezug | Der Pfad belegt die Kerzen 04.12.2026 bis 03.12.2029. Die Stufe der Kerze t−1 bestimmt wie bei A den Zielanteil zur Eröffnung t |
| Prüfbarkeit | SHA-256 über alle 9 999 Pfade im Ergebnis. Festwerte für eine Testkonfiguration sind als Regressionstest festgeschrieben |

### 5.4 Position, Umschichtung, Kosten, Vorgriff

- **Zielanteil:** k/8 × min(1; 0,5 ÷ σ20) × Bremse × 0,5. σ20 und Bremse kommen aus Kerzen bis t−1, wie bei A.
- **Umsetzung:** `TradingBot` mit einem Trend-Agenten, dessen einziges Mitglied den Zufallsanteil liefert. Ausführung über
  `run_bot`:
  - Band 5 Prozentpunkte, Kauf- und Verkaufsschritt je 5 %,
  - Mindestorder 5, Tagesverlustgrenze 2 %, Notbremse 30 %,
  - Order zur Eröffnung.
- **Kosten und Konto:** 0,25 % Gebühr und 0,05 % Slippage. Start am 05.12.2026 mit 300 in bar. Zielanteile vor diesem
  Tag werden für **alle** Varianten (A, Benchmarks, Zufall) verworfen.
- **Kein Vorgriff:**
  - Der Zufallsanteil hängt von keinem Kurs ab.
  - c und C stammen nur aus Kerzen bis 03.12.2026.
  - σ20 und Bremse nutzen nur Kerzen bis t−1.

### 5.5 Auswertung

- **Maßstab:** Sharpe der täglichen Kontorenditen im Prüfzeitraum, für A und jede Zufallsstrategie identisch berechnet
  (`tagesbewertung.sharpe`, ×√365).
- **p-Wert:** p = (Anzahl{Sharpe(R_j) ≥ Sharpe(A)} + 1) ÷ 10 000. Ein Gleichstand zählt gegen A. **Bestanden bei
  p < 0,05**, also höchstens 498 Treffer.
- V-4 steht außerhalb der Holm-Familie, wie P2-4.
- **Nur berichtet:** Median und 95-%-Quantil der Zufalls-Sharpes, mittlere Orderzahl und mittlerer Anteil der
  Zufallsstrategien gegenüber A.

### 5.6 Reichen die Simulationen?

**Ergebnis: 1 000 reichen nicht sicher. Festgelegt werden 9 999.**

| Simulationen M | Monte-Carlo-Streuung bei p = 0,05 | Fehlentscheid bei wahrem p = 0,045 | α·(M+1) |
|---|---|---|---|
| 1 000 | ±0,0069 | etwa 25 % | 50,05 (nicht ganzzahlig) |
| **9 999** | **±0,0022** | **etwa 1 %** | **500 (ganzzahlig)** |

- **Exaktes Fehlerniveau:** Ist α·(M+1) ganzzahlig, hält ein solcher Simulationstest das Fehlerniveau genau ein, sofern A
  unter der Nullhypothese mit den Zufallsstrategien austauschbar ist. Ein Test mit künstlichen Zahlen bestätigt das.
- **Fehlentscheide:** Bei M = 1 000 würde ein wahres p von 0,045 in etwa jedem vierten Lauf als „nicht bestanden“
  gewertet. Das ist für eine einmalige Entscheidung zu unsicher. Bei 9 999 liegt dieser Fehler bei etwa 1 %.
- **Rechenzeit:** Ein Kontolauf über 1 500 künstliche Tage dauerte hier 0,05 s. 9 999 Läufe brauchen also grob
  10 Minuten.

### 5.7 Grenzen von V-4

- **Markov-Kette erster Ordnung:**
  - Sie trifft die Häufigkeit und die mittlere Verweildauer jeder Stufe genau.
  - Längere Muster des echten Trend-Anteils trifft sie nicht, etwa monatelange Phasen zwischen 6/8 und 8/8.
  - Die Zufallsstrategien können deshalb etwas häufiger umschichten als A. Orderzahl und Anteil werden zur Kontrolle
    berichtet.
- **Austauschbarkeit gilt nur näherungsweise.** Das exakte Fehlerniveau setzt voraus, dass der Pfad von A unter der
  Nullhypothese wie ein Zufallspfad behandelt werden kann. Bei einem deterministisch aus Kursen gebildeten Signal ist das
  nur annähernd erfüllt.
- **Mögliche Alternative:** Blockweises Ziehen aus dem historischen Trend-Anteil (2012–2026). Das erhält längere Muster,
  erzeugt aber künstliche Sprünge an den Blockgrenzen. Ich empfehle bei der Markov-Kette zu bleiben, weil sie einfacher
  und vollständig prüfbar ist.

## 6. V-6: Deflated Sharpe Ratio, Vergleich N = 1, 2 und 38

### 6.1 Rechnung (`core/significance.py`)

- **PSR:** PSR(SR*) = Φ( (SR̂ − SR*) · √(T − 1) ÷ √(1 − γ₃·SR̂ + (γ₄ − 1)/4 · SR̂²) )
- **Schwelle:** SR* = √V · ( (1 − γ)·Φ⁻¹(1 − 1/N) + γ·Φ⁻¹(1 − 1/(N·e)) ), mit γ = 0,5772
- Für N < 2 setzt der Code SR* = 0.

| N | SR* (je Tag) | Bedeutung | erforderlicher Jahres-Sharpe, hypothetisch* |
|---|---|---|---|
| **1** | **0** | DSR = PSR gegen 0: Ist der wahre Sharpe von A größer als null? | etwa **0,95** |
| 2 | 0,52·√V | Ist A besser als das erwartete Maximum zweier Varianten ohne Vorteil? | etwa 1,11 |
| 38 | 2,17·√V | Ist A besser als das erwartete Maximum von 38 Varianten ohne Vorteil? | etwa 1,60 |

\* Annahme √V = 0,30 jährlich, 3 Jahre, ohne Schiefe und Wölbung. Das ist nur eine Veranschaulichung, keine Datenaussage.

### 6.2 Welche Zahl ist richtig? Begründung aus der Testmethodik

- **Was N zählt:** Der DSR korrigiert die Verzerrung, die entsteht, wenn **das berichtete Ergebnis als bestes von N
  Kandidaten auf derselben Stichprobe ausgewählt** wird. N ist die Zahl der Kandidaten, unter denen auf diesen Daten
  ausgewählt wird oder werden könnte. Es ist nicht die Zahl aller Rechnungen im Projekt.
- **Was in H-009 auf den neuen Daten geschieht:**
  - Bewertet wird **ausschließlich Strategie A**, die vor Testbeginn festgelegt ist.
  - (d) Trendfilter wird nur berichtet. Er kann nach den Regeln dieses Plans nie zum Ergebnis von H-009 werden, auch wenn
    er besser abschneidet.
  - Die 9 999 Zufallsstrategien bilden nur die Nullverteilung von V-4.
  - Die 30 Rasterkandidaten liefern nur die Streuung V für die nachrichtlichen Werte.
  - Unter keiner dieser Rechnungen wird ausgewählt.
- **Daraus folgt N = 1.** Es gibt keine Auswahl auf den neuen Daten, also keine Auswahlverzerrung, die zu korrigieren
  wäre.
- **Warum nicht N = 2:**
  - In der letzten Fassung hatte ich N = 2 empfohlen. Dabei habe ich den Bericht über (d) mit einer Auswahl verwechselt.
  - (d) zählt im **Versuchsregister** als Rechnung auf diesen Daten. Das Register ist Buchführung für **spätere**
    Bewertungen: Wollte jemand später (d) oder eine andere Variante auf diesen Daten bewerten, müsste dort mit N ≥ 2
    gerechnet werden.
  - Für die heutige, vorab festgelegte Prüfung von A ist (d) kein Kandidat.
  - N = 2 wäre also nicht „etwas vorsichtiger“, sondern ebenso falsch formuliert wie N = 38, nur weniger stark.
- **Warum nicht N = 38:**
  - Die 37 Versuche fanden auf der alten Stichprobe statt. Ihr Rauschen ist von dem der neuen Daten unabhängig.
  - Der Sharpe von A auf neuen Daten ist unverzerrt.
  - N = 38 testete gegen 38 Auswahlversuche, die auf diesen Daten nie stattfanden. Das echte Fehlerniveau läge weit
    unter 5 %, und die Teststärke sänke ohne Grund.
  - Die 37 Versuche sind Grund genug, ein positives Ergebnis zurückhaltend zu **deuten**. Für die Formel sind sie
    nicht die richtige Größe.

### 6.3 Folge für V-6

- **V-6 = DSR mit N = 1, also PSR gegen 0, Anforderung ≥ 0,95.**
- **Ehrliche Einordnung:**
  - Mit N = 1 prüft V-6 dieselbe Frage wie V-2 (wahrer Sharpe bzw. Mittelwert > 0).
  - V-2 nutzt einen Bootstrap ohne Verteilungsannahme. V-6 ist eine parametrische Gegenprobe, die Schiefe und Wölbung
    berücksichtigt.
  - V-6 wird als zusätzliche Bedingung beibehalten. Er kann ein Bestehen nur verhindern, nie erleichtern; deshalb ist
    keine weitere Korrektur nötig.
- **Nur berichtet, ohne Hürde:** DSR mit N = 2 und N = 38. Damit sind die 37 historischen Versuche offen ausgewiesen.
  V stammt aus den 30 Rasterkandidaten (`h003_stufe_a.trial_sharpes`) auf dem Prüfzeitraum. Sie werden nicht einzeln
  berichtet und nicht ausgewählt.
- **Entscheidung:** bei dir, vor der Freigabe. Meine Empfehlung ist N = 1, begründet in 6.2.

## 7. Hürden

Die Hürden werden in dieser Reihenfolge geprüft. Bei der ersten nicht bestandenen wird abgebrochen.

| Hürde | Anforderung |
|---|---|
| **V-1** Datenmenge (P2-1) | 3 Jahre, mindestens 30 Orders von A, höchstens 2 % fehlende Tage. Sonst „nicht ausreichend bewertbar“ |
| **V-2** Nettoerwartung (P2-2) | mittlere Tagesrendite nach Kosten > 0. Kreis-Blockbootstrap mit Block 20 und 5 000 Ziehungen. Holm-korrigiert p < 0,05 |
| **V-3** Benchmarks (P2-3) | Sharpe-Differenz gegen (a) und (c), gepaarter Kreis-Blockbootstrap mit Block 20 und 5 000 Ziehungen, einseitig. **Holm über 3 p-Werte** (V-2, (a), (c)), jeder korrigiert < 0,05 |
| **V-4** Zufallstiming | Abschnitt 5: 9 999 Simulationen, p < 0,05 |
| **V-5** Kosten und Verzögerung (P2-5) | Kosten × 1,5, × 2 und 1 Tag später: Nettoerwartung > 0 und Sharpe ≥ Buy-and-hold (Punktschätzung) |
| **V-6** PSR (P2-7) | DSR mit N nach 6.3 (Empfehlung N = 1) ≥ 0,95 |

**Nicht angewendet:**
- P2-6 Phasen: nur Bericht je Kalenderjahr.
- P2-8 Nachbarn: Auf neuen Daten wird nichts gewählt.
- P2-9 entfällt: H-009 ist selbst die Bestätigung.

**Status:**
- „bestätigt auf neuen Daten“
- „nicht bestätigt – V-x nicht bestanden“
- „nicht ausreichend bewertbar“

Es wird nichts automatisch übernommen.

## 8. Zeitplan

| Zeitpunkt | Inhalt |
|---|---|
| nach Freigabe | Kalibrierung c und C für V-4 (Abschnitt 5.2), Auswertungscode `h009_auswertung.py` mit Tests auf künstlichen Daten. Die Ziehung `h009_zufall.py` ist schon fertig und getestet. Committet **vor** jedem Abruf von Kerzen ab 05.12.2026 |
| frühestens 05.12.2027 | 12-Monats-Zwischenstand, nur beschreibend: Abdeckung, Nettorendite, Sharpe, größter Rückgang von A, (a) und (c). Keine Tests, keine Statusänderung, kein Abbruch, keine Änderung. **Keine Funding-Zustände** |
| frühestens 05.12.2029 | Endabruf, V-1 bis V-6, Bericht `forschung/berichte/H-009_vorwaertstest.md`, committet |
| danach | Funding-Auswertung (Teil F), eigener Bericht |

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
- **Test:** einseitig, Block-Bootstrap mit Block 30, eigene Familie.
- **Reihenfolge:** Ausgewertet wird erst nach dem committeten H-009-Bericht. Teil F ist kein Bestandteil des H-009-Status.
- **Ablage:** in einem **eigenen privaten Repository**. Dort läuft auch der Workflow, mit getrennten Rechten für Abruf (nur Lesen) und Ablage (nur dieses Repository). Im Handels-Repository und auf dessen `main` wird nichts geändert.
- **Workflow:** liegt nur als inaktiver Entwurf vor. Einzelheiten in der Ergänzung, Fassung 4.

## 11. Benötigte Entscheidungen und Freigaben

1. **N für V-6** (Abschnitt 6.3, Empfehlung N = 1).
2. **Dieser Plan** einschließlich:
   - fester Quote (b) = 0,230823, getestet über den unveränderten 23-%-Benchmark,
   - V-4 mit 9 999 Simulationen nach Abschnitt 5,
   - Stichtag-Regel.
3. **Ergänzung F, Fassung 4** (privates Daten-Repository).
4. **Später und getrennt, jeweils mit deiner ausdrücklichen Zustimmung:**
   - Anlegen des privaten Repositorys
   - Übertragung von Code und Workflow
   - Verbindungstest
   - Aktivierung
