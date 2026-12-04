# Ursachenanalyse System v1

Stand 04.12.2026. Reine Auswertung: Es wurde nichts an der Strategie, an der Live- oder an der Paper-Konfiguration
geändert, und es lief keine Optimierung. Rohdaten aller Zahlen: `docs/analyse_system_v1.json`. Reproduzierbar mit
`run_analyse_v1.py` (Code: `core/analyse_v1.py`).

## 1. Ergebnis in einem Satz

**System v1 hat vor Kosten keinen Vorteil, und das gilt für jeden Agenten und jede Zeitebene. Der Verlust von
−0,23 % des Kontos je Trade besteht fast vollständig aus Gebühren und Slippage. Die kurzfristigen Signale (15 Minuten
bis 4 Stunden) zeigen im Mittel sogar leicht in die falsche Richtung.**

## 2. Grundlage

| | |
|---|---|
| Daten | Bitvavo BTC-EUR, 15-Minuten-Kerzen, 20.02.2021 bis 04.12.2026 (202 450 Kerzen). Prüfsumme `39411ccdfaf56a90`, identisch mit dem Optimierungslauf |
| Testfenster | dieselben 51 Walk-Forward-Testfenster zu je 30 Tagen (28.05.2022 bis 04.08.2026), ausschließlich diese |
| Tresor | ab 04.09.2026, **nicht verwendet** |
| Konfiguration | Live-Standardwerte: Schwelle 0,2, Konflikt ≤ 0,5, Stop 2 × ATR(1h), Ziel 3 × Stop, max. 24 h, Risk Gate wie live |
| Kosten | Gebühr 0,25 % + Slippage 0,05 % je Seite (0,6 % Kursbewegung je Runde) + 0,03 %/Tag Leihgebühr |
| Begriffe | **brutto** = Ergebnis vor Gebühren und Slippage, **netto** = nach Kosten. Angaben „% Konto je Trade“ beziehen sich auf das Konto. Eine Position ist im Mittel 37 % des Kontos groß (Hebel 10, Margin höchstens 5 %), deshalb kosten 0,6 % Kursbewegung rund 0,23 % des Kontos |
| Markt im Testzeitraum | BTC stieg von 26 646 € auf 55 644 €. Der Median-Monat lag bei +2,4 % |

## 3. Kosten gegen Signal: die Hauptursache

| Gesamtsystem (live) | Wert |
|---|---|
| Trades | 749 |
| **brutto je Trade** | **+0,003 % Konto** (p = 0,46 für „> 0“, also nicht von null unterscheidbar) |
| Kosten je Trade | 0,228 % Konto |
| netto je Trade | −0,225 % Konto (90-%-Intervall −0,28 % bis −0,17 %) |
| Profitfaktor netto | 0,52 |
| Testfenster im Plus | 5 von 51 |
| Kostenfaktor, bei dem das Ergebnis 0 wäre | 0,01. Die Kosten müssten also um 99 % sinken |

Die Kosten sind nicht „zu hoch für einen kleinen Vorteil“. **Es gibt keinen Vorteil, den sie auffressen könnten.**
Auch mit halben Kosten bliebe das System klar im Minus.

## 4. Agenten einzeln (gleiche 51 Testfenster, Long und Short getrennt)

Brutto und netto in % des Kontos je Trade.

| Variante | Trades | brutto | netto | PF | Long: n / brutto | Short: n / brutto |
|---|---|---|---|---|---|---|
| Gesamtsystem | 749 | +0,003 | −0,225 | 0,52 | 393 / +0,053 | 356 / −0,052 |
| nur Technik | 1 248 | +0,012 | −0,207 | 0,53 | 615 / +0,028 | 633 / −0,004 |
| nur Struktur | 1 102 | +0,008 | −0,214 | 0,52 | 625 / +0,012 | 477 / +0,002 |
| nur Flow | 8 | −0,147 | −0,454 | 0,46 | 5 / −0,210 | 3 / −0,043 |
| nur Handelszeiten | 0 | – | – | – | – | – |
| ohne Technik | 568 | +0,025 | −0,211 | 0,57 | 338 / +0,036 | 230 / +0,009 |
| ohne Struktur | 880 | +0,003 | −0,225 | 0,52 | 434 / +0,028 | 446 / −0,022 |
| ohne Flow | 935 | −0,007 | −0,232 | 0,51 | 488 / +0,008 | 447 / −0,023 |
| ohne Handelszeiten | 777 | +0,003 | −0,227 | 0,52 | 410 / +0,045 | 367 / −0,045 |

