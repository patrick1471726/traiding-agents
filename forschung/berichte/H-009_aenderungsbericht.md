# H-009: Änderungsbericht vor der Freigabe

Stand 04.12.2026. Diese Datei hält fest, was sich gegenüber den Fassungen vom selben Tag geändert hat. Grundlage sind
deine fünf Prüfpunkte.

- Hauptplan: Fassung 1 (Commit `a82dc52`) → **Fassung 2**
- Funding-Ergänzung: Fassung 2 (`a82dc52`) → **Fassung 3**

Es wurden keine Daten geladen und keine Renditen berechnet. Es wurde nichts aktiviert, und auf `main` wurde nichts
geändert.

| Punkt | Vorher | Jetzt |
|---|---|---|
| **1. Gleiche mittlere Quote (b)** | Quote = mittlerer Anteil von A **im Testzeitraum**, also nachträglich bestimmt | **vorab fest: 0,23082** (mittlere Quote von A in H-003, Daten bis 03.12.2026). Festgestellt: (b) ist von (c) = 23 % **praktisch nicht verschieden** (0,08 Prozentpunkte Unterschied, gleiche Bandregel). Deshalb wird nur gegen (c) getestet; das erfüllt P2-3 (b) mit einer vorab bestimmten Quote. Holm über **3** statt 4 p-Werte. Der tatsächliche Anteil von A im Testzeitraum wird nur berichtet |
| **2. V-4 Zufallstiming** | zyklische Verschiebung der Positionsfolge von A. Das nutzt Positionen aus späteren Kursen, also **Zukunftsinformation** | **neue, vollständig festgelegte Zufallsstrategie:** A mit zufälligem Trend-Anteil. Eine Markov-Kette über die 9 Stufen; Übergänge und Startverteilung kommen nur aus Daten bis 03.12.2026. Seed 20261205, 1 000 Simulationen. Gleicher Schwankungsfaktor, gleiche Bremse, gleicher Risiko-Agent, gleiche Umschichtung, gleiche Kosten. Vergleich über den Sharpe der Kontorenditen, p = (Treffer + 1) ÷ 1 001 < 0,05. Kein Kursbezug, also kein Vorgriff |
| **3. DSR und N** | N = 38 als Hürde, begründet mit Vorsicht | Formel und Wirkung von N offengelegt: N wirkt nur über die Schwelle SR* = 0,52·√V (N = 2) gegenüber 2,17·√V (N = 38). **Begründung:** Der DSR korrigiert eine Auswahl auf **derselben** Stichprobe. Die 37 Versuche fanden auf alten Daten statt; auf neuen Daten ist der Sharpe von A unverzerrt. N = 38 testete gegen eine Auswahl, die auf diesen Daten nie stattfand. **Empfehlung:** N = 2 als Hürde, N = 38 offen berichtet. **Entscheidung bei dir** |
| **4. Funding-Mittelwert** | „Mittel der vorhandenen Werte“, ohne Teilungsregel | **Teilung durch die Zahl der gültigen Tage**, mindestens 27. Die Schwelle 0,0006 gilt unverändert für dieses Mittel. Keine Null, keine Hochrechnung. 11 Rechenbeispiele als Tabelle, zugleich als Tests festgeschrieben (z. B. 0,0165 ÷ 27 = 0,000611 → erhöht; ÷ 30 wäre falsch) |
| **5. Workflow** | nur beschrieben | **vollständiger Entwurf** in `forschung/workflows_entwurf/funding.yml`, inaktiv, nicht auf `main`. Rechte nur `contents: write`, Token nur im Ablageschritt, festes Push-Ziel `daten-funding`, kein Force-Push, Abbruch bei Änderung bestehender Dateien, Code aus festem Commit. Dazu Erfassungsskript, Berechnungsmodul und 18 Tests (alle 328 Tests bestanden) |

## Neu festgestellt

- **Das Repository ist öffentlich.** Meine frühere Aussage „privat“ war falsch. Im H-010-Bericht steht jetzt ein
  Korrekturhinweis.
  - **Folge:** Funding-Daten und Protokolle wären öffentlich, wie heute schon die Bitstamp-Kerzen auf `daten-tag`.
  - **Entscheidung bei dir:** öffentlich ablegen oder ein eigenes privates Daten-Repository.
- **Grenze der GitHub-Rechte:** Ein Token mit `contents: write` lässt sich nicht auf einen Branch beschränken. Schutz
  bieten der geprüfte Workflow-Inhalt und Rulesets.
  - Das vorhandene Ruleset „Protect Main Branch“ ist **deaktiviert**.
  - Empfehlung: aktivieren, dazu ein Ruleset für `daten-funding` gegen Löschen und Force-Push. Beides stellst du in den
    Einstellungen ein; ich habe nichts verändert.

## Offene Entscheidungen vor der Freigabe

1. N für V-6: 2 (Empfehlung) oder 38.
2. Ablage der Funding-Daten: öffentlich oder in einem privaten Repository.
3. Freigabe von Hauptplan (Fassung 2) und Ergänzung F (Fassung 3).
4. Später und getrennt: Ablage auf `main`, Verbindungstest, Aktivierung.

## Neue oder geänderte Dateien (nur `research/forschung`)

- geändert:
  - `forschung/hypothesen/H-009_vorwaertstest.md`
  - `forschung/hypothesen/H-009_ergaenzung_funding.md`
  - `forschung/berichte/H-010_machbarkeit.md` (nur Korrekturhinweis)
