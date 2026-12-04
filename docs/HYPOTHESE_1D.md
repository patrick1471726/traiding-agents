# Hypothese H-1d: Long-only, nur Zeitebene 1d, Haltedauer 3 Tage

Stand 04.12.2026. Diese Variante ist **vor** jeder Ergebnisrechnung festgelegt. Bisher wurden für sie keine Renditen
berechnet, weder auf den Testfenstern noch im Tresor. Der Tresor (ab 04.09.2026) ist geschlossen. Live- und
Paper-Konfiguration sind unverändert. Code: `core/hypothese_1d.py`, Tests: `tests/test_hypothese_1d.py`.

## 1. Die Variante

| Parameter | Champion (Live) | **H-1d** | Grund |
|---|---|---|---|
| Seiten (`sides`) | beide | **nur Long** | Short ist in der Ursachenanalyse schon vor Kosten negativ |
| Zeitebenen (`tw`) | 15m 0,20 / 1h 0,30 / 4h 0,25 / 1d 0,25 | **15m 0 / 1h 0 / 4h 0 / 1d 1** | 1d ist die einzige Ebene mit positivem Beitrag |
| Agentengewichte (`aw`) | Live (A_basis) | unverändert | Auf 1d wirken Technik 0,40, Struktur 0,25 und Flow 0,10. Handelszeiten gibt es nur auf 15m und fällt damit weg |
| Stop-Grundlage (`atr_tf`) | ATR 1h | **ATR 4h** | siehe Abschnitt 2.3 |
| Haltedauer (`max_hold`) | 96 Kerzen (1 Tag) | **288 Kerzen (3 Tage)** | siehe Abschnitt 2 |
| Schwelle (`threshold`) | 0,2 | 0,2 | unverändert |
| Konflikt (`max_conflict`) | 0,5 | 0,5 | unverändert |
| Stop-Faktor (`atr_mult`) | 2,0 | 2,0 | unverändert |
| Ziel (`rr`) | 3,0 × Stopabstand | 3,0 | unverändert |
| Bias-Sperre, Pausen, Sperrzeiten | 0,1 / 0 / keine | unverändert | |
| Risk Gate, Kosten, Startkapital | wie live | unverändert | |

**Regel in Worten:** Long-Einstieg zur nächsten 15m-Eröffnung, sobald der Tages-Score (gewichteter Mittelwert von
Technik, Struktur und Flow auf der **abgeschlossenen** Vortageskerze) mindestens 0,2 beträgt und der Konflikt höchstens
0,5. Der Stop liegt 2 × ATR(4h) unter dem Einstieg, das Ziel 6 × ATR(4h) darüber. Spätestens nach 3 Tagen wird zum
Schlusskurs verkauft. Ist das Signal danach noch an, folgt ein neuer Trade mit neuen Kosten. Es ist immer höchstens
eine Position offen.

Die Variante ist nur zur Prüfung gedacht. Live- und Paper-Betrieb kennen weder „nur Long“ noch die 1d-Gewichtung.
Für eine Übernahme wären Codeänderungen am Live-Teil nötig, und die stehen hier nicht zur Entscheidung.

## 2. Begründung der Haltedauer (ohne Parametersuche)

### 2.1 Regel, festgelegt vor der Rechnung

> max_hold = Median der Dauer zusammenhängender Long-Signal-Phasen des 1d-Scores (Score ≥ 0,2 und Konflikt ≤ 0,5),
> gerundet auf ganze Tage.

Die Regel nutzt nur das Signal selbst, also wann es an und aus ist, und **keine Kursentwicklung danach**. Sie kann
deshalb nicht auf Gewinne zugeschnitten sein. Datengrundlage: 28.10.2021 (nach 250 Tagen Vorlauf) bis 04.08.2026, das
Ende des letzten Testfensters. Embargo und Tresor wurden nicht geladen.

### 2.2 Ergebnis

| Kennzahl | Wert |
|---|---|
| Tage im Zeitraum | 1 742 |
| davon Long-Signal | 399 (22,9 %) |
| Long-Signal-Phasen | 42 |
| Dauer: Median | **3 Tage** |
| Dauer: Mittel / 25 % / 75 % / längste | 9,5 / 2 / 7,75 / 68 Tage |
| Phasen von nur 1 Tag | 24 % |