Signalqualität ohne Handelsmechanik: mittlere Kursbewegung in Signalrichtung, Einstieg zur nächsten Eröffnung,
gemittelt über die 51 Fenster. Zum Vergleich: Eine Runde kostet **60 bp** (Basispunkte, 1 bp = 0,01 %).
„IC“ ist die Rangkorrelation zwischen Signal und späterer Kursbewegung. Positiv heißt, das Signal zeigt in die
richtige Richtung, negativ heißt, in die falsche.

| Baustein | Long 4 h | Short 4 h | Long 24 h | Short 24 h | IC 1 h (t-Wert) | IC 24 h (t-Wert) |
|---|---|---|---|---|---|---|
| Technik 15m | +1,0 bp | −1,5 bp | +6,4 bp | −8,7 bp | −0,017 (−4,2) | −0,022 (−2,0) |
| Technik 1h | +1,1 | −1,4 | +4,0 | −9,3 | −0,002 (−0,4) | −0,025 (−1,6) |
| Technik 4h | −0,1 | −2,2 | −5,3 | −17,8 | −0,004 (−1,0) | −0,054 (−2,9) |
| Technik 1d | −0,0 | +0,7 | −3,1 | −0,8 | −0,000 (−0,1) | −0,019 (−0,8) |
| Struktur 15m | −1,0 | −3,9 | +5,5 | −10,9 | **−0,041 (−8,0)** | −0,030 (−2,8) |
| Struktur 1h | +0,9 | −2,2 | +7,3 | −7,4 | −0,015 (−3,9) | −0,037 (−2,0) |
| Struktur 4h | +0,7 | −2,5 | +2,0 | −15,5 | −0,003 (−0,7) | −0,042 (−2,0) |
| Struktur 1d | −0,6 | −3,7 | −10,6 | −16,5 | −0,009 (−1,8) | −0,071 (−2,7) |
| Flow 15m | +1,1 | −4,9 | +1,0 | −15,6 | −0,014 (−3,8) | −0,016 (−3,2) |
| Flow 1h | +5,1 | −9,0 | +8,8 | −17,6 | −0,007 (−1,6) | −0,017 (−1,8) |
| Flow 4h | +6,3 | −6,8 | +13,3 | −8,8 | −0,003 (−0,6) | −0,008 (−0,5) |
| Flow 1d | +4,8 | −4,9 | +4,1 | −1,4 | −0,001 (−0,2) | −0,043 (−1,9) |
| Handelszeiten 15m | −0,0 | −4,5 | +9,9 | −11,9 | **−0,045 (−9,5)** | −0,033 (−3,5) |
| **kombinierter Score** | −2,2 | −6,6 | −12,6 | **−32,8** | −0,025 (−4,9) | **−0,090 (−4,4)** |

Was die Zahlen zu den Agenten zeigen:

- **Technik:** Für sich genommen neutral. Brutto liegt nahe 0 (+0,012 %), die Short-Signale sind leicht negativ.
  Lässt man Technik weg, steigt das Bruttoergebnis leicht (+0,025 %), es bleibt aber weit unter den Kosten.
- **Struktur:** Der stärkste negative Zusammenhang auf 15 Minuten (IC −0,041, t = −8). Einen Ausbruch der
  Marktstruktur (BOS) als Fortsetzungssignal zu lesen, ist auf dieser Zeitebene im Mittel falsch.
- **Flow:** Fast immer neutral, nur auf etwa 7 % der Kerzen gibt er überhaupt eine Meinung ab. Allein entstehen 8
  Trades. Er ist praktisch wirkungslos. Seine Long-Signale sind die stärksten aller Bausteine (+13 bp über 24 h auf
  4h), aber statistisch nicht abgesichert (t = 0,8) und weit unter den Kosten.
