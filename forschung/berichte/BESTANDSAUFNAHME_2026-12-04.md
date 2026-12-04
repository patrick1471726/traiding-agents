# Methodische Bestandsaufnahme nach H-003 und H-006

Stand 04.12.2026. Reiner Bericht: keine Hypothese gestartet, keine Daten geladen, keine Strategie verändert.

## 0. Kurzfassung

- **Kein Baustein hat bisher einen Vorteil gegenüber einem festen BTC-Anteil nachgewiesen.** Geprüft waren
  15-Minuten-Signale, die Tagesebene von System v1, das Trend-Ensemble und die Volatilitätssteuerung.
- **Wahrscheinlicher Träger des Vorsprungs:** Der einzige Hinweis auf einen Timing-Beitrag betrifft den **Trendfilter**.
  Strategie A (Sharpe 1,55) liegt mit Trendfilter klar über H-006 (1,18), das genau Strategie A ohne Trendfilter ist.
  Dieser Vergleich war aber nicht vorab festgelegt. Und auch Strategie A ist nicht signifikant besser als der feste
  Anteil (p = 0,067).
- **Unberührt** sind nur noch:
  - ETH-, LTC- und XRP-Tagesdaten
  - der 91-tägige Intraday-Tresor
  - künftige Daten
  - Datenarten, die das Projekt nie genutzt hat
- **Empfehlung:** drei Hypothesen, die jeweils **eine neue, unabhängige Datenquelle** brauchen statt weiterer Varianten
  auf BTC (Abschnitt 6).

## 1. Gemeinsame Auswertung H-003 und H-006

BTC/USD täglich, 24.04.2012 bis 03.12.2026, nach allen Kosten, gleiche Ausführung (Papierkonto, Band, Schritte).

| Variante | Trend | Volatilität | Sharpe | Rendite pro Jahr | größter Rückgang | mittlerer Anteil | Orders |
|---|---|---|---|---|---|---|---|
| Strategie A (H-003) | ja | ja | 1,55 | 31,0 % | 22,1 % | 23 % | 780 |
| H-006 | nein | ja | 1,18 | 30,4 % | 44,9 % | 40 % | 729 |
| fester Anteil 23 % | nein | nein | 1,30 | 23,6 % | 28,5 % | 23 % | 105 |
| fester Anteil 40 % | nein | nein | 1,26 | 40,2 % | 47,2 % | 40 % | 155 |
| Buy-and-hold | nein | nein | 1,22 | 88,3 % | 84,9 % | 100 % | 1 |

**Lesart:**
1. **Ein fester Teilanteil ist schwer zu schlagen.** Schon ohne jedes Signal verbessert er den Sharpe gegenüber
   Buy-and-hold leicht (1,30 statt 1,22) und senkt den Rückgang stark. Der Grund ist ein Ausgleichseffekt durch
   regelmäßiges Zurückführen auf den Zielanteil bei sehr schwankendem Kurs.
2. **Volatilitätssteuerung allein schadet eher** (H-006 unter beiden festen Anteilen).
3. **Der Trendfilter ist der einzige Kandidat für einen echten Timing-Beitrag.** Nachgewiesen ist er nicht: Strategie A
   gegen den festen Anteil ergab p = 0,067. Der Vergleich A gegen H-006 war nur berichtet. Er ist außerdem
   **nicht sauber**, weil sich beide in zwei Bausteinen unterscheiden: im Trendfilter und, als Folge, im mittleren
   Anteil (23 % gegenüber 40 %).
4. **Gezählte Versuche auf BTC täglich:** mindestens 37. Das sind 30 Entwurfskandidaten, H-003 und H-006 sowie die
   nicht gerechneten Nachbarn, vorsichtig mitgezählt. Die Zahl gilt für jede künftige Bewertung auf diesen Daten.

## 2. Welche Bausteine wurden einzeln untersucht?