- neu:
  - `forschung/code/funding_berechnung.py`
  - `forschung/code/funding_erfassung.py`
  - `forschung/workflows_entwurf/funding.yml`
  - `tests/test_funding.py`
  - dieser Bericht

---

# Runde 2 (04.12.2026): Hauptplan Fassung 3, Ergänzung F Fassung 4

| Punkt | Änderung |
|---|---|
| DSR | N = 1, 2 und 38 verglichen. **N = 1 ist richtig**, weil auf den neuen Daten nicht ausgewählt wird. Meine frühere Empfehlung N = 2 beruhte auf einer Verwechslung von Bericht und Auswahl. V-6 = PSR gegen 0, also eine parametrische Gegenprobe zu V-2. N = 2 und 38 werden nur berichtet |
| Benchmark | Abweichung (b) zu (c) dokumentiert: 0,082 Prozentpunkte. Begründung über die Unabhängigkeit des Sharpe von der Anteilshöhe, dazu eine Größenordnung aus künstlichen Daten (Median 0,00006, 95 % ≤ 0,025). Der feste 23-%-Benchmark bleibt **unverändert** |
| V-4 | Kalibrierung mit ganzzahligen Zählern. Zufallsquelle Python `random.Random(20261205)`, statt NumPy, wegen der dokumentierten Wiederholbarkeit. Feste Ziehungsregel, Pfad-Hash, Code `h009_zufall.py` mit 8 Tests. **9 999 statt 1 000 Simulationen:** exaktes Fehlerniveau, Fehlentscheid nahe der Schwelle etwa 1 % statt 25 %. Grenzen offen benannt |
| Repository | **Eigenes privates Repository**, Workflow läuft dort. Kein Secret, Token nur für dieses Repository. Abruf ohne Schreibrecht, Ablage ohne Projektcode. Im Handels-Repository und auf dessen `main` wird nichts geändert. Befund: Das Ruleset „Protect Main Branch“ ist deaktiviert und hat ein leeres Ziel. Rulesets in privaten Repositories erst ab GitHub Pro |
| Tests | 336 bestanden. Neu: 8 Tests zu V-4, Workflow-Test auf die neue Rechteteilung umgestellt |

---

# Runde 3 (04.12.2026): Hauptplan Fassung 4, Ergänzung F Fassung 5

| Punkt | Änderung |
|---|---|
| DSR / V-6 | Formel geprüft und richtig umgesetzt (Wölbung als vierter Moment, nicht Exzess). Bei N = 1 ist die DSR-Formel nicht definiert (Φ⁻¹(0) = −∞); der Code setzt SR* = 0. **V-6 ist deshalb direkt PSR(0)**, rechnerisch gleich DSR(N = 1). Deutung: eins minus einseitiger asymptotischer p-Wert, kein Bayes-Wert. Verhältnis zu V-2 offen dargestellt: gleiche Nullhypothese, **nicht unabhängig**; eigener Beitrag nur über Schiefe und Wölbung, dafür ohne serielle Abhängigkeit |
| V-4 | **Korrektur:** 9 999 Simulationen halten das Niveau nicht „automatisch exakt“ ein. Exaktheit setzt Austauschbarkeit voraus, die nur näherungsweise gilt. Mit der Regel p < 0,05 beträgt die Größe unter Austauschbarkeit 499 ÷ 10 000 = 4,99 %. Die wirksame Grenze ist p ≤ 0,0499, keine gewählte „4,9 %“. p-Formel eindeutig: p = (T + 1) ÷ 10 000, T = #{Sharpe_j ≥ Sharpe_A} |
| Monte-Carlo-Fehler | Neue Regeln (Hauptplan 7.2): Entscheidung nur über den festen p-Wert, keine Wiederholung, keine Zusatzziehungen, keine Rundung. 99-%-Clopper-Pearson-Intervall wird berichtet, Kennzeichnung „grenznah“ ohne andere Entscheidung |
| V-2 und V-3 | 9 999 statt 5 000 Ziehungen. Feste Startwerte 2026120502, 2026120503, 2026120504. Zufallsquelle Python `random.Random` statt NumPy. Verfahren, Zentrierung und Holm über 3 p-Werte festgeschrieben in `h009_statistik.py` |
| Kalibrierung | **vor der Freigabe abgeschlossen** (`v4_kalibrierung.json`, Code-Commit `a34199a`). Zählfehler korrigiert: 5 337 Kerzen und 5 336 Übergänge statt 5 336 und 5 335. Pfad-Prüfsumme `5e84b30a…3d26a9` steht im Plan. Aus der Liste der Schritte nach der Freigabe gestrichen |
| Auswertungscode | `h009_auswertung.py` (V-1 bis V-6, Zwischenstand) und `funding_auswertung.py` (F1) **vor der Freigabe** geschrieben und mit künstlichen Daten getestet. Probelauf in voller Größe |
| Widersprüche | Renditedefinition vereinheitlicht (Kontowert zum Schluss, erster Tag eingeschlossen); Endabruf frühestens 06.12.2029; V-1 = höchstens 21 fehlende Tage; F1 mit Startwert, Zufallsquelle, 9 999 Ziehungen und Regel für ungültige Ziehungen. Einzelheiten im Freigabebericht |
| Tests | 368 bestanden (vorher 336). Neu: 13 Statistik-, 12 Auswertungs-, 7 F1-Auswertungstests |