- **Handelszeiten:** Allein entsteht kein einziger Trade. Der IC ist der negativste aller Bausteine (−0,045, t = −9,5):
  Die Kursbewegung seit Sitzungsbeginn setzt sich eher **nicht** fort.

## 5. Zeitebenen einzeln

| Variante | Trades | brutto | netto | PF | Fenster im Plus | Long brutto | Short brutto |
|---|---|---|---|---|---|---|---|
| nur 15m | 1 818 | −0,011 | −0,221 | 0,49 | 6/51 | −0,000 | −0,021 |
| nur 1h | 1 411 | −0,007 | −0,222 | 0,50 | 5/51 | +0,012 | −0,026 |
| nur 4h | 1 129 | −0,005 | −0,226 | 0,50 | 4/51 | +0,020 | −0,034 |
| nur 1d | 1 056 | **+0,015** | −0,206 | 0,52 | 6/50 | +0,016 | +0,012 |
| ohne 15m | 810 | **+0,033** | **−0,193** | **0,59** | **8/51** | **+0,064** | −0,003 |
| ohne 1h | 844 | −0,001 | −0,226 | 0,52 | 5/51 | +0,013 | −0,018 |
| ohne 4h | 927 | +0,001 | −0,219 | 0,52 | 6/51 | −0,012 | +0,014 |
| ohne 1d | 989 | −0,009 | −0,235 | 0,51 | 4/51 | +0,015 | −0,032 |

- **15m schadet am meisten.** Ohne 15m ist das Ergebnis am besten (brutto +0,033 %), mit nur 15m am schlechtesten.
  Das passt zu den stark negativen IC-Werten der 15m-Bausteine.
- **1d ist die einzige Zeitebene, die etwas beiträgt.** „Nur 1d“ ist allein brutto positiv, „ohne 1d“ ist schlechter
  als das Gesamtsystem. Im Gesamtsystem ist Technik 1d der einzige Baustein, dessen Zustimmung die Trades messbar
  verbessert: brutto +0,041 % bei Zustimmung (467 Trades) gegenüber −0,062 % bei Widerspruch (225 Trades).
- 1h und 4h sind neutral. Weglassen ändert fast nichts.
- **Keine** Zeitebene erreicht auch nur annähernd die Kosten. Selbst die beste Variante bräuchte 86 % geringere Kosten.

## 6. Long und Short getrennt

| | Long | Short |
|---|---|---|
| Trades | 393 | 356 |
| brutto je Trade | +0,053 % | −0,052 % |
| netto je Trade | −0,174 % | −0,283 % |
| Profitfaktor netto | 0,57 | 0,49 |

- Short ist in fast allen Varianten schon **vor Kosten negativ**. Die Short-Signale aller Bausteine verlieren über
  24 h 1 bis 18 bp, der kombinierte Score sogar 33 bp.
- Ein Teil davon erklärt sich durch den steigenden Markt im Testzeitraum (BTC +109 %). Der Abstand ist aber größer als
  dieser Trend allein: Short-Trades im Abwärtstrend mit hoher Schwankung verlieren brutto −0,19 % je Trade (68 Trades).
  Shorts werden offenbar oft in Gegenbewegungen eröffnet.
- Long ist brutto leicht positiv (+0,053 %), aber nur ein Viertel der Kosten.

## 7. Kombinationen und Widersprüche

Wie oft widersprechen sich die Bausteine auf den Testfenstern? Gezählt sind nur Kerzen, auf denen beide eine Meinung
haben:

| Paar | gegensätzlich | beide aktiv |
|---|---|---|
| Technik vs Struktur (je Zeitebene) | 32–40 % | 72–77 % der Kerzen |
| Technik vs Flow | 37–49 % | ca. 7 % |
| Struktur vs Flow | 2–17 % | ca. 7 % |
| Technik 15m vs 1d | 51 % | 73 % |
| Struktur 15m vs 1d | 49 % | 75 % |

- Die Zeitebenen sind praktisch **voneinander unabhängig**: 15m und 1d widersprechen sich in rund der Hälfte der Fälle.
  Der Durchschnitt über Zeitebenen hinweg mischt also überwiegend unzusammenhängende Meinungen.
- **Mehr Einigkeit hilft nicht:**

