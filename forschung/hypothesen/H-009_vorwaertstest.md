# H-009: Prospektiver Vorwärtstest Strategie A gegen festen Anteil 23 % (Prüfplan zur Freigabe, Fassung 2)

Stand 04.12.2026. **Prüfplan zur abschließenden Freigabe, noch nicht freigegeben.** Fassung 1 ist in der Git-Historie
erhalten (Commit `a82dc52`). Was sich geändert hat, steht in `forschung/berichte/H-009_aenderungsbericht.md`.

Es wurden keine Daten geladen und keine Renditen berechnet. Es wurde nichts aktiviert, und auf `main` wurde nichts
geändert. Die Funding-Beobachtung ist Teil F. Sie ist festgelegt in `H-009_ergaenzung_funding.md` (Fassung 3) und bleibt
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

### 4.2 Gleiche mittlere Quote (b): Bestimmung und Abgrenzung

- **Exakte Festlegung:**
  - Quote q_b = mittlerer BTC-Anteil von Strategie A in H-003 Stufe A: **0,23082** (24.04.2012–03.12.2026, Feld
    `mittlere_quote` in `forschung/ergebnisse/H-003/stufe_a.json`).
  - Der Wert stammt ausschließlich aus Daten vor dem Testbeginn. Er ist hiermit festgeschrieben und wird **nicht** aus
    den drei Testjahren berechnet oder angepasst.
- **Umsetzung:** wie (c), mit derselben Bandregel von 5 Prozentpunkten.
- **Ist (b) von (c) verschieden?** **Praktisch nein.**
  - Der 23-%-Benchmark wurde aus genau dieser Quote abgeleitet und gerundet.
  - Der Unterschied beträgt 0,08 Prozentpunkte, also weniger als 2 % der Bandbreite.
  - Beide Konten kaufen am selben Tag und schichten bei gleicher Kursentwicklung fast immer an denselben Tagen um.
  - Zwei getrennte Tests wären nahezu dieselbe Frage zweimal.
- **Festlegung:**
  - (b) wird **nicht als eigener Vergleich** gerechnet. Der Vergleich gegen (c) erfüllt die Anforderung „gleiche mittlere
    Quote ohne Timing“ aus P2-3, mit einer vorab bestimmten Quote.
  - Die Holm-Korrektur läuft deshalb über **3** p-Werte statt 4: Mittelwert, (a) und (c).
  - Das ist eine geringfügig mildere Korrektur. Sie ist richtig, weil kein inhaltlich verschiedener Vergleich entfällt.
- **Grenze dieser Festlegung:**
  - Hält Strategie A in den Testjahren im Mittel deutlich mehr oder weniger als 23 %, vergleicht (c) nicht mehr mit
    gleicher Quote.
  - Das wird bewusst hingenommen. Eine Anpassung im Nachhinein wäre genau die Nutzung künftiger Information, die
    ausgeschlossen ist.
  - Der tatsächliche mittlere Anteil von A im Testzeitraum wird nur **berichtet**.

### 4.3 Nur berichtet

- (d) **Trendfilter allein:** Anteil = Trend-Anteil × 0,5 über denselben Risiko-Agenten, ohne Schwankungsfaktor und ohne
  Bremse.
- Der Paper-Betrieb auf Bitvavo wird **nicht** ausgewertet.

## 5. V-4: Zufallsstrategie, vollständig festgelegt

**Warum nicht die zyklische Verschiebung aus P2-4:**
- Eine zyklisch verschobene Positionsfolge setzt an Tag t Positionen ein, die Strategie A erst später aus späteren
  Kursen gebildet hat. Das ist Information aus der Zukunft.
- Für H-009 ersetzt deshalb die folgende Zufallsstrategie die Verschiebung.
- Der Prüfrahmen P2 selbst bleibt unverändert. Auf BTC wurde P2-4 bisher nie gerechnet, weil H-003 und H-006 vorher
  abbrachen.

