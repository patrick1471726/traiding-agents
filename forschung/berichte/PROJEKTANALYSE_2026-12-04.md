# Projektanalyse traiding-agents

Stand 04.12.2026, Branch `research/forschung`. Grundlage sind der Code auf `research/forschung` und auf `origin/main`
(`373e15d`) sowie alle Berichte unter `docs/` und `forschung/`.

Für diese Analyse wurden **keine Kursdaten geladen und keine Strategierendite berechnet**. Alle neuen Zahlen in diesem
Bericht stammen aus **künstlichen** Kursen und sind als solche gekennzeichnet.

## 0. Kurzfassung

1. **Kein Bestandteil des Projekts hat bisher einen Vorteil nach Kosten gegenüber einem festen BTC-Anteil
   nachgewiesen.** Geprüft wurden:
   - H-001 mit 518 Versuchen,
   - H-001a, H-002,
   - H-003 (Strategie A),
   - H-006.

   Der beste Kandidat ist Strategie A. Sie hat eine signifikant positive Nettoerwartung (p = 0,0002), ist aber
   gegenüber dem festen Anteil von 23 % nicht signifikant besser (p = 0,067).
2. **Das historische Testmaterial für BTC ist weitgehend verbraucht.**
   - BTC täglich zählt mindestens 37 Versuche.
   - Bitvavo 15 m zählt 518 Versuche.
   - Eine Optimierung von Stopp, Ziel, Größe und Hebel auf diesen Daten liefert nur Werte innerhalb der Stichprobe,
     also keine Bestätigung.
3. **Die Teststärke ist der eigentliche Engpass.** Das zeigt eine neue Analyse auf künstlichen Daten (Abschnitt 4).
   - Mit 3 Jahren Tagesdaten ist ein Sharpe-Vorsprung erst ab etwa 0,9 bis 1,1 pro Jahr nachweisbar, bei Korrelation
     0,7 bis 0,8 zum Benchmark.
   - Der beobachtete Vorsprung von Strategie A betrug etwa 0,25.
   - Selbst 14 Jahre reichen dafür nur bei Korrelation ≥ 0,95.
4. **Auf `main` laufen Papierkonten mit Strategien, die die Forschung nicht stützt.** Das sind:
   - ein Hebel-10-Konto,
   - der Schwankungshandel im 3-Stunden-Takt,
   - stündliche Konten.

   Sie sind reine Simulation und berühren kein echtes Geld. Ihre Ergebnisse dürfen aber nicht als Beleg gelesen
   werden. Ich ändere daran nichts, weil Paper unverändert bleiben muss. Das ist nur ein Hinweis.
5. **Neu in diesem Zyklus (nur Werkzeuge, alle mit künstlichen Daten getestet):**
   - ein Simulator für mehrere parallele Long- und Short-Positionen (`forschung/sim/multipos.py`),
   - Quant- und Risikowerkzeuge (`forschung/sim/risiko.py`),
   - eine Teststärke-Analyse (`forschung/code/teststaerke.py`),
   - eine Plausibilitätsprüfung zu Stopp und Ziel (`forschung/code/sim_stopp_ziel_kuenstlich.py`).

## 1. Aufbau des Projekts

| Bereich | Inhalt | Zustand |
|---|---|---|
| `agents/` | Trend-, Volatilitäts-, Risiko-, Indikator-, Markt- und Bremsen-Agenten, LLM-Agent (aus) | Trend-Agent = Kern von Strategie A. Die Indikator-Agenten (System v1) sind widerlegt (H-001, H-001a) |
| `core/` | 31 Module: Daten (Bitvavo, Bitstamp), Konten (Spot, Short, Margin, System), Backtests, Optimierer, Walk-Forward, Signifikanz, Stress | gewachsen, mit Überschneidungen (Abschnitt 2) |
| `run_*.py` | 25 Einstiegsskripte | viele Varianten desselben Ablaufs |
| `forschung/` | Prüfrahmen P2, Hypothesen, Berichte, Prüfcode H-003/H-006/H-009, Funding-Entwurf | sauber versioniert und vorab festgelegt |
| `tests/` | 34 Testdateien, zuletzt 368 Tests grün (`python3 -m pytest -q tests`) | gut. Ein `pytest` aus dem Wurzelverzeichnis scheitert an `claude_test.py` (Paket `anthropic` fehlt) |
| `.github/workflows` (main) | Paper täglich, Beobachter stündlich, Nachtbetrieb alle 3 h, Tests | aktiv auf `main`. Die Regeln für `main` sind laut früherer Prüfung inaktiv |
| `config.py` | Live aus, Paper an, Hebel 1, Short aus (Tages-Bot) | unverändert |

## 2. Schwächen