| Bausteine dafür (von 13) | Trades | brutto | netto |
|---|---|---|---|
| 5–6 | 178 | −0,023 % | −0,251 % |
| 7–8 | 390 | +0,027 % | −0,185 % |
| 9 und mehr | 180 | −0,021 % | −0,285 % |

- **Konfliktmaß:** Hohe Konflikte (0,25–0,5) sind am schlechtesten (98 Trades, brutto −0,153 %). Völlige Einigkeit
  (0–0,1) ist aber ebenfalls negativ (−0,016 %). Der Konfliktfilter grenzt nur den schlechtesten Bereich ab, einen
  Vorteil schafft er nicht.
- **Signalstärke:** Starke Signale sind schlechter, nicht besser. Bei |Score| ≥ 0,4 (32 Trades) liegt brutto bei −0,37 %,
  bei 0,3–0,4 (89 Trades) bei −0,05 %. Sehr einige, starke Signale treten auf, nachdem sich der Kurs schon stark bewegt
  hat, und dann folgt eher eine Gegenbewegung.
- **Übergeordneter Trend (Bias):** Alle 749 Trades liefen in Richtung des Bias. Der Bias-Filter greift also immer und
  liefert in dieser Form keine zusätzliche Unterscheidung.
- **Zustimmung einzelner Bausteine im Gesamtsystem:** Bei Technik 15m, Struktur 15m und Handelszeiten waren die Trades
  **gegen** die Meinung des Bausteins brutto besser als die Trades mit ihr. Brutto je Trade bei Zustimmung gegenüber
  Widerspruch:

| Baustein | Zustimmung | Widerspruch |
|---|---|---|
| Technik 15m | +0,002 % (628 Trades) | +0,127 % (64 Trades) |
| Struktur 15m | −0,014 % (591 Trades) | +0,169 % (101 Trades) |
| Handelszeiten | −0,019 % (407 Trades) | +0,081 % (108 Trades) |

  Die Widerspruchsgruppen sind klein, das Muster passt aber zu den negativen IC-Werten.

## 8. Ausstiege und Marktphasen

| Ausstieg | Trades | Kursbewegung im Mittel | brutto | netto | Haltedauer (Median) |
|---|---|---|---|---|---|
| Stop | 369 (49 %) | −1,62 % | −0,615 % | −0,841 % | 8 h |
| Ziel | 82 (11 %) | +4,48 % | +1,643 % | +1,421 % | 11 h |
| Zeit (24 h) | 298 (40 %) | +0,84 % | +0,316 % | +0,084 % | 24 h |

- Der Stop liegt im Median 1,47 % entfernt, das Ziel 4,42 %. Von den Trades, die Stop oder Ziel erreichen, erreichen
  nur 18 % das Ziel. Für einen Ausgleich vor Kosten wären bei diesem Verhältnis von Gewinn zu Risiko (3:1) 25 % nötig.
- Trades, die bis zum Zeitlimit laufen, sind im Mittel brutto positiv. Das ist ein Hinweis, dass der Stop im Verhältnis
  zum normalen Kursrauschen eng sitzt. Ob ein anderer Stop hilft, ist damit **nicht** gezeigt: Im Optimierungslauf
  half auch ein Stop von 4 × ATR nicht über die Kostenschwelle.

| Marktphase (Vortag) | Trades | brutto | netto |
|---|---|---|---|
| Aufwärts, hohe Schwankung | 47 | **+0,273 %** (Long +0,313 %) | +0,028 % |
| Seitwärts, niedrige Schwankung | 305 | +0,080 % | −0,144 % |
| Abwärts, niedrige Schwankung | 87 | −0,002 % | −0,249 % |
| Aufwärts, niedrige Schwankung | 190 | −0,063 % | −0,285 % |
| Abwärts, hohe Schwankung | 77 | −0,167 % (Short −0,187 %) | −0,416 % |
| Seitwärts, hohe Schwankung | 43 | −0,232 % | −0,426 % |

Nur Long-Trades im Aufwärtstrend mit hoher Schwankung kommen netto knapp über null. Bei 47 Trades ist das kein
belastbarer Befund.

## 9. Wie belastbar sind diese Aussagen?