| Merkmal | Festlegung |
|---|---|
| Idee | Strategie A mit **zufälligem statt echtem Trend-Anteil**. Schwankungsfaktor, Bremse, Risiko-Agent, Konto und Kosten bleiben identisch. Damit misst V-4 genau, ob das Trend-Timing von A besser ist als Zufall bei gleicher Risikosteuerung |
| Zufallsverfahren | Der Trend-Anteil u_t ∈ {0, 1/8, …, 8/8} folgt einer **Markov-Kette mit 9 Stufen**. Übergangsmatrix P und Startverteilung π werden aus dem Trend-Anteil von Strategie A in H-003 geschätzt (BTC/USD 24.04.2012–03.12.2026, Datei SHA-256 `74eff91f…d321209`). P = gezählte Übergänge u_{t−1} → u_t, je Zeile normiert. π = Häufigkeit der Stufen. Eine Stufe ohne Beobachtung bleibt mit Wahrscheinlichkeit 1 auf sich selbst. So haben die Zufallsanteile dieselbe Verteilung und Beharrlichkeit wie bei A, aber keinerlei Bezug zu Kursen |
| Wann P und π berechnet werden | im Umsetzungsschritt, aus der vorhandenen H-003-Datei, ohne Renditeberechnung. Sie werden zusammen mit dem Auswertungscode committet, **bevor** eine Kerze ab 05.12.2026 abgerufen wird. Die Regel steht hier fest. Die Zahlen sind eine eindeutige Funktion von Daten vor dem Testbeginn |
| Ziehung | `numpy.random.default_rng(20261205)`, **1 000 Simulationen** nacheinander. Je Simulation: Startstufe aus π, dann 1 095 Übergänge aus P. Die Kette läuft über die Kerzen 04.12.2026 bis 03.12.2029. Der Wert der Kerze t−1 bestimmt wie bei A den Zielanteil zur Eröffnung t |
| Positionsregeln | Zielanteil = u_t × min(1; 0,5 ÷ σ20) × Bremse × 0,5, wobei σ20 und Bremse aus Kursen bis t−1 kommen, wie bei A |
| Umschichtung | über denselben Risiko-Agenten und dasselbe Konto (`run_bot`): Band 5 Prozentpunkte, Kauf- und Verkaufsschritt je 5 %, Mindestorder 5, Tagesverlustgrenze 2 %, Notbremse 30 %, Order zur Eröffnung |
| Kosten | 0,25 % Gebühr und 0,05 % Slippage je Order, Startkapital 300, Start am 05.12.2026 mit 100 % Bargeld |
| Kein Vorgriff | Der Zufallsanteil hängt von keinem Kurs ab. σ20 und Bremse nutzen nur Kerzen bis t−1. P und π stammen nur aus Daten bis 03.12.2026. Ein Test mit künstlichen Daten prüft die Präfix-Invarianz |
| Vergleichsmaßstab | Sharpe der täglichen Kontorenditen über den Prüfzeitraum, identisch berechnet wie für A in V-3 (`tagesbewertung.sharpe`, ×√365) |
| Entscheidung | p = (Anzahl{Sharpe(R_j) ≥ Sharpe(A)} + 1) ÷ 1 001. **Bestanden bei p < 0,05.** V-4 steht außerhalb der Holm-Familie, wie P2-4 in P2 |

## 6. V-6: Deflated Sharpe Ratio und die Zahl N

### 6.1 Wie N in die Rechnung eingeht (`core/significance.py`)

- **PSR:** PSR(SR*) = Φ( (SR̂ − SR*) · √(T − 1) ÷ √(1 − γ₃·SR̂ + (γ₄ − 1)/4 · SR̂²) )
  - SR̂ = Sharpe je Tag von Strategie A im Prüfzeitraum, T = 1 096 Tage
  - γ₃ = Schiefe, γ₄ = Wölbung der Tagesrenditen
- **Schwelle:** SR* = √V · ( (1 − γ) · Φ⁻¹(1 − 1/N) + γ · Φ⁻¹(1 − 1/(N·e)) ), mit γ = 0,5772 (Euler-Mascheroni-Konstante)
  - V = Varianz der Sharpe-Werte der Versuche
- **N wirkt nur über SR*.** SR* ist das erwartete Maximum der Sharpe-Werte von N Versuchen ohne echten Vorteil auf
  **derselben Stichprobe**:
  - N = 2: SR* = **0,52·√V**
  - N = 38: SR* = **2,17·√V**

