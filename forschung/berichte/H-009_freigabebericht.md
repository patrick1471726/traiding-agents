# H-009: Freigabebericht (unabhängige Schlussprüfung)

Stand 04.12.2026. Gegenstand:
- Hauptplan `forschung/hypothesen/H-009_vorwaertstest.md`, **Fassung 4**
- Ergänzung `forschung/hypothesen/H-009_ergaenzung_funding.md`, **Fassung 5**

Ersetzt `H-009_abschluss_vor_freigabe.md`. Es ist nichts aktiviert, es wurden keine Daten erhoben und keine Renditen
berechnet. Kein privates Repository ist angelegt. `main`, Paper und Live sind unverändert. Alle Entwürfe sind inaktiv.

Gelesen wurde nur die schon vorhandene, verbrauchte H-003-Datei (SHA-256 geprüft), und daraus nur das Trend-Signal für
die Kalibrierung. Kerzen ab 05.12.2026 gibt es noch nicht; niemand hat sie gesehen.

## 1. DSR und N = 1

| Frage | Ergebnis |
|---|---|
| Formel richtig? | **Ja.** PSR nach Bailey und López de Prado (2012) mit Tages-Sharpe, √(T − 1), Schiefe und Wölbung als viertem standardisiertem Moment (nicht Exzess), wie es die Formel verlangt. DSR-Schwelle nach Bailey und López de Prado (2014). Geringfügig: Sharpe mit ddof 1, Momente mit ddof 0, ohne praktische Bedeutung |
| Ist N = 1 faktisch PSR? | **Ja, exakt.** Die DSR-Formel ist bei N = 1 nicht definiert (Φ⁻¹(0) = −∞). Der Code setzt SR* = 0, was dem erwarteten Maximum eines einzigen Kandidaten ohne Vorteil entspricht. DSR(N = 1) = PSR(0), als Test festgeschrieben. **V-6 heißt deshalb jetzt PSR(0)** |
| Deutung | PSR(0) ist eins minus der einseitige, asymptotische p-Wert eines z-Tests von H0: Sharpe ≤ 0, mit einem um Schiefe und Wölbung korrigierten Standardfehler. Es ist keine Wahrscheinlichkeit im Bayes-Sinn. Es setzt unabhängige, gleich verteilte Tagesrenditen voraus |
| Unabhängig von V-2? | **Nein.** Gleiche Nullhypothese (Mittel ≤ 0 ⇔ Sharpe ≤ 0), gleiche Daten, beide Prüfgrößen steigen mit dem Mittel. Die Ergebnisse sind stark korreliert. Der Plan stellt sie nicht als zwei unabhängige Belege dar |
| Eigener Informationswert | gering, aber vorhanden: V-6 berücksichtigt Schiefe und Wölbung ausdrücklich, V-2 dafür serielle Abhängigkeit. V-6 ändert die Entscheidung nur, wenn das Mittel signifikant ist, die Renditen aber so schief oder dickschwänzig sind, dass der Sharpe unsicherer ist. Als zusätzliche Pflichtbedingung kann V-6 das Gesamtfehlerniveau nicht erhöhen |

## 2. V-4 und 9 999 Simulationen

**Korrigiert:** In Fassung 3 und im letzten Abschlussbericht stand, 9 999 Simulationen hielten das Fehlerniveau exakt
ein. Das war falsch.

