# Stopp, Ziel und Bootstrap-Niveau auf künstlichen Daten (Arbeitspakete A5 und A7)

Stand 04.12.2026. **Alle Zahlen stammen aus erfundenen Kursen.** Sie sagen nichts über Bitcoin aus. Sie prüfen nur, ob
Simulator und Tests das tun, was die Theorie verlangt, und welche Fallstricke es gibt. Rohdaten:
- `forschung/ergebnisse/sim_stopp_ziel_kuenstlich.json`
- `forschung/ergebnisse/niveau_bootstrap.json`

## 1. Erzeugen Stopp und Ziel allein einen Vorteil? (A5)

**Aufbau:**
- Kurse als geometrische Brownsche Bewegung mit 3,5 % Tagesschwankung.
- Stundenkerzen, Hoch und Tief aus 60 Teilschritten.
- 1 000 Tage, 6 Pfade je Zeile.
- Einstieg immer, sobald keine Position offen ist, mit Seite unabhängig vom Kurs.
- Risiko 1 % je Trade, höchstens 60 Tage Haltedauer.
- Ergebnis in **R**, also in Vielfachen des geplanten Verlusts beim Stopp.
- Kosten wie im Projekt: 0,25 % Gebühr und 0,05 % Slippage je Seite.

| Fall | Ergebnis |
|---|---|
| Ohne Drift, vor Kosten | Alle 20 Kombinationen (Stopp 1–12 %, Ziel keins/1R/2R/3R) liegen innerhalb von etwa 2 Standardfehlern um 0 R. Beispiele: SL 1 %/TP 1R −0,006 ± 0,005 R; SL 2 %/TP 2R +0,007 ± 0,015 R. Die Trefferquote folgt dem Verhältnis: 1R → 50 %, 2R → 34 %, 3R → 25 % |
| Ohne Drift, nach Kosten | Je enger der Stopp, desto schlechter: SL 1 % ≈ −0,38 R je Trade, SL 2 % ≈ −0,23 R, SL 4 % ≈ −0,09 bis −0,14 R. Die Konten mit engen Stopps verlieren fast alles (Median-Endwert 3 von 300) |
| Drift +0,1 %/Tag, nur Long, nach Kosten | Enge Stopps bleiben klar negativ (SL 1 % ≈ −0,37 R). Weite Stopps mit Ziel liegen leicht positiv (SL 12 %/TP 3R +0,22 ± 0,11 R), weil sie die Drift länger halten. Kein Wert ist deutlich von null verschieden |

**Lesart:**
1. Stopp und Ziel verändern Trefferquote und Gewinn-Verlust-Verhältnis, **aber nicht den Erwartungswert**. Das sagt der
   Optional-Stopping-Satz voraus, und der Simulator bestätigt es.
   - Eine hohe Trefferquote ist deshalb kein Qualitätsmerkmal.
   - Ein Profitfaktor ohne Einstiegsvorteil ist es auch nicht.
2. Kosten wirken in R umgekehrt proportional zum Stoppabstand. Bei 0,6 % Kosten je Runde kostet ein 1-%-Stopp etwa
   0,4 R je Trade. Bei 12 % sind es etwa 0,05 R.
3. Ein Vorteil muss aus dem **Einstieg** oder einer **Drift** kommen. Die Ausstiegsregel entscheidet nur, wie viel davon
   nach Kosten übrig bleibt.
4. **Optimierung ist hier gefährlich.** Selbst auf diesen erfundenen Daten ohne jeden Effekt schwanken einzelne Zeilen
   um ±0,3 R. Eine Rastersuche über 20 Kombinationen findet daher fast sicher eine „gute“, die reiner Zufall ist.

### Methodischer Fund: Tageskerzen sind für enge Stopps zu grob

Wird Stopp **und** Ziel in derselben Kerze erreicht, zählt im Simulator der Stopp. Das ist pessimistisch, aber nötig,
weil die Reihenfolge innerhalb der Kerze unbekannt ist. Solche Ausstiege heißen „STOPP_MEHRDEUTIG“.

| Tageskerzen, vor Kosten, TP 1R | mittleres R | mehrdeutige Ausstiege |
|---|---|---|
| SL 1 % | −0,52 | 53 % |
| SL 2 % | −0,14 | 15 % |
| SL 4 % | −0,00 | 0,3 % |

Auf Stundenkerzen sind dieselben Fälle unverzerrt (null mehrdeutige Ausstiege).