**Rechenbeispiel, ausdrücklich hypothetisch und nicht aus Daten:**
- Annahme: √V = 0,30 (jährlich gerechnet).
- Dann liegt SR* bei 0,16 (N = 2) gegenüber 0,65 (N = 38).
- Bei 3 Jahren ist der Standardfehler eines jährlichen Sharpe etwa 0,58.
- Für DSR ≥ 0,95 müsste A ohne Schiefe und Wölbung grob einen Sharpe von **1,11 (N = 2)** gegenüber **1,60 (N = 38)**
  erreichen.

### 6.2 Statistische Begründung

**Was der DSR korrigiert:**
- Wird von N Varianten auf derselben Stichprobe die beste berichtet, ist ihr gemessener Sharpe nach oben verzerrt. Das
  Rauschen, das sie zur besten gemacht hat, steckt in der Messung.
- SR* zieht genau diese Auswahlverzerrung ab.

**Die 37 historischen Versuche:**
- Sie fanden auf der alten Stichprobe statt. Dort wurde Strategie A ausgewählt.
- Das Rauschen der künftigen Daten ist davon unabhängig.
- Der Sharpe von A auf den neuen Daten ist deshalb eine **unverzerrte** Messung. Die Auswahl auf alten Daten erzeugt auf
  neuen Daten keine Verzerrung.
- Mit N = 38 würde gegen das Maximum von 38 Zufallsversuchen getestet, die **auf diesen Daten nie stattgefunden haben**.
  Die Nullhypothese wäre falsch formuliert.
- Folgen: Die tatsächliche Fehlerrate liegt weit unter 5 %, und ein echter Vorteil wird häufiger übersehen. Das ist
  nicht „vorsichtiger“, sondern falsch kalibriert.

**Was auf den neuen Daten tatsächlich als Versuch zählt:**
- Strategie A (Hauptprüfung) und (d) Trendfilter allein (nur Bericht): **N = 2**.
- Die 1 000 Zufallsstrategien aus V-4 und die 30 Rasterkandidaten zählen nicht. Unter ihnen wird nichts ausgewählt; die
  Rasterkandidaten liefern nur die Schätzung von V.

**Wann die 37 doch zählen würden:**
1. wenn mehrere Strategien auf den neuen Daten gerechnet und die beste berichtet würde. Das ist hier nicht der Fall,
   jede weitere Rechnung zählt als neuer Versuch (Abschnitt 9).
2. wenn die Auswahl von A von den neuen Daten abhinge. Das ist durch die Vorab-Festlegung ausgeschlossen.
3. für jede Bewertung auf den verbrauchten BTC-Tagesdaten. Dort gilt N ≥ 37 unverändert.

**Was die 37 auf neuen Daten bedeuten:**
- Sie senken die Vorab-Wahrscheinlichkeit, dass A einen echten Vorteil hat. Das ist eine Frage der **Deutung**, nicht
  des Stichprobentests.
- Gegen falsche Treffer schützen hier die Vorab-Festlegung, die Holm-Korrektur über V-2 und V-3 und α = 0,05 auf
  unabhängigen Daten.

### 6.3 Festlegung (zur Entscheidung)

| Möglichkeit | Bewertung |
|---|---|
| **N = 2 als Hürde, N = 38 nur berichtet (Empfehlung)** | statistisch richtig formuliert. Deine Vorgabe, die 37 Versuche zu berücksichtigen, wird erfüllt, indem sie im Bericht mit N = 38 offen ausgewiesen und bei der Deutung herangezogen werden |
| N = 38 als Hürde | erfüllt die Vorgabe wörtlich, testet aber gegen eine Auswahl, die auf diesen Daten nicht stattfand. Senkt die Teststärke ohne statistische Begründung |

Meine Empfehlung folgt aus der Begründung in 6.2, nicht aus dem Grad der Vorsicht. Die Entscheidung liegt bei dir und muss
**vor** der Freigabe fallen. Den Eingangswert V liefern in beiden Fällen die 30 Rasterkandidaten aus H-003
(`h003_stufe_a.trial_sharpes`), gerechnet auf dem Prüfzeitraum. Sie werden weder berichtet noch ausgewählt.