Daraus folgt eine **Haltedauer von 3 Tagen = 288 Kerzen**. Der Wert ist auch im bisherigen Raster des Optimierers
(24, 48, 96, 192, **288**, 480) enthalten. Dadurch hat H7 echte Nachbarn (192 und 480), und es wurde kein neuer Wert
erfunden.

Bisherige Messungen, die dazu passen. Sie haben die Wahl **nicht** bestimmt. Es handelt sich um das Gesamtsystem aus
Lauf 2, nicht um H-1d:

| Long-only, Gesamtsystem | Profitfaktor Training | Profitfaktor Test |
|---|---|---|
| Haltedauer 1 Tag | 0,57 | 0,56 |
| Haltedauer 3 Tage | 0,67 | 0,66 |
| Haltedauer 5 Tage | 0,74 | 0,70 |

Längere Haltedauer war in Training und Test gleichgerichtet besser, aber immer deutlich verlustreich. In der
Ursachenanalyse waren Trades mit Zeitausstieg vor Kosten positiv (+0,32 % Konto je Trade), Stop-Ausstiege nach
median 8 Stunden stark negativ.

### 2.3 Warum der Stop mitwachsen muss

Mit dem Live-Stop (2 × ATR 1h, Median 1,33 % Abstand) würde eine Haltedauer von 3 Tagen kaum greifen. Schon bei 1 Tag
endeten 49 % der Trades nach median 8 Stunden am Stop. Der Tageskurs schwankt im Median um 3,7 % (ATR 1d). Die
Hypothese „größere Bewegung je Trade, damit die Kosten weniger ins Gewicht fallen“ setzt einen Stop voraus, der zum
Zeithorizont passt. Die einzige vorhandene längere Grundlage ist **ATR 4h** (Median 1,38 %):

| | Stop | Ziel | Kosten (60 bp + Leihe für die Haltedauer) als Anteil am Stop |
|---|---|---|---|
| Live (ATR 1h × 2) | 1,33 % | 3,98 % | 47 % |
| H-1d (ATR 4h × 2) | 2,77 % | 8,30 % | 25 % |

Faktor 2 und Ziel 3 bleiben wie live. Es gibt keine Feinabstimmung.

## 3. Kostenrechnung: 60 bp je Runde und 0,23 % Kontoeffekt

Beide Zahlen meinen dasselbe, nur auf eine andere Bezugsgröße bezogen.

**a) Kosten auf den Preis (Positionswert), je Runde:**

| Posten | je Seite | Runde (Kauf und Verkauf) |
|---|---|---|
| Gebühr Bitvavo (Annahme) | 0,25 % | 0,50 % |
| Slippage (Annahme) | 0,05 % | 0,10 % |
| **Summe** | 0,30 % | **0,60 % = 60 bp** |
| Leihgebühr Margin | | + 0,03 % je Tag Haltedauer |

**b) Positionsgröße.** Das Risk Gate rechnet:
`Positionswert = min( 5 % Konto ÷ (Stopabstand + Kosten) ; 5 % Margin × Hebel 10 = 50 % Konto ) × Verkleinerung`.

- Mit dem Live-Stop: 5 % ÷ (1,33 % + 0,63 %) ≈ 255 % des Kontos. Die Margin-Grenze von **50 %** ist kleiner und
  greift deshalb **immer**. Das Risikobudget von 5 % je Trade wird nie ausgeschöpft. Der tatsächliche Verlust am Stop
  beträgt nur etwa 0,5 × 1,96 % ≈ **1,0 % des Kontos**.
- Verkleinerung: Nach 2 Verlusten in Folge wird die Position halbiert, nach 3 geviertelt (mindestens 25 %).
- Im Gesamtsystem ergab das im Mittel **37 % des Kontos** je Position, wegen der vielen Verlustserien weniger als 50 %.

**c) Kontoeffekt = Positionsanteil × Kosten auf den Preis:**

| | Positionsanteil | Kosten auf den Preis | **Kosten in % Konto** |
|---|---|---|---|
| volle Größe, 1 Tag | 0,50 | 0,60 % + 0,03 % = 0,63 % | 0,315 % |
| Gesamtsystem, gemessen | 0,37 im Mittel | 0,62 % im Mittel | **0,228 %** (0,37 × 0,62 %) |
| H-1d, volle Größe, 3 Tage | 0,50 | 0,60 % + 0,09 % = 0,69 % | 0,345 % |