| Punkt | Richtig ist |
|---|---|
| Wovon Exaktheit abhängt | von der **Austauschbarkeit** der Prüfgröße von A mit denen der Zufallsstrategien unter H0, nicht von der Simulationszahl. A entsteht aus Kursen, nicht aus der Markov-Kette. Die Annahme gilt nur näherungsweise; **das wahre Niveau ist unbekannt** |
| Niveau unter Austauschbarkeit | mit der Regel p < 0,05: 499 ÷ 10 000 = **4,99 %**. Genau 5 % gäbe nur „p ≤ 0,05“. Bei 1 000 Simulationen wären es 50 ÷ 1 001 = 4,995 %, also praktisch gleich |
| p-Wert, eindeutig | T = Anzahl der Zufallsstrategien mit Sharpe **≥** Sharpe von A; **p = (T + 1) ÷ 10 000**; bestanden genau bei p < 0,05, also T ≤ 498. Ungerundet verglichen |
| Grenze „4,9 %“ | Eine solche Grenze ist nicht festgelegt und wäre nicht begründet. Die wirksame Grenze ist **p ≤ 0,0499**, der größte erreichbare Wert unter 0,05. Sie ergibt sich zwangsläufig aus der Rasterung 1 ÷ 10 000 und ist statistisch sauber (Niveau ≤ 5 % unter Austauschbarkeit). Die strikte Regel bleibt, weil alle P2-Hürden „<“ verwenden |
| Monte-Carlo-Fehler | Er erhöht das Niveau nicht: Die Formel (T + 1) ÷ (M + 1) berücksichtigt die endliche Simulationszahl bereits (Barnard 1963; Dufour 2006). Er kostet nur Teststärke und Übereinstimmung mit dem p bei unendlich vielen Simulationen. Mit 9 999: Streuung ±0,0022 bei p = 0,05, Fehlentscheid bei wahrem p = 0,045 etwa 1 % (bei 1 000: etwa 25 %). **Das ist der eigentliche Grund für 9 999** |
| Entscheidungsregel | nur der feste p-Wert entscheidet. 99-%-Clopper-Pearson-Intervall wird berichtet; enthält es 0,05 (T = 445 … 557), heißt das Ergebnis „grenznah“, ohne andere Entscheidung. Keine Wiederholung, keine Zusatzsimulationen. Eine strengere Regel („obere Grenze < 0,05“) würde nur die Teststärke senken, das Niveau aber nicht verbessern |

## 3. V-2 und V-3

| Punkt | Festlegung |
|---|---|
| Ziehungen | **9 999** (vorher 5 000) |
| Startwerte | V-2 **2026120502**, V-3 gegen (a) **2026120503**, gegen (c) **2026120504** |
| Verfahren | Kreis-Blockbootstrap, Block 20, 55 Blockstarts s = int(random() · n) je Ziehung, Python `random.Random(Startwert)`. V-3 gepaart (gleiche Tage für A und Benchmark). Zentriert: T = #{x* − x̂ ≥ x̂}, p = (T + 1) ÷ 10 000. Holm über genau 3 p-Werte, gemeinsam berechnet |
| Code | `forschung/code/h009_statistik.py`, Regressionswerte festgeschrieben |
| Nahe der Schwelle | Entscheidung nur über die festen p-Werte. „Grenznah“, wenn sich die Holm-Entscheidung ändern würde, lägen alle drei Roh-p am unteren oder oberen Rand ihres 99-%-Intervalls. Der Status bleibt; ein grenznah bestandenes Ergebnis gilt ausdrücklich als schwacher Beleg |
| Grenze | Bootstrap-p sind Näherungen, keine exakten Tests. Die Formel (T + 1) ÷ (B + 1) ist leicht vorsichtig und begründet keine Exaktheit |

## 4. Kalibrierung: vor der Freigabe abgeschlossen

- `forschung/code/h009_kalibrierung.py`, Code-Commit `a34199a`, Ergebnis `forschung/ergebnisse/H-009/v4_kalibrierung.json`.
- Nur Trend-Signal aus der geprüften H-003-Datei; **keine Rendite, kein Kontowert, kein Sharpe.**
- 24.04.2012 – 03.12.2026: **5 337 Kerzen, 5 336 Übergänge, keine Lücke.** Die Angabe 5 336 und 5 335 in Fassung 3 war
  ein Zählfehler.
- Zähler c und C stehen vollständig im Plan (5.2). Prüfsumme aller 9 999 Pfade:
  `5e84b30af3526dda555d2582d294c597457a23fea151435d589117060f3d26a9`. Ein zweiter, unabhängiger Lauf ergab dieselbe
  Prüfsumme. Die Auswertung bricht ab, wenn die Pfade davon abweichen.
- **Nach der Freigabe gibt es keine Kalibrierung mehr.** Der Schritt ist aus der Liste gestrichen. Auch der
  Auswertungscode für H-009 und F1 ist vor der Freigabe geschrieben und getestet.

## 5. Widerspruchsprüfung aller Testregeln