| Baustein | Einzeln geprüft? | Ergebnis | Quelle |
|---|---|---|---|
| Technik-Agent (15m, 1h, 4h, 1d) | ja, Ursachenanalyse | brutto ≈ 0; 15m Rangkorrelation negativ | H-001a |
| Struktur-Agent | ja | 15m deutlich negativ (t = −8) | H-001a |
| Flow-Agent | ja | fast nie aktiv, kein Beitrag messbar | H-001a |
| Handelszeiten-Agent | ja | allein keine Trades, Rangkorrelation am negativsten (t = −9,5) | H-001a |
| Zeitebenen 15m / 1h / 4h / 1d | ja | 15m schadet; 1d einzig leicht positiv, weit unter den Kosten | H-001a |
| Long gegen Short | ja | Short schon vor Kosten negativ | H-001a |
| 1d, Long-only, 3 Tage Haltedauer | als eine Variante | nicht bewertbar (zu wenige Trades je Fenster) | H-002 |
| Parameter von System v1 | ja, 500 Versuche | kein Champion-Wechsel | H-001 |
| Trend-Ensemble mit Volatilität und Bremse (Strategie A) | als Ganzes | Nettoerwartung > 0, nicht besser als fester Anteil | H-003 |
| Volatilitätssteuerung | **ja**, ohne Trend | schlechter als alle Benchmarks | H-006 |
| **Trendfilter allein** (ohne Volatilität) | **nein** | nur indirekt (A gegen H-006, nicht vorab festgelegt) | – |
| Shock-Bremse | nein | – | – |
| Höhe des Anteils (fest) | als Benchmark | 23 % und 40 % beide über Buy-and-hold im Sharpe | H-003, H-006 |
| Ausführungskosten (Maker statt Taker) | nein | Gebühren und Füllquote nicht verifiziert | H-004 |

## 3. Welche Hypothesen sind noch sinnvoll prüfbar?

| ID | Prüfbar? | Begründung |
|---|---|---|
| H-004 Limit-Orders | **nein, nicht ehrlich** | Füllungen sind aus OHLC-Kerzen nicht simulierbar: Gefüllt wird bevorzugt, wenn der Kurs gegen einen läuft. Echte Orders sind ausgeschlossen. Möglich ist nur eine Gebührenrecherche ohne Rendite |
| H-005 kurzfristige Umkehr | **nein** | Hängt an H-004. Das Signal stammt aus verbrauchten Testfenstern. Unberührt bleiben nur 91 Tage Tresor, das reicht nach H1 nicht |
| H-007 Trend im Querschnitt mehrerer Kryptowerte | eingeschränkt | Bräuchte mehr Werte als ETH, LTC und XRP und ist anfällig für Überlebensverzerrung. Konkurriert mit H-008 um dieselben unberührten Daten |
| Varianten von Strategie A oder H-006 auf BTC | **nicht mehr unabhängig** | siehe Abschnitt 5 |

## 4. Welche Daten sind tatsächlich noch unberührt?

| Daten | Stand | Eignung |
|---|---|---|
| ETH/USD, LTC/USD, XRP/USD täglich (Bitstamp) | **nie geladen** | einzige unberührte historische Tagesdaten. **Nur einmal** verwendbar |
| Bitvavo BTC-EUR 15m, Tresor 04.09.–04.12.2026 | nie geöffnet | nur Intraday, 91 Tage. Für Tagesstrategien zu kurz |
| Künftige Daten (BTC und alle anderen) ab 04.12.2026 | entstehen erst | vollständig unabhängig, aber langsam (P2-1 verlangt 3 Jahre) |
| Neue Datenarten, z. B. Finanzierungssätze von Perpetual-Futures, On-Chain-Kennzahlen | im Projekt nie verwendet | **neue Information**. Die Zielgröße (BTC-Rendite) ist aber bekannt, siehe Abschnitt 5 |
| BTC/USD täglich 2011–2026 | **verbraucht** (≥ 37 Versuche) | nur noch als Entwicklungsdaten |
| Bitvavo BTC-EUR 15m 2021–08/2026 | **verbraucht** (518 Versuche) | nur noch als Entwicklungsdaten |

Eine Einschränkung gilt für alle Kryptowerte: Sie bewegen sich stark gemeinsam. ETH, LTC und XRP sind deshalb nur eine
**teilweise** unabhängige Bestätigung für Aussagen über BTC.

## 5. Was lässt sich mit den vorhandenen Daten nicht mehr unabhängig beantworten?