**Belastbar:**
- Brutto ≈ 0 für das Gesamtsystem und alle 16 Varianten. Alle Intervalle schließen die Kosten deutlich aus, die
  Variante „nur Flow“ mit 8 Trades ausgenommen.
- Negative Zusammenhänge der 15m-Bausteine: t-Werte von −4 bis −9,5 über 51 zeitlich getrennte Fenster.
- Short ist vor Kosten schwächer als Long.

**Nur Hinweise, wegen kleiner Gruppen und vieler Vergleiche:**
- der Beitrag von Technik 1d
- die Ergebnisse je Marktphase
- die Widerspruchsgruppen
- die Stärke-Gruppen

Ausgewertet wurden 17 Handelsvarianten und 14 Signalreihen × 3 Horizonte. Bei so vielen Vergleichen sind einzelne
auffällige Werte auch durch Zufall zu erwarten.

**Wichtig für spätere Schritte:** Alle Erkenntnisse stammen aus den Testfenstern. Jede daraus abgeleitete Änderung ist
eine **Hypothese** und muss auf Daten geprüft werden, die hier nicht verwendet wurden: auf dem Tresor oder auf neuen
Kerzen nach dem 04.12.2026. Sonst würde der Test zur Auswahl.

## 10. Empfehlung

**Nicht weiterverfolgen:**
1. **Die 15-Minuten-Ebene als Trendsignal.** Sie hat den stärksten negativen Zusammenhang und verschlechtert jede Kombination.
2. **Den Agenten Handelszeiten.** Er erzeugt allein keine Trades, hat den negativsten IC (t = −9,5) und keinen positiven Beitrag.
3. **Den Agenten Flow in der jetzigen Form.** Er ist fast nie aktiv und erzeugt allein 8 Trades, ein Beitrag ist nicht messbar.
4. **Die Short-Seite.** Sie ist vor Kosten negativ, im steigenden Markt besonders.
5. **Weitere Parameter-Optimierung von System v1.** Das Problem ist die fehlende Signalqualität vor Kosten, nicht die Einstellung.

**Als Hypothese weiterverfolgen, nur mit neuer Prüfung:**
6. **Längere Zeitebene, insbesondere Technik 1d, Long-orientiert.** Sie ist die einzige Komponente mit positivem
   Beitrag, und das passt zum Tages-Trend-Ensemble (Strategie A), das über 15 Jahre robust war. Die Kostenlogik spricht
   ebenfalls dafür: Bei 0,6 % Kosten je Runde und Signalen von wenigen Basispunkten auf 15m bis 4h kann ein
   Intraday-System nur mit erheblich größeren Kursbewegungen je Trade bestehen, also mit längeren Haltedauern und
   selteneren Trades.
7. **Kurzfristige Gegenbewegung (Mean-Reversion).** Die negativen IC-Werte deuten darauf hin, dass sich kurzfristige
   Bewegungen eher umkehren. Auch umgekehrt eingesetzt bleibt der Effekt aber klein: Der kombinierte Score
   „umgedreht“ ergäbe über 24 h etwa 13 bis 33 bp, und damit **weniger als die Kosten von 60 bp**. Als eigenständige
   Strategie ist das deshalb nach heutigem Stand nicht tragfähig. Allenfalls kommt es als Filter in Frage (z. B. nicht
   in überdehnte Bewegungen einsteigen).

**Zum Paper-Betrieb:** Er läuft mit genau der hier untersuchten Konfiguration. Nach dieser Analyse ist dort im Mittel
ein Verlust von rund 0,2 % des Kontos je Trade zu erwarten. Ob er weiterläuft, pausiert wird oder durch eine andere
Strategie ersetzt wird, entscheidest du. Diese Analyse ändert daran nichts.

**Konkreter nächster Schritt (braucht deine Freigabe):** Eine vorab festgelegte Hypothese aus Punkt 6 (z. B. „Long-only,
nur Zeitebene 1d, längere Haltedauer“) als **eine** Variante auf dem Tresor prüfen. Ein Blick, keine Suche, mit allen
Hürden H1 bis H8. Fällt sie durch, ist System v1 als Intraday-Ansatz aus meiner Sicht abzuschließen.