| Nr. | Befund in Fassung 3 bzw. 4 | Korrektur |
|---|---|---|
| W1 | „9 999 Simulationen: exaktes Fehlerniveau“ | korrigiert (Abschnitt 2) |
| W2 | V-6 als „DSR mit N = 1“, Formel dort undefiniert | V-6 = PSR(0) |
| W3 | V-2/V-3 ohne festgelegten Startwert und mit NumPy-Zufallszahlen ohne Versionszusage | feste Startwerte, Python `random` |
| W4 | Kalibrierung nach der Freigabe vorgesehen | erledigt, gestrichen |
| W5 | Zählfehler 5 336 / 5 335 | 5 337 / 5 336 |
| W6 | Abschnitt 3 definierte r_t von Eröffnung zu Eröffnung, die Kontoführung bewertet zum Schluss; der H-003-Code ließ den ersten Tag aus | eine Definition: R_t = E_t ÷ E_{t−1} − 1, Kontowert zum Schluss, erster Tag mit Kosten eingeschlossen, für alle Varianten gleich |
| W7 | Endabruf „nach dem 05.12.2029“, F1 braucht aber die Eröffnung 05.12.2029 einer abgeschlossenen Kerze | Endabruf frühestens 06.12.2029 |
| W8 | V-1 „≤ 2 % fehlende Tage“ ohne Zahl | höchstens 21 Tage |
| W9 | F1: „Startwert 0“ ohne Zufallsquelle, 10 000 Ziehungen, „wird neu gezogen“ unbestimmt | Startwert 2026120510, Python `random`, 9 999 gültige Ziehungen, Weiterziehen im selben Strom, Abbruch über 499 ungültige |
| W10 | „Abruf einmalig“ neben dem Sicherungsabruf | „maßgeblicher Abruf“ |
| W11 | Monte-Carlo-Fehler ohne Entscheidungsregel | Regeln in Hauptplan 7.2 |
| W12 | Python-, NumPy- und pandas-Versionen nicht festgehalten | Versionen festgehalten, Regel für 2029 |

**Geprüft und widerspruchsfrei:** Reihenfolge der Hürden und gemeinsame Holm-Rechnung (V-2 wird vor V-3 entschieden,
der Holm-Wert nutzt alle drei p, wie in H-003); Benchmark (c) unverändert 0,23 und 0,05; V-4 außerhalb der
Holm-Familie; V-5 und V-6 ohne Zufall; Versuchsregister; Stichtag-Regel; Trennung von Teil F; Zwischenstand ohne Tests
und ohne Funding.

## 6. Tests und Probelauf

**Vollständige Testsuite (`python -m pytest tests`): 368 bestanden, 0 fehlgeschlagen** (83 s). Vorher 336. Neu:

| Datei | Tests | prüft unter anderem |
|---|---|---|
| `tests/test_h009_statistik.py` | 13 | Festwerte und Startwerte, Regressionswerte der Blockziehung und beider Bootstraps, p-Formel und Zentrierung, Grenze T ≤ 498, Größe 4,99 % unter Austauschbarkeit, Clopper-Pearson, Grenzkennzeichnung mit Holm, PSR(0) = DSR(N = 1), ungültige F1-Ziehungen, grobe Niveaukontrolle unter H0 |
| `tests/test_h009_auswertung.py` | 12 | Festwerte; Zufallsstrategie mit A-eigenem Pfad = A (exakt gleiche Renditen und Orders); kein Vorgriff (A, Zufall, Benchmark); Kontostart in bar ab 05.12.2026, 1 096 Renditen; Kalenderbezug und Lücken; Wiederholbarkeit und Hürdenreihenfolge; V-1-Abbruch; Abbruch bei falscher Pfad-Prüfsumme und bei fehlender Kerze 04.12.2029; Kalibrierung und Prüfsumme; Zwischenstand ohne Tests; alle sechs Hürden durchlaufbar |
| `tests/test_funding_auswertung.py` | 7 | Festwerte, Paarung Zustand vor Rendite, Mindestbedingungen, Abdeckung, eingebauter Effekt, Wiederholbarkeit, Verschiebungstest ohne Zufall |

**Probelauf in voller Größe** (künstliche Kurse mit Auf- und Abwärtsphasen, keine Marktdaten, kein Ergebnis über
Strategie A):