**d) Folge für die Schwelle:** Ein Trade ist erst dann nach Kosten positiv, wenn die Kursbewegung in Trade-Richtung im
Mittel größer ist als **0,60 % plus Leihe**, unabhängig von der Positionsgröße. Die Größe skaliert Gewinn und Kosten
gleich. Zum Vergleich gemessen: Im Gesamtsystem lag die mittlere Bewegung bei +0,03 %, in „nur 1d“ bei +0,06 %. Beides
ist rund ein Zehntel dessen, was nötig wäre.

**e) Bei H-1d am Stop und am Ziel (volle Größe):** Am Stop verliert ein Trade 0,5 × (2,77 % + 0,69 %) = **1,73 % des
Kontos**, am Ziel gewinnt er 0,5 × (8,30 % − 0,69 %) = **3,80 % des Kontos**. Vor Kosten gleichen sich Stop und Ziel bei
einer Zielquote von 25 % aus, nach Kosten erst bei 31 %. Das gilt ohne Zeitausstiege, die das Bild verschieben.

## 4. Technische Abbildung im bestehenden Backtest

Die Variante läuft **ohne Änderung** an `simulate`, am Risk Gate oder am Optimierer. Nur die Zeitebenen-Gewichtung
„nur 1d“ ist neu. Sie steckt bewusst in einem eigenen Modul, damit die automatische Suche sie nicht aufnimmt.

Geprüft mit `tests/test_hypothese_1d.py` (10 Tests, nur künstliche Daten):

| Prüfung | Ergebnis |
|---|---|
| Parameter genau wie in Abschnitt 1, nur 4 Abweichungen vom Champion | bestanden |
| nicht im Suchraum des Optimierers, nicht live-fähig markiert | bestanden |
| Score nur aus 1d (Technik, Struktur, Flow mit Live-Gewichten), innerhalb eines Tages konstant, Bias = Score | bestanden |
| keine Zukunftsdaten: Score, Bias und Konflikt auf abgeschnittenen Daten exakt gleich | bestanden |
| nur Long-Trades; Stop 2 × ATR(4h), Ziel 6 × ATR(4h); höchstens 288 Kerzen | bestanden |
| Zeitausstieg genau nach 288 Kerzen, Wiedereinstieg erst zur übernächsten Eröffnung | bestanden |
| Kosten je Trade = 0,6 % + 0,03 % × Tage; Positionsanteil höchstens 50 % | bestanden |
| H7-Nachbarn sind genau max_hold 192 und 480 | bestanden |
| Zufallsrichtungstest (für H8) läuft mit der Variante | bestanden |
| keine Importe aus Live-, Konto- oder Ordercode | bestanden |

Zwei Eigenheiten muss man kennen:
- Nach einem Zeitausstieg wird bei weiter aktivem Signal sofort neu eingestiegen und es fallen erneut 0,6 % an. Eine
  Signalphase von 9 Tagen kostet also mindestens 3 Runden.
- Der Zufallstest in H8 dreht die Richtung zufällig. Bei Long-only in einem steigenden Markt schlägt die Variante den
  Zufall schon durch die Marktrichtung, also ohne eigenes Können (siehe Abschnitt 5, H8).

## 5. Prüfplan H1 bis H8

Die Reihenfolge ist dieselbe wie im Optimierer: **H1 → H2 → H5 → H4 → H3 → H6 → H7 → H8**. Abbruch bei der ersten nicht
bestandenen Hürde. H1 bis H7 laufen auf den 51 Testfenstern und ihren Trainingsfenstern. **Der Tresor wird nur
geöffnet, wenn H1 bis H7 bestanden sind.** Keine Hürde wird gelockert. Gemessen wird gegen den Champion, die
Live-Konfiguration. Daten: Prüfsumme `39411ccdfaf56a90`, Plan identisch mit `plan.json`.

