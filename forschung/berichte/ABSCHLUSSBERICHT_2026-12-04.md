# Abschlussbericht zum Ziel „robustes, wissenschaftlich geprüftes Handelssystem“ (Stand 04.12.2026)

## Kurzantwort

**Kein Handelssystem ist validiert.** (Nachtrag 05.12.2026: Auch der erste unabhängige Test von Strategie A, H-012, ist nicht bestanden.) Keine geprüfte Strategie hat nach Kosten und außerhalb der Stichprobe den festen
BTC-Anteil von 23 % übertroffen. Nach der Zielvorgabe darf der Bot deshalb nicht als validiert bezeichnet werden. Die am
besten belegte Regel ist der feste Anteil selbst. Auch er ist nur innerhalb der Stichprobe bewertet.

## Hypothesen und Ergebnisse

| ID | Inhalt | Ergebnis |
|---|---|---|
| H-001 / H-001a | System v1 (15m, Long/Short) | verworfen: vor Kosten kein Vorteil, Profitfaktor 0,52 |
| H-002 | System v1 nur 1d | nicht ausreichend bewertbar |
| H-003 | Strategie A (Trend-Ensemble mit Volatilitätssteuerung) | verworfen bei P2-3: Sharpe 1,55, Vorsprung gegenüber festem Anteil nicht signifikant nach Holm |
| H-006 | Volatilitätssteuerung ohne Trend | verworfen bei P2-3: Sharpe 1,18 unter allen Benchmarks |
| H-008 | Trendfilter auf ETH/LTC/XRP | nicht durchgeführt (E5): zu geringe Teststärke, Daten bleiben Reserve |
| H-009 | prospektiver Vorwärtstest Strategie A gegen festen Anteil | Plan und Code fertig, Aktivierung braucht dein Repository und dein Token |
| H-010 | Funding-Sätze als Signal | nur prospektiv sinnvoll, zurückgestellt |
| H-012 | Strategie A auf 6 unberührten Kryptowerten (BCH, XLM, LINK, ZRX, AAVE, BAT), 2022–2026 | **nicht bestanden**: Sharpe 0,08 gegen 0,13 des festen Anteils, p = 0,54. Erster unabhängiger Test, Richtung entgegen BTC |
| H-011 | Risikoschicht: 8 Positionen mit Stopp, Ziel, Risiko je Trade, Hebel ≤ 3 (81 Varianten) | **kein Kandidat**: beste Variante log-Wachstum 0,113 gegen 0,212, Walk-Forward 0,078 gegen 0,157, DSR 0,91 |

## Gesicherte methodische Erkenntnisse

1. **Stopp und Ziel erzeugen keinen Vorteil.** Auf künstlichen Kursen ohne Effekt kosten sie nach Kosten umso mehr, je
   enger sie sind. Das entspricht der Theorie, dem Optional-Stopping-Theorem. Auf echten BTC-Tagesdaten waren 4-%-Stopps
   die schlechteste Wahl.
2. **Hebel ist bei risikobasierter Positionsgröße wirkungslos.** Er bindet nur weniger Margin und kostet Funding
   (H-011: Hebel 1 in 20 von 27 Paaren besser als Hebel 2).
3. **Tageskerzen sind für Stopps unter etwa 2–4 % zu grob.** Bei 1 % Stopp sind bis zu 53 % der Ausstiege mehrdeutig.
4. **Teststärke:** Mit 3 Jahren Daten ist erst ein Sharpe-Vorsprung um 0,9 p. a. nachweisbar. Kleinere Vorteile sind
   historisch wie prospektiv kaum zu belegen.
5. **Suche erzeugt Scheinvorteile.** Eine Suche über 40 Varianten ohne Effekt findet einen Sharpe um 0,5. Auf BTC
   täglich sind inzwischen mindestens 118 Versuche zu berücksichtigen.
6. „Offenes Risiko bis Stopp“ unterschätzt das Risiko, solange kein Nachlaufstopp gesetzt ist. Buchgewinne können an
   zwei Tagen zu großen Teilen verloren gehen (H-011: 61 % im April 2013).

## Werkzeuge (alle getestet, 418 Tests grün)

| Werkzeug | Datei |
|---|---|
| Simulator mit mehreren Positionen: Long/Short, Stopp, Ziel, Nachlaufstopp, Liquidation, Funding, Limits, Wiederanlauf | `forschung/sim/multipos.py` |
| Kelly unter Unsicherheit, VaR/CVaR, GARCH(1,1), Risk Parity, Markowitz, Ruinwahrscheinlichkeit | `forschung/sim/risiko.py` |
| Walk-Forward-Suche mit Sperrzone und Kausalitätsprüfung | `forschung/sim/walkforward_suche.py` |
| Teststärke, Niveau der Bootstrap-Tests | `forschung/code/teststaerke.py`, `forschung/code/niveau_bootstrap.py` |

## Grenzen, die unverändert gelten

Folgendes ist unverändert:
- keine echten Orders;
- keine Änderung an Paper-, Live- und Risikokonfiguration;
- keine Änderung an `main`;
- Tresor nie geöffnet;
- ETH, LTC und XRP unberührt.

## Höhe des festen Anteils (Nachtrag 05.12.2026)

Die Entscheidungsanalyse ohne Marktdaten (`forschung/berichte/ANTEIL_ENTSCHEIDUNGSANALYSE.md`) kommt unter
Unsicherheit über die künftige Rendite zu einem robusten Anteil von **etwa 20 %**. Höhere Anteile sind nur bei
optimistischen Annahmen und großer Verlusttoleranz begründbar. Der 23-%-Benchmark ist damit vertretbar.

## Empfehlung

1. **H-009 aktivieren:** privates Repository und Token einrichten. Das ist die einzige Quelle neuer, unabhängiger
   Daten.
2. **Bis dahin keine weitere Suche auf BTC täglich.** Jeder weitere Versuch macht künftige Ergebnisse schwerer
   belastbar.
3. Wer jetzt eine Regel betreiben will, hat mit dem festen Anteil (23 %, Band 5 Prozentpunkte) die am besten belegte und
   einfachste Wahl. Eine Validierung im Sinne des Ziels ist das nicht.