| Schritt | Dauer |
|---|---|
| V-2, 9 999 Ziehungen | 1,1 s |
| V-3, 9 999 Ziehungen (je Benchmark) | 1,3 s |
| 9 999 Zufallspfade erzeugen, Prüfsumme | 7,8 s, Prüfsumme stimmt |
| V-4, 9 999 Kontoläufe | 270 s |

Beobachtung im Probelauf: Auf diesen künstlichen Kursen lösten viele Zufallsstrategien die Notbremse (30 %) aus und
hielten danach im Mittel nur 5 % BTC. Das folgt aus der Regel, dass Zufallsstrategien denselben Risiko-Agenten haben.
Es bedeutet: **V-4 misst auch, ob A die Notbremse vermeidet.** Das gehört zum Nutzen des Trend-Timings, wird aber im
Bericht über die berichteten Orderzahlen und Anteile sichtbar gemacht. Für echte Kurse sagt der Probelauf nichts.

## 7. Offene Risiken

| Nr. | Risiko | Schwere | Umgang |
|---|---|---|---|
| R1 | **Geringe Teststärke** (etwa ±0,6 Sharpe nach 3 Jahren) | hoch, strukturell | „nicht bestätigt“ ist kein Gegenbeweis |
| R2 | **V-4: Austauschbarkeit nur näherungsweise**, wahres Niveau unbekannt; Markov-Kette erster Ordnung; Notbremse wirkt in den Zufallsstrategien mit | mittel | offen benannt; Orderzahl und Anteil werden berichtet |
| R3 | **V-2 und V-6 nicht unabhängig** | gering | nicht als zwei Belege deuten |
| R4 | **Branch-Schutz im privaten Repository** nur mit GitHub Pro | mittel | sonst Integritätsprüfung (erkennbar, nicht verhindert) |
| R5 | **Binance von GitHub-Servern aus gesperrt** | mittel | ohne erfolgreichen Verbindungstest keine Aktivierung |
| R6 | **F1 wahrscheinlich „nicht auswertbar“** | mittel | hingenommen, keine Anpassung |
| R7 | **(c) kein Vergleich gleicher Quote**, falls A deutlich von 23 % abweicht | gering | tatsächlichen Anteil berichten |
| R8 | **Bitstamp-Ausfall oder Datenänderung** bis 2029 | gering | Sicherungsabruf; über 21 fehlende Tage „nicht ausreichend bewertbar“ |
| R9 | **Rechenumgebung 2029** (pandas- oder NumPy-Änderungen) | gering bis mittel | Versionen festgehalten; Pfade über Prüfsumme gesichert; Abweichungen werden berichtet |
| R10 | **Handels-Repository:** Ruleset für `main` deaktiviert und ohne Ziel | mittel, unabhängig von H-009 | Ziel „Default branch“ setzen und aktivieren (deine Einstellung) |
| R11 | **Lizenz** der Binance-API-Daten nicht ausdrücklich geregelt | gering | private Ablage, keine Veröffentlichung |
| R12 | **Späte Aktivierung** verkürzt nur Teil F | gering | ausgewertet wird die Überschneidung |

Erledigt gegenüber dem letzten Bericht: Monte-Carlo-Streuung von V-2/V-3 (jetzt 9 999 Ziehungen).

## 8. Empfehlung

1. **Hauptplan Fassung 4 und Ergänzung F Fassung 5 freigeben.** Alle Parameter, Startwerte, Schwellen und Regeln stehen
   fest (Hauptplan Abschnitt 12) und sind als getesteter Code hinterlegt.
2. **Unabhängig von H-009:** Ruleset für `main` mit Ziel „Default branch“ aktivieren (R10).
3. **Nach der Freigabe** nur nacheinander und jeweils mit deiner ausdrücklichen Zustimmung:
   1. privates Repository anlegen und Einstellungen setzen
   2. Code übertragen, Prüfsummen protokollieren
   3. Verbindungstest (nur ping und time)
   4. Aktivierung der Funding-Erfassung

   Eine Kalibrierung oder sonstige Anpassung ist nicht mehr vorgesehen.

Ich stoppe hier und warte auf deine Entscheidung.