1. **Ist Trend-Timing auf BTC täglich besser als ein fester Anteil?** Auf BTC ist das beantwortet (nicht nachgewiesen).
   Jede neue Variante auf denselben Daten wäre eine Suche nach dem passenden Ergebnis.
2. **Trägt der Trendfilter allein den Vorsprung?** Auf BTC ist der Vergleich durch H-003 und H-006 schon gesehen. Eine
   Prüfung dort wäre nicht mehr unabhängig.
3. **Welcher feste Anteil ist auf BTC am besten?** Die 23 % stammen aus den Daten selbst. Eine Optimierung wäre im
   Stichprobenbereich.
4. **Jede Intraday-Variante von System v1 auf 2022–2026.** 518 Versuche, nur der zu kurze Tresor ist unberührt.
5. **Volatilitätssteuerung auf BTC.** H-006 ist endgültig.

Auch eine **neue Datenart** auf BTC-Renditen ist nur **teilweise** unabhängig. Das Merkmal ist neu. Bekannt sind aber
der Verlauf von BTC und damit die Phasen, in denen fast jedes Long-Signal gut aussah. Vorab festgelegte Regeln und eine
ehrliche Zahl der Versuche mildern das. Beseitigen lässt es sich nicht.

## 6. Welche Strategie-Familie verspricht einen eigenständigen Ansatz?

Die bisherigen Strategien nutzen ausschließlich **Kursdaten desselben Werts**. Neue Information kann nur aus drei
Richtungen kommen:
- **anderen Werten:** Bestätigung der Zeitreihen-Trendfolge auf unberührten Kryptowerten,
- **anderen Datenarten:** Positionierung am Derivatemarkt, also Finanzierungssätze von Perpetual-Futures,
- **künftigen Daten:** ein vorab festgelegter, prospektiver Vergleich.

Die Derivate-Familie ist die einzige **inhaltlich neue** Strategie-Familie. Sie misst nicht den Kursverlauf, sondern wie
einseitig die Marktteilnehmer mit Hebel positioniert sind, also ob es ein Gedränge auf einer Seite gibt.

## 7. Höchstens drei priorisierte Hypothesen

### Priorität 1: H-008, Trendfilter allein, geprüft nur auf ETH, LTC und XRP

- **Frage:** Bringt die Trendfolge aus Strategie A einen Vorteil gegenüber einem festen Anteil? Geprüft wird das
  Ensemble aus 8 Signalen mit Höchstanteil 0,5, **ohne** Volatilitätssteuerung und **ohne** Bremse.
- **Warum zuerst:**
  - Das ist der einzige Baustein mit einem (nicht abgesicherten) Hinweis auf einen Timing-Beitrag (Abschnitt 1).
  - Die Signale wurden 2012–2020 auf BTC entworfen. Auf ETH, LTC und XRP sind sie ein echter Test außerhalb der
    Stichprobe, ohne Suchraum.
  - Die Trennung von der Volatilitätssteuerung macht den Vergleich sauber, anders als A gegen H-006.
- **Daten:** ETH, LTC und XRP täglich von Bitstamp, je mindestens 3 Jahre nach Vorlauf, bis 03.12.2026. BTC wird
  **nicht** als Prüfung verwendet, höchstens als Entwicklungsreferenz. Laden nur nach Freigabe, einmal.
- **Benchmarks:** Buy-and-hold, gleiche mittlere Quote und der Pflicht-Benchmark fester Anteil 23 %, je Wert.
  Gepoolte Auswertung mit Holm-Korrektur.
- **Risiken:**
  - Verbraucht die einzigen unberührten historischen Tagesdaten.
  - Die Teststärke ist begrenzt, weil die Werte stark gemeinsam laufen.
  - Bekannt ist auch, dass manche Altcoins lange und tief gefallen sind. Das begünstigt jede Trendfolge gegenüber
    Buy-and-hold, **nicht** aber gegenüber dem festen Anteil. Deshalb entscheidet dieser Vergleich.
- **Vorab-Wahrscheinlichkeit:** mittel bis gering. Bei Erfolg wäre das Ergebnis aber das wertvollste bisher, weil es
  unabhängig ist.