**Folgerung für jede künftige Prüfung:** Stopps unter etwa der doppelten typischen Kerzenspanne sind mit diesen
Kerzen **nicht ehrlich bewertbar**. Bei BTC täglich heißt das: Stopps von 1–2 % brauchen Intraday-Daten. Der Anteil
mehrdeutiger Ausstiege wird deshalb in jedem Bericht angegeben.

**Korrektur während der Arbeit:** Ein erster Lauf zeigte vor Kosten scheinbar +0,14 R bei SL 1 %/TP 2R, also rund
5 Standardfehler über null. Dafür gab es zwei Ursachen:
- Hoch und Tief wurden aus nur 12 Teilschritten gebildet. Die Schranken wurden zu spät erkannt, aber exakt auf der
  Schranke gefüllt. Das macht beide Schranken effektiv weiter und hebt die Zielquote bei 1 %/2 % über 1/3.
- R war auf das Startkapital statt auf das Risiko beim Einstieg bezogen.

Beides ist behoben: 60 Teilschritte, und R kommt aus dem Simulator (`risiko_betrag` je Trade). Danach stimmen die
Werte mit der Theorie überein. Der erste Lauf ist überschrieben und wurde nicht verwendet.

## 2. Halten die Bootstrap-Tests ihr Niveau bei dicken Rändern? (A7)

**Aufbau:**
- gemeinsamer GARCH(1,1)-Varianzprozess (α 0,10, β 0,85);
- t-verteilte Innovationen mit 4 Freiheitsgraden;
- zwei Reihen mit Korrelation 0,8;
- 1 096 Tage wie in H-009;
- Block 20, 499 Ziehungen, 400 Läufe je Zeile.

Der Standardfehler einer Quote um 5 % beträgt bei 400 Läufen 1,1 Prozentpunkte.

| Prüfung | Ablehnquote | Soll |
|---|---|---|
| `sharpe_diff_test`, beide Sharpe 1,0 (Null) | 5,75 % | 5 % |
| `sharpe_diff_test`, beide Sharpe 0 (Null) | 4,0 % | 5 % |
| `mittelwert_test`, Mittel 0 (Null) | 4,25 % | 5 % |
| `sharpe_diff_test`, Vorsprung 0,91 p. a. (Mindestvorsprung der Formel für 3 Jahre, ρ 0,8) | 77 % | 80 % nach Normal-Näherung |
| `mittelwert_test`, Sharpe 1,0 | 59,5 % | – |

**Lesart:**
- Unter diesen schwierigeren Bedingungen liegt das Niveau innerhalb eines Standardfehlers bei 5 %.
- Die Teststärke liegt nahe der Formel aus der Teststärke-Analyse.
- Das stützt die Testwahl in H-009. Es bestätigt zugleich die geringe Teststärke: Ein Sharpe-Vorsprung unter etwa 0,9
  bleibt in 3 Jahren meist unentdeckt.
- Ein Sharpe von 1,0 über 3 Jahre wird nur in 60 % der Fälle als von null verschieden erkannt.

## 3. Walk-Forward-Suche ohne und mit Effekt (A6)

**Aufbau:**
- künstliche Tagesrenditen, 3 000 Tage, 3 % Schwankung;
- Trendregel „Schluss über gleitendem Mittel“ mit 40 Längen;
- Kosten 0,3 % je Wechsel;
- Training 730 Tage, Test 180 Tage, Sperrzone 200 Tage;
- 10 Pfade.

| Daten | Sharpe p. a. der Auswahl im Training (Mittel) | Sharpe p. a. außerhalb, je Pfad |
|---|---|---|
| ohne Effekt | 0,49 | −0,43 bis +0,71, Mittel ≈ 0,02 |
| mit Effekt (Autokorrelation 0,15) | 1,12 | −0,37 bis +1,53, Mittel ≈ 0,55, 3 von 10 negativ |

**Lesart:**
- Eine Suche über 40 Varianten erzeugt im Training einen Sharpe von etwa 0,5 **aus dem Nichts**.
- Außerhalb verschwindet er.
- Selbst ein deutlicher echter Effekt ist auf 8 Jahren Tagesdaten in 3 von 10 Fällen außerhalb negativ.

Das ist der quantitative Grund, warum Ergebnisse aus Rastersuchen auf verbrauchten Daten nicht als Beleg zählen dürfen.
Die Zahlen stammen aus einem einmaligen Kontrollaufruf mit den Funktionen aus `tests/test_walkforward_suche.py` und sind
nicht als Datei abgelegt. Der Test prüft die Richtung, nicht die genauen Werte.
