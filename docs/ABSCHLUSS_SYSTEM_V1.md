# Abschlussbericht: System v1 (Strategie B) als Forschungsansatz

Stand 04.12.2026. Mit diesem Bericht ist die Forschung an System v1 abgeschlossen. Live- und Paper-Konfiguration wurden
während der gesamten Forschung nicht verändert. Es gab keine Echtgeldorders. Der Tresor (04.09. bis 04.12.2026) wurde
**nie geöffnet** und steht für künftige, vorab festgelegte Hypothesen unverbraucht zur Verfügung.

## 1. Ergebnis

**System v1 hat in keiner geprüften Form einen nachweisbaren Vorteil.**
- **Gesamtsystem (live):** Vor Kosten liegt es bei null (+0,003 % des Kontos je Trade), nach Kosten verliert es
  0,23 % je Trade.
- **Optimierung:** 400 geprüfte Änderungen in Lauf 2 und 100 in Lauf 1 brachten keine belastbare Verbesserung.
- **Hypothese H-1d** (Long-only, nur 1d, 3 Tage Haltedauer): Sie war die einzige Hypothese aus der Ursachenanalyse und
  ist an H1 gescheitert. Ihr Status ist **„nicht ausreichend bewertbar – H1 nicht bestanden“**.

## 2. Ergebnis der Hypothese H-1d

Variante, Begründung und Prüfplan stehen in `docs/HYPOTHESE_1D.md`. Freigegeben war Option A: Prüfplan unverändert,
keine Anpassung der Hürden.

| | |
|---|---|
| Code-Stand | `fdab24d` (Prüfskript `run_hypothese_1d.py`) |
| Daten | Prüfsumme `39411ccdfaf56a90`, 51 Testfenster identisch mit dem Prüfplan |
| Phase 1 geladen | nur Kerzen bis 04.08.2026 23:45, also bis zum Ende des letzten Testfensters (190 818 Kerzen). Embargo und Tresor wurden nicht geladen |
| **H1 Datenmenge** | **nicht bestanden**: 233 Test-Trades (nötig 60, erfüllt), aber nur **22 von 51** Fenstern mit ≥ 5 Trades (nötig 34) |
| H2 bis H8 | **nicht berechnet** (Abbruch nach H1) |
| Tresor | **geschlossen**, kein Blick |
| Renditen der Variante | nicht ausgewertet und nicht berichtet. H1 prüft nur Trade-Zahlen |

Trades je Testfenster:

`0 0 0 1 0 4 0 4 12 9 16 0 0 9 5 0 5 18 15 3 1 20 3 0 1 0 6 0 3 8 16 7 7 2 5 5 9 2 5 6 2 5 0 0 6 0 3 4 5 0 1`

- In 15 Fenstern gab es keinen einzigen Trade, wie aus der ergebnisfreien Vorprüfung erwartet. Das Tagessignal ist dort
  nie auf Long.
- Die Vorprüfung hatte höchstens etwa 28 Fenster mit ≥ 5 Trades vorhergesagt. Tatsächlich waren es 22.
- Ursache ist die Seltenheit des Tagessignals: an 23 % der Tage aktiv, gebündelt in 42 Phasen. Ein Teil der Monate hat
  deshalb keine einzige Gelegenheit. Mit 30 Tage langen Testfenstern lässt sich die Variante nach den festgelegten
  Regeln nicht bewerten.

**Die Kosten waren vollständig berücksichtigt.** Jeder Trade trägt 0,6 % Runde (Gebühr und Slippage) plus 0,03 %
Leihgebühr je Tag Haltedauer. Das Risk Gate rechnet die Leihgebühr für 3 Tage in seine Gewinn/Verlust-Prüfung ein.
Für H1 spielen die Kosten keine Rolle, weil dort nur Trades gezählt werden.

**Die vereinbarten Vergleichsgrößen für H8** waren umgesetzt und getestet, kamen aber nicht zum Einsatz, weil der
Tresor geschlossen blieb:
- Buy-and-hold über den ganzen Tresor mit gleicher Positionsgröße (50 % des Kontos) und gleichen Kosten inklusive Leihe.
- Zufällige Long-Einstiege: 100 Läufe mit derselben Zahl an Einstiegen sowie gleichem Stop, Ziel, Haltedauer,
  gleicher Positionsgröße und gleichen Kosten.

## 3. Verlauf der Forschung