| Nr. | Schwäche | Folge | Vorschlag (nur mit Freigabe umzusetzen, wo Paper oder `main` betroffen) |
|---|---|---|---|
| S1 | Vier Kontomodelle mit eigener Kostenlogik: `paper_account`, `short_account`, `margin_account`/`system_account`, `portfolio` | Ergebnisse sind schwer vergleichbar, Fehlerkorrekturen müssen vierfach erfolgen | Für die Forschung gilt künftig ein Simulator (`forschung/sim/multipos.py`). Die alten Konten bleiben, wo Paper sie nutzt |
| S2 | `MarginAccount`/`SystemAccount` prüfen Stopp und Ziel gegen **einen** Kurs. Die Reihenfolge innerhalb der Kerze ist nicht pessimistisch | Bei groben Kerzen kann ein Ziel vor dem Stopp zählen, obwohl die Reihenfolge unbekannt ist | Der neue Simulator wertet pessimistisch und weist mehrdeutige Kerzen aus (Abschnitt 5) |
| S3 | Nur eine Position je Konto | Parallele Long- und Short-Positionen, getrennte Strategien und Haltedauern sind nicht abbildbar | Gelöst im neuen Simulator |
| S4 | Risiko je Trade und Positionsgröße werden in den Papierkonten vermischt („Margin 5 % = Verlust höchstens 5 %“) | Das tatsächliche Risiko hängt vom Stoppabstand ab, nicht von der Margin | Der Simulator bemisst die Größe aus Risiko und Stoppabstand und weist beides getrennt aus |
| S5 | 25 `run_*`-Skripte, teils mit eingefrorenen Konten | Unübersichtlich, Gefahr doppelter Arbeit | Aufräumen erst nach Freigabe, weil `main` und Paper betroffen sind |
| S6 | Papierkonten auf `main` handeln Hebel 10 und Schwankungshandel ohne nachgewiesenen Vorteil | Gefahr, dass Papierergebnisse als Beleg missverstanden werden. Bei 0,3 % Kosten je Trade ist der Schwankungshandel nach dem eigenen Kommentar im Code kostenkritisch | Kennzeichnen statt ändern. Entscheidung liegt bei dir |
| S7 | Wurzel-`pytest` scheitert an `claude_test.py` | Fehlalarme | Testaufruf `python3 -m pytest -q tests` (so in den Workflows) |
| S8 | Python 3.11 in den Workflows, 3.13 hier | Kleine Unterschiede bei Zufallszahlen und Bibliotheken möglich | Für H-009 dokumentiert. Ansonsten Versionen festhalten |

## 3. Was wertvoll ist und erhalten bleibt

- Prüfrahmen P2 mit Pflicht-Benchmark „fester Anteil 23 %“, Holm-Korrektur, Block-Bootstrap und Versuchszählung.
- Die vorab festgelegten Hypothesen und Berichte H-001 bis H-010, unverändert.
- Strategie A als archivierte Forschungsreferenz und Prüfgegenstand von H-009.
- H-009-Auswertungscode mit festen Startwerten und Kalibrierung (Freigabe offen).
- Die Datenhygiene: Der Tresor ist ungeöffnet, ETH, LTC und XRP sind unberührt.

## 4. Teststärke: Was lässt sich überhaupt nachweisen? (künstliche Daten)

Gefragt ist der kleinste jährliche Sharpe-Vorsprung gegenüber einem Benchmark, der mit 80 % Wahrscheinlichkeit
signifikant wird. Die Rahmenbedingungen:
- einseitiger Test, Niveau 5 %;
- Benchmark-Sharpe 1,0;
- normalverteilte unabhängige Renditen.

Unter diesen Annahmen ist das Ergebnis eher optimistisch. Echte Renditen mit dicken Rändern und Abhängigkeit
brauchen mehr. Die Formel ist per Simulation bestätigt: Bei 3 Jahren und ρ 0,7 wird die gewünschte Teststärke von
80 % mit 81,6 % getroffen. Bei 10 Jahren und ρ 0,9 sind es 78,2 %. Quelle: `forschung/ergebnisse/teststaerke.json`.

| Jahre | ρ = 0 | ρ = 0,5 | ρ = 0,7 | ρ = 0,8 | ρ = 0,9 | ρ = 0,95 |
|---|---|---|---|---|---|---|
| 1 | 3,54 | 2,51 | 1,94 | 1,58 | 1,12 | 0,79 |
| 3 | 2,04 | 1,44 | 1,12 | 0,91 | 0,64 | 0,46 |
| 5 | 1,58 | 1,12 | 0,86 | 0,71 | 0,50 | 0,35 |
| 10 | 1,11 | 0,79 | 0,61 | 0,50 | 0,35 | 0,25 |
| 14 | 0,94 | 0,67 | 0,52 | 0,42 | 0,30 | 0,21 |

ρ ist die Korrelation der Tagesrenditen von Strategie und Benchmark.