| Hürde | Anforderung (unverändert) | was bei H-1d gemessen wird |
|---|---|---|
| H1 Datenmenge | ≥ 60 Test-Trades **und** in ≥ 2/3 der Fenster (34 von 51) ≥ 5 Trades | Trades gesamt und je Fenster |
| H2 Champion | Test-Bewertung ≥ Champion + 0,1, Training besser, in ≥ 60 % der abweichenden Fenster besser | Bewertungszahl, Fenstervergleich, Vorzeichentest |
| H5 Seiten | Long allein nach Kosten Erwartung ≥ 0 (ab 10 Trades) | Long-Erwartung je Trade |
| H4 Phasen | in keiner Marktphase (≥ 10 Trades beide) mehr als 2 % Konto schlechter als der Champion | 6 Phasen |
| H3 Kosten | bei Kosten × 1,5, × 2 und bei Einstieg 1 Kerze später: Summe ≥ 0 **und** ≥ Champion | 3 Stresstests |
| H6 Statistik | gepaarter Bootstrap p < 0,05 **und** DSR ≥ 0,95 | Tagesreihe gegen Champion. Zahl der Versuche ehrlich: 100 (Lauf 1) + 400 (Lauf 2) + 17 (Analyse) + 1 = **518** |
| H7 Nachbarn | max_hold 192 und 480 (sonst gleich) je ≥ Champion | 2 Nachbarläufe |
| H8 Tresor | einmalig, ≥ 15 Trades, Summe ≥ 0 und ≥ Champion, Zufallstest p ≤ 0,05 | 04.09.–04.12.2026, ein Blick |
| zusätzlich „belastbar“ | Tagesreihe signifikant besser als nicht handeln (nach Mehrfachtest) | sonst Status „Forschungs-Champion“ |

**Vorschlag zur Ergänzung von H8 (nur mit deiner Zustimmung, verschärft und lockert nichts):** Zusätzlich die
Buy-and-hold-Rendite des Tresors und das Ergebnis „Long zu zufälligen Zeitpunkten mit gleicher Zahl und Dauer der
Trades“ ausweisen. Nur so lässt sich Können von Marktrichtung trennen.

### Ergebnisfreie Vorprüfung: H1 ist voraussichtlich nicht erreichbar

Gezählt wurde nur, an wie vielen Tagen je Testfenster das Long-Signal aktiv ist. Dabei wurden keine Kurse nach dem
Signal und keine Trades verwendet:

`0 0 0 1 0 1 0 8 24 18 29 0 0 22 1 0 8 30 30 8 1 30 4 0 3 0 11 0 2 8 30 15 9 2 4 10 19 1 10 6 4 3 0 0 7 0 4 9 11 0 2`

- In **15 von 51** Fenstern gibt es **keinen** Signaltag, dort entstehen sicher 0 Trades. Damit sind höchstens 36
  Fenster mit ≥ 5 Trades möglich.
- Weitere 8 Fenster haben nur 1 oder 2 Signaltage. 5 Trades sind dort bei 3 Tagen Haltedauer und einem Stop von rund
  2,8 % praktisch ausgeschlossen. Damit bleiben höchstens etwa 28 Fenster. **H1 verlangt 34.**
- Selbst mit der hohen Trade-Rate der bisherigen „nur 1d“-Variante (1,5 Trades je Signaltag, enger Stop, 1 Tag
  Haltedauer) kämen nur etwa 26 Fenster auf ≥ 5 Trades.

**Folge:** Nach den festgelegten Hürden endet H-1d mit sehr hoher Wahrscheinlichkeit bei H1 als **„nicht ausreichend
bewertbar“**. Der Tresor würde dann **nicht** geöffnet. Auch für H8 ist die Datenmenge knapp. Bei 23 % Signaltagen
entfallen auf 91 Tresortage rund 21 Signaltage, und das dürfte eher unter als über 15 Trades ergeben. Auf die
Tresordaten selbst wurde dafür nicht geschaut.

Das ist kein Fehler der Variante, sondern eine Eigenschaft seltener Tagessignale. H1 ist für häufig handelnde
Intraday-Systeme ausgelegt. Eine Anpassung von H1 für seltene Signale wäre eine **Regeländerung**. Sie dürfte nur vor
jeder Ergebnisrechnung und mit deiner Zustimmung erfolgen und wäre im Bericht als solche zu kennzeichnen.

## 6. Ablauf nach Freigabe

1. Ein Lauf mit genau `HYPOTHESE` aus `core/hypothese_1d.py` (Commit-Stand wird festgehalten).
2. H1 bis H7 auf den Testfenstern, in der obigen Reihenfolge, mit Abbruch bei der ersten nicht bestandenen Hürde.
3. Nur wenn alle bestanden sind: ein Blick in den Tresor (H8). Das wird als Tresorblick protokolliert (höchstens 3 je Tresor).
4. Ergebnis mit allen Zahlen dokumentieren, auch bei Abbruch. Kein Champion-Wechsel im Paper-Betrieb, keine Änderung an Live oder Paper.