| Schritt | Ergebnis |
|---|---|
| Lauf 1 (alter Optimierer, 100 Versuche) | „nur Short“ gefunden. Auf deine Entscheidung hin nicht als Champion übernommen und archiviert (`docs/OPTIMIERUNG_lauf1.md`) |
| Neuer Prüfprozess | Walk-Forward mit 51 Testfenstern, Embargo, Tresor und Hürden H1 bis H8. Leakage-Tests, exakte Fortsetzbarkeit, Budget- und Stopp-Mechanik (`docs/OPTIMIERUNG.md`) |
| Lauf 2 (400 Versuche, 47 Minuten) | 0 Champion-Wechsel. Gescheitert an H1 in 210 Versuchen, an H2 in 98, an H5 in 92. Der Champion selbst: Profitfaktor 0,52, 5 von 51 Testfenstern im Plus |
| Ursachenanalyse | Vor Kosten kein Vorteil bei jedem Agenten und jeder Zeitebene. Die 15m-Signale zeigen messbar in die falsche Richtung. Short ist schon vor Kosten negativ (`docs/ANALYSE_SYSTEM_V1.md`) |
| Hypothese H-1d | vorab festgelegt, ergebnisfrei begründet, an H1 gescheitert (dieser Bericht) |

Insgesamt gezählte Versuche für die Mehrfachtest-Korrektur: 100 + 400 + 17 + 1 = **518**.

## 4. Warum System v1 abgeschlossen wird

1. **Kein Vorteil vor Kosten.** Ein Trade ist erst nach Kosten positiv, wenn sich der Kurs im Mittel um mehr als 0,6 %
   in Trade-Richtung bewegt. Gemessen wurden +0,03 % (Gesamtsystem) bis +0,06 % („nur 1d“). Das ist kein
   Einstellungsproblem, sondern eines der Signalqualität.
2. **Die kurzfristigen Bausteine schaden.** 15m-Struktur und Handelszeiten haben t-Werte von −8 und −9,5 gegen die
   eigene Richtung. Flow ist fast nie aktiv.
3. **Der einzige Lichtblick ist nicht prüfbar.** Die Tagesebene, Long-only, erzeugt zu wenige Trades für eine
   belastbare Bewertung nach den festgelegten Regeln. Die Regeln dafür zu lockern, wurde ausdrücklich ausgeschlossen.
4. **Weitere Suche wäre Data-Mining.** Nach 518 Versuchen auf denselben Daten müsste jede neue Variante eine sehr hohe
   statistische Hürde nehmen. Ein so kleiner Vorteil vor Kosten ist mit der verfügbaren Trade-Zahl nicht nachweisbar.

## 5. Was bestehen bleibt

- **Paper-Betrieb von System v1:** läuft unverändert weiter, nichts wurde automatisch umgestellt. Nach den Analysen ist
  dort im Mittel ein Verlust von rund 0,2 % des Kontos je Trade zu erwarten. Ob er pausiert oder beendet wird,
  entscheidest du. Es ist kein Teil dieses Abschlusses.
- **Optimierungs-Workflow:** startet nur manuell, ein Zeitplan existiert nicht. Er wird für System v1 nicht mehr
  gestartet. Zusätzlich lässt er sich über die Repository-Variable `OPT_ENABLED=false` sperren. Diese Variable ist
  nicht gesetzt worden.
- **Werkzeuge, wiederverwendbar für andere Strategien:**
  - Walk-Forward-Plan mit Embargo und Tresor (`core/walkforward.py`)
  - Signifikanztests (`core/significance.py`)
  - Hürden H1 bis H8 (`core/optimizer.py`)
  - Ursachenanalyse (`core/analyse_v1.py`)
  - Vorab-Hypothesentest mit Vergleichsgrößen (`run_hypothese_1d.py`)
- **Tresor 04.09. bis 04.12.2026:** unverbraucht, 0 von 3 erlaubten Blicken.

## 6. Empfehlung für danach

- Die Forschung auf **Strategie A** (Tages-Trend-Ensemble) richten. Sie war über 15 Jahre robust und arbeitet auf dem
  Zeithorizont, den auch diese Analyse als einzigen nicht negativen gefunden hat.
- Für seltene Tagessignale braucht es einen Prüfrahmen mit **längeren Testfenstern** oder einer Bewertung über
  Signalphasen statt Monatsfenster. Er muss **vor** jeder Ergebnisrechnung festgelegt werden.
- Der unverbrauchte Tresor kann dafür als unabhängige Prüfung dienen. Wegen seiner Kürze (91 Tage) hilft er bei seltenen
  Signalen allerdings nur begrenzt.

## Dateien

| Datei | Inhalt |
|---|---|
| `results/hypothese_1d/ergebnis.json` | Rohergebnis des H-1d-Laufs (H1, Trades je Fenster, Status, Commit) |
| `docs/HYPOTHESE_1D.md` | Variante, Haltedauer-Begründung, Kostenrechnung, Prüfplan |
| `docs/hypothese_1d_persistenz.json` | ergebnisfreie Signaldauer, Grundlage der Haltedauer |
| `docs/ANALYSE_SYSTEM_V1.md`, `docs/analyse_system_v1.json` | Ursachenanalyse |
| `docs/OPTIMIERUNG.md`, Branch `ergebnisse-opt` | Prüfprozess und alle 400 Versuche von Lauf 2 |