**Folgerungen:**
- Ein realistischer Vorsprung einer BTC-Tagesstrategie gegenüber einem festen Anteil liegt im Bereich von Zehnteln.
  Er ist mit einer einzigen Anlage und Tagesdaten **kaum** nachweisbar, auch nicht mit allen historischen Daten.
- Das ist kein Mangel des Prüfrahmens, sondern Statistik. Es erklärt die bisherigen Ergebnisse.
- Mehr Teststärke entsteht nur auf drei Wegen:
  1. **mehr unabhängige Beobachtungen:** mehrere Anlagen oder höhere Frequenz bei kostenverträglicher Haltedauer;
  2. **hohe Korrelation zum Benchmark:** Varianten, die sich nur in einem Baustein unterscheiden;
  3. **größere Effekte.**
- Eine große Suche (Raster- oder Bayes-Optimierung über Stopp, Ziel, Größe und Hebel) senkt die Teststärke weiter,
  weil jede zusätzliche Variante bei der Mehrfachtest-Korrektur zählt.

## 5. Stopp, Ziel und Hebel: was die Theorie erwarten lässt (künstliche Daten)

Siehe `forschung/berichte/SIM_STOPP_ZIEL_KUENSTLICH.md`. Der Kern:
- Stopp und Ziel ändern bei einem driftlosen Kurs (Martingal) den Erwartungswert nicht (Optional-Stopping-Satz). Sie
  verschieben nur Trefferquote und Gewinn-Verlust-Verhältnis.
- Nach Kosten ist das Ergebnis negativ, umso stärker, je enger Stopp und Ziel sind.
- Ein Vorteil muss deshalb aus dem **Einstiegssignal** oder aus einer **Drift** kommen, nicht aus der Ausstiegsregel.
- Hebel vervielfacht Erwartung und Schwankung. Das erwartete log-Wachstum g(f) = f·μ − f²σ²/2 fällt oberhalb des
  Kelly-Anteils f* = μ/σ² und wird bei 2f* null.
- Ist μ nicht nachweisbar von null verschieden, liefert Kelly unter Schätzunsicherheit den Anteil 0
  (`risiko.kelly_vorsichtig`). Hebel ist dann nicht begründbar.

## 6. Ziel gegen bestehende Vorgaben

Die neue Zielbeschreibung („selbstständig forschen, optimieren …“) hebt die früher festgelegten Grenzen **nicht
ausdrücklich** auf. Ich halte mich daher weiter an sie und weise die Konflikte offen aus.

| Zielbestandteil | Vereinbar? | Umsetzung |
|---|---|---|
| Projektanalyse, Recherche, Code, Tests, Dokumentation | ja | dieser Bericht, Simulator, Quant-Werkzeuge |
| Multi-Positionen, Stopp/Ziel/Trailing, Größe aus Risiko, Hebel mit Liquidation, Funding, Notabschaltung, Ausfall-, Datenausfall- und Duplikatschutz | ja, als Simulation | `forschung/sim/multipos.py`, 23 Tests (inkl. Wiederanlauf) |
| Quant-Methoden (Kelly, VaR/CVaR, GARCH, Volatilitätsziel, Risk Parity, Markowitz, Monte Carlo, Ruin) | ja, als Werkzeuge | `forschung/sim/risiko.py`, 11 Tests |
| Optimierung von Stopp, Ziel, Größe und Hebel auf historischen BTC-Daten | **Konflikt.** Neue Renditeberechnung braucht einen freigegebenen Prüfplan. Die Daten sind verbraucht, Ergebnisse wären nur innerhalb der Stichprobe | Prüfplan-Entwurf statt Rechnung (FORSCHUNGSPLAN, Arbeitspaket B) |
| Indikatoren in Marktphasen, Makro, On-Chain, Derivate, ML | **Konflikt** wie oben. Zusätzlich fehlen neue Daten, die erst geladen werden müssten („keine Datenerhebung“) | nur Machbarkeit und Prüfplan-Entwürfe |
| Paper-Trading mit parallelen Trades | **Konflikt:** Paper bleibt unverändert | Simulation ja, Änderung am Paper-Betrieb nein |
| Keine echten Orders, kein Live, kein unbegrenzter Hebel | ja | unverändert. Der Simulator hat eine harte Hebelgrenze (Standard 10) |

## 7. Ehrliche Einschätzung

Mit den vorhandenen, unverbrauchten Daten lässt sich ein „robustes, wissenschaftlich geprüftes Handelssystem mit
nachgewiesenem Vorteil“ **nicht kurzfristig** herstellen. Die nächsten belastbaren Erkenntnisse können nur kommen aus:
1. **H-008:** ETH, LTC und XRP, einmalig;
2. **H-009:** künftige Daten, frühestens 12/2029;
3. **neuen Datenarten:** nur prospektiv voll fair.

Alle drei brauchen deine Freigabe. Bis dahin baue ich Werkzeuge, die solche Prüfungen ehrlich machen, und
Prüfplan-Entwürfe.
