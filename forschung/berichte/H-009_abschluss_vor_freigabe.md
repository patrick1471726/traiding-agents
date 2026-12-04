# H-009: Abschlussbericht vor der Freigabe

> **Überholt** durch `forschung/berichte/H-009_freigabebericht.md` (Hauptplan Fassung 4, Ergänzung F Fassung 5).
> Insbesondere ist die Aussage „9 999 Simulationen: exaktes Fehlerniveau“ unten **falsch**; siehe dort.

Stand 04.12.2026. Gegenstand:
- Hauptplan `forschung/hypothesen/H-009_vorwaertstest.md`, Fassung 3
- Ergänzung `H-009_ergaenzung_funding.md`, Fassung 4

Es ist nichts aktiviert, und es wurden keine Daten erhoben. Kein privates Repository ist angelegt. `main`, Paper und
Live sind unverändert. Alle Entwürfe sind inaktiv. 336 Tests bestehen.

## 1. Ergebnisse der fünf Prüfpunkte

| Punkt | Ergebnis |
|---|---|
| DSR | **N = 1 ist statistisch richtig.** Der DSR korrigiert eine Auswahl unter Kandidaten auf derselben Stichprobe. Auf den neuen Daten wird nur die vorab festgelegte Strategie A bewertet. (d) wird nur berichtet und kann nie das Ergebnis werden. Damit wird nicht ausgewählt. N = 2 und N = 38 würden eine Auswahl unterstellen, die nicht stattfindet. Sie werden nur nachrichtlich ausgewiesen |
| Benchmark | (b) = 0,230823, vorab festgelegt. Der Unterschied zum festen Anteil (c) = 0,23 beträgt 0,082 Prozentpunkte. Der Sharpe eines festen Anteils hängt nicht von dessen Höhe ab; Unterschiede entstehen nur über die Tage, an denen das Band umschichtet. Auf künstlichen Daten: Median 0,00006, 95 % unter 0,025, bei einer Testauflösung von etwa ±0,6. **(c) bleibt unverändert** und wird getestet. (b) wird nur nachrichtlich berichtet |
| V-4 | vollständig reproduzierbar: ganzzahlige Zähler aus Daten bis 03.12.2026, `random.Random(20261205)`, feste Ziehungsregel, Pfad-Hash, Regressionstest. **9 999 Simulationen**: exaktes Fehlerniveau, Fehlentscheid nahe der Schwelle etwa 1 %. 1 000 hätten nicht sicher gereicht |
| Repository | eigenes privates Repository, Workflow läuft dort. Kein Secret, Token nur für dieses Repository und nur während des Laufs. Abruf ohne Schreibrecht, Ablage ohne Projektcode. Im Handels-Repository wird nichts geändert |
| Grenzen | eingehalten: keine Aktivierung, keine Datenerhebung, keine Änderung an `main`, Paper oder Live |

## 2. Offene Risiken

| Nr. | Risiko | Schwere | Umgang |
|---|---|---|---|
| R1 | **Geringe Teststärke** des Hauptteils (etwa ±0,6 Sharpe nach 3 Jahren). Ein realistischer Vorteil bliebe wahrscheinlich unentdeckt | hoch, strukturell | nicht behebbar ohne mehr Daten. Ergebnis ehrlich als „nicht bestätigt“ deuten, nicht als Gegenbeweis |
| R2 | **Branch-genauer Schutz im privaten Repository** braucht GitHub Pro. Ohne Pro ist Manipulation nur erkennbar (Integritätsprüfung), nicht verhindert | mittel | Tarif prüfen. Sonst monatliche Hash-Protokolle und Prüfung der gesamten Historie vor der Auswertung |
| R3 | **Binance von GitHub-Servern aus gesperrt** | mittel | Verbindungstest vor Aktivierung, bei Misserfolg keine Aktivierung und neue Entscheidung durch dich |
| R4 | **Funding-Studie wahrscheinlich „nicht auswertbar“**, weil erhöhte Phasen selten geworden sind | mittel | bewusst hingenommen, keine Anpassung der Schwellen |
| R5 | **V-4 Modellgrenze:** Markov-Kette erster Ordnung, Austauschbarkeit nur näherungsweise | gering bis mittel | Orderzahl und Anteil der Zufallsstrategien werden berichtet |
| R6 | **(c) ist kein Vergleich mit gleicher Quote mehr**, falls A in den Testjahren deutlich von 23 % abweicht | gering | tatsächlichen Anteil berichten; nachträglich anpassen ist ausgeschlossen |
| R7 | **Datenquelle Bitstamp** könnte bis 2029 ausfallen oder Daten ändern | gering | Sicherungsabruf nach 12 Monaten. Bei mehr als 2 % fehlenden Tagen „nicht ausreichend bewertbar“ |
| R8 | **Lizenz:** Weitergabe von Binance-API-Daten nicht ausdrücklich geregelt | gering, weil die Ablage privat ist | keine Veröffentlichung |
| R9 | **Monte-Carlo-Streuung bei V-2 und V-3** (5 000 Bootstrap-Ziehungen): Streuung bei p = 0,05 etwa ±0,003 | gering | auf Wunsch vor der Freigabe auf 9 999 anheben; die Rechenzeit ist unkritisch |
| R10 | **Handels-Repository:** Das Ruleset für `main` ist deaktiviert und hat ein leeres Ziel. Workflows mit Schreibrecht könnten `main` technisch ändern | mittel, unabhängig von H-009 | Ziel „Default branch“ eintragen und aktivieren. Das entscheidest und tust du; es bricht keinen bestehenden Workflow |
| R11 | **Actions-Kontingent** privater Repositories (Höhe ungeprüft) | gering | Bedarf etwa 60 bis 90 Minuten im Monat |
| R12 | **Ablauf bis zur Aktivierung:** Liegt die Aktivierung deutlich nach dem 05.12.2026, beginnt die Funding-Beobachtung später als der Hauptteil und ist kürzer | gering | so festgelegt; ausgewertet wird die Überschneidung |

## 3. Empfehlung

1. **Hauptplan Fassung 3 und Ergänzung F Fassung 4 freigeben,** mit:
   - **N = 1** für V-6,
   - dem unveränderten 23-%-Benchmark als Test für (b),
   - V-4 mit 9 999 Simulationen.
2. **Optional vor der Freigabe:** V-2 und V-3 ebenfalls auf 9 999 Bootstrap-Ziehungen setzen (R9). Das ändert nichts an
   der Logik, verringert aber die Zufallsstreuung an der Schwelle.
3. **Unabhängig von H-009:** das Ruleset für `main` des Handels-Repositorys mit Ziel „Default branch“ aktivieren (R10).
4. **Nach der Freigabe** nur nacheinander und jeweils mit deiner ausdrücklichen Zustimmung:
   1. privates Repository anlegen und Einstellungen setzen
   2. Code übertragen, Hash protokollieren
   3. Verbindungstest
   4. Aktivierung
   5. Kalibrierung von V-4 und Auswertungscode für H-009, committet vor jedem Abruf von Kerzen ab 05.12.2026

Ich warte auf deine ausdrückliche Freigabe.