## 7. Hürden

Die Hürden werden in dieser Reihenfolge geprüft. Bei der ersten nicht bestandenen wird abgebrochen.

| Hürde | Anforderung |
|---|---|
| **V-1** Datenmenge (P2-1) | 3 Jahre und mindestens 30 Orders von A, höchstens 2 % fehlende Tage. Sonst „nicht ausreichend bewertbar“ |
| **V-2** Nettoerwartung (P2-2) | mittlere Tagesrendite nach Kosten > 0. Kreis-Blockbootstrap mit Block 20 und 5 000 Ziehungen (`tagesbewertung.mean_test`). Holm-korrigiert p < 0,05 |
| **V-3** Benchmarks (P2-3) | Sharpe-Differenz gegen (a) und (c), gepaarter Kreis-Blockbootstrap mit Block 20 und 5 000 Ziehungen, einseitig. **Holm über 3 p-Werte** (V-2, (a), (c)), jeder korrigiert < 0,05 |
| **V-4** Zufallstiming | wie Abschnitt 5, p < 0,05 |
| **V-5** Kosten und Verzögerung (P2-5) | Kosten × 1,5, × 2 und 1 Tag später: jeweils Nettoerwartung > 0 und Sharpe ≥ Buy-and-hold (Punktschätzung) |
| **V-6** Mehrfachtest (P2-7) | DSR ≥ 0,95 mit N nach Abschnitt 6.3 |

**Nicht angewendet:**
- P2-6 Phasen: Es wird nur je Kalenderjahr berichtet.
- P2-8 Nachbarn: Auf neuen Daten wird nichts gewählt.
- P2-9 entfällt: H-009 ist selbst die unabhängige Bestätigung.

**Status:**
- „bestätigt auf neuen Daten“
- „nicht bestätigt – V-x nicht bestanden“
- „nicht ausreichend bewertbar“

Es wird nichts automatisch übernommen.

## 8. Zeitplan

| Zeitpunkt | Inhalt |
|---|---|
| nach Freigabe | Auswertungscode `h009_auswertung.py` mit P und π für V-4 und Tests auf künstlichen Daten. Committet **vor** jedem Abruf von Kerzen ab 05.12.2026 |
| frühestens 05.12.2027 | 12-Monats-Zwischenstand, nur beschreibend: Abdeckung, Nettorendite, Sharpe, größter Rückgang von A, (a) und (c). Keine Tests, keine Statusänderung, kein Abbruch, keine Änderung. **Keine Funding-Zustände** |
| frühestens 05.12.2029 | Endabruf, V-1 bis V-6, Bericht `forschung/berichte/H-009_vorwaertstest.md`, committet |
| danach | Funding-Auswertung (Teil F), eigener Bericht |

## 9. Versuchsregister für die künftigen Daten

| Rechnung | Rolle | zählt als |
|---|---|---|
| Strategie A gegen (a) und (c) | Hauptprüfung | 1 Versuch, Familie H-009 |
| (d) Trendfilter allein | nur Bericht | 1 Versuch |
| 1 000 Zufallsstrategien (V-4) | Nullverteilung | kein Versuch, keine Auswahl |
| 30 Rasterkandidaten | nur Eingangsgröße V für den DSR | kein Versuch, nicht berichtet |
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
- **Workflow:** liegt nur als Entwurf außerhalb von `.github/workflows`. Einzelheiten in der Ergänzung, Fassung 3.

## 11. Benötigte Entscheidungen und Freigaben

1. **N für V-6** (Abschnitt 6.3).
2. **Dieser Plan,** einschließlich der festen Quote (b) = 0,23082 und ihrer Zusammenlegung mit (c), V-4 nach Abschnitt 5
   und der Stichtag-Regel.
3. **Ergänzung F, Fassung 3,** einschließlich der Entscheidung zur öffentlichen Ablage der Funding-Daten (dort
   Abschnitt 8.4).
4. **Später und getrennt:**
   - Ablage von `.github/workflows/funding.yml` auf `main`
   - Verbindungstest
   - Aktivierung