### Priorität 2: H-009, prospektiver Vorwärtsvergleich ab 05.12.2026

- **Frage:** Erzielt Strategie A auf **künftigen** BTC-Daten einen höheren Sharpe als der feste Anteil von 23 %?
  Zusätzlich verglichen werden der Trendfilter allein und Buy-and-hold.
- **Warum:** Das ist die einzige vollständig unabhängige Prüfung. Sie verbraucht keine historischen Daten, kostet nur
  das Speichern künftiger Kerzen und braucht keine Änderung an Live oder Paper.
- **Daten:** BTC/USD täglich ab 05.12.2026.
  - Ausgewertet wird erst nach **3 Jahren** (P2-1), also am 05.12.2029.
  - Nach 12 Monaten gibt es höchstens eine vorab festgelegte Plausibilitätsprüfung ohne Statusänderung.
- **Risiken:** sehr langsam. In 3 Jahren ist die Teststärke für Sharpe-Unterschiede gering (ungefähr ±0,6 als
  90-%-Intervall, geschätzt aus H-003). Ein Ergebnis ist wahrscheinlich „nicht nachgewiesen“, aber unverfälscht.
- **Aufwand:** gering. Diese Hypothese ergänzt die anderen, statt mit ihnen zu konkurrieren.

### Priorität 3: H-010, Positionierung am Derivatemarkt (Finanzierungssätze)

- **Frage:** Sagen extreme Finanzierungssätze von BTC-Perpetual-Futures schwächere oder stärkere Renditen über die
  folgenden Tage voraus?
  - Extrem positive Sätze bedeuten, dass viele Long-Positionen mit Hebel bezahlen müssen, um offen zu bleiben.
  - Als Regel geprüft: Anteil zwischen einem festen Satz und null, je nach Positionierung.
- **Warum:** Das ist die einzige wirklich **neue Strategie-Familie** im Projekt, nicht aus dem Kurs abgeleitet.
  Theoretischer Hintergrund: Ein Gedränge auf einer Seite und die Kosten, Hebel offen zu halten, können
  Gegenbewegungen begünstigen. Ob das für BTC belastbar belegt ist, kann ich ohne Recherche **nicht sicher** sagen.
- **Daten:** braucht eine **neue Quelle** für die Historie der Finanzierungssätze.
  - Verfügbarkeit, Beginn und Lizenz habe ich **nicht geprüft**. Nach meinem Kenntnisstand reichen sie bei großen
    Börsen etwa bis 2016 bzw. 2019 zurück. Das ist unverifiziert.
  - Der Abruf müsste über GitHub Actions laufen, weil die Börsen-Hosts aus dieser Umgebung gesperrt sind.
- **Unabhängigkeit:** nur teilweise. Das Merkmal ist neu, die Zielgröße BTC ist verbraucht. Deshalb gelten: strenger
  Prüfplan mit fester Regel ohne Suche, die Versuchszahl ab 37, und als Bestätigung der Vorwärtstest wie in H-009.
- **Erster Schritt (erst nach Freigabe):** eine reine **Machbarkeitsprüfung der Datenquelle** (Zeitraum, Lücken,
  Lizenz), ohne Renditeberechnung.

### Nicht empfohlen

- **H-004 und H-005:** mit den erlaubten Mitteln nicht ehrlich prüfbar.
- **H-007:** konkurriert mit H-008 um dieselben unberührten Daten und hat die schwächere Begründung.
- **Weitere Varianten auf BTC täglich:** nicht mehr unabhängig. Das wäre Parameteroptimierung unter anderem Namen.

## 8. Ehrliche Gesamteinschätzung

Nach System v1 (518 Versuche), H-003 und H-006 ist der Stand: Ein **fester BTC-Anteil** ist auf den vorliegenden Daten
eine robuste, kaum zu schlagende Lösung. Es ist gut möglich, dass auch H-008 bis H-010 daran nichts ändern. Das Ziel
„nachweisbarer Vorteil nach Kosten“ ist mit Tagesdaten einer einzigen Anlage statistisch sehr anspruchsvoll. Ein
negatives Ergebnis ist deshalb kein Fehler des Prozesses, sondern eine belastbare Information.
