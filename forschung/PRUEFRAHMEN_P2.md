# Prüfrahmen P2 für Tagesstrategien (Entwurf, braucht Freigabe)

Stand 04.12.2026. Status: **freigegeben am 04.12.2026** als Prüfrahmen für Tagesstrategien. H1 bis H8 bleiben für
Intraday-Strategien unverändert.

## Warum ein eigener Rahmen

Die Hürden H1 bis H8 (`docs/OPTIMIERUNG.md`) sind für häufig handelnde Intraday-Systeme gebaut:
- 30-Tage-Testfenster mit mindestens 5 Trades je Fenster,
- ein Tresor von 91 Tagen.

Eine Tagesstrategie handelt ein paar Dutzend Mal im Jahr. An H1 scheitert sie immer, wie bei H-1d (22 von 51 Fenstern).
Der Tresor enthält für sie nur 1 bis 3 Entscheidungen. Er ist zu kurz, um irgendetwas zu bestätigen.

P2 ist **keine Lockerung von H1 bis H8**:
- H1 bis H8 bleiben für Intraday-Strategien unverändert gültig.
- P2 gilt nur für Strategien, die höchstens einmal täglich nach Tagesschluss entscheiden.
- P2 wird vor jeder Rechnung festgelegt.
- Die statistischen Schwellen sind gleich streng (p < 0,05, DSR ≥ 0,95) oder strenger (Holm-Korrektur über alle
  Hauptvergleiche).

## Datenregeln

| Regel | Inhalt |
|---|---|
| D1 Herkunft | Tageskerzen von Bitstamp (`core/data_history.py`, BTC/USD ab 2011), Prüfsumme beim Laden protokolliert |
| D2 Abschnitte | **Entwurf** = Daten, die für die Gestaltung der Strategie schon angesehen wurden. **Prüfung** = Daten, die für diese Strategie noch nie ausgewertet wurden. Die Einteilung steht im Prüfplan jeder Hypothese, mit ehrlicher Angabe, was schon angesehen wurde |
| D3 Unabhängige Bestätigung | Mindestens eine Prüfmenge, die im Projekt nie ausgewertet wurde: eine **vorab festgelegte** Liste anderer Kryptowerte oder **künftige Daten** (Vorwärtstest ab Freigabe) |
| D4 Kein Vorgriff | Signal aus der Kerze bis einschließlich t, Handel zur Eröffnung t+1. Präfix-Invarianz wird je Strategie getestet |
| D5 Laden erst nach Freigabe | Prüfdaten werden erst geladen, wenn der Prüfplan freigegeben ist. Sie werden einmal ausgewertet, ein zweiter Blick zählt als neuer Versuch |
| D6 Überlebensverzerrung | Die Liste der Prüfwerte richtet sich nach dem **Handelsbeginn**, nicht nach dem heutigen Erfolg. Fehlende, eingestellte Werte werden als Einschränkung dokumentiert |

## Kostenregeln

- Gebühr 0,25 % und Slippage 0,05 % je Seite auf jeden gehandelten Anteil.
- Short-Anteile zahlen zusätzlich 0,03 % je Tag Leihgebühr.
- Stresstests: Kosten × 1,5, Kosten × 2 und Ausführung 1 Tag später.

## Hürden P2 (Reihenfolge, Abbruch bei der ersten nicht bestandenen)

| Hürde | Anforderung |
|---|---|
| P2-1 Datenmenge | Prüfzeitraum ≥ 3 Jahre je Prüfmenge **und** ≥ 30 Positionswechsel insgesamt. Sonst „nicht ausreichend bewertbar“ |
| P2-2 Positive Nettoerwartung | mittlere Tagesrendite nach Kosten > 0, Blockbootstrap (20 Tage) p < 0,05 |
| P2-3 Benchmarks | Sharpe nach Kosten besser als (a) Buy-and-hold, (b) gleiche mittlere Quote ohne Timing und (c) **fester BTC-Anteil 23 %** (ab 04.12.2026, siehe unten); je gepaarter Blockbootstrap. **Holm-korrigiert** p < 0,05 über alle Hauptvergleiche des Prüfplans |
| P2-4 Zufallstiming | zyklisch verschobene Kopien derselben Positionsfolge (gleiche Quote, Haltedauer, Kosten), p < 0,05 |
| P2-5 Kosten und Verzögerung | Kosten × 1,5, × 2 und 1 Tag später: Nettoerwartung > 0 und Sharpe ≥ Buy-and-hold |
| P2-6 Phasen | in keiner vorab genannten Marktphase (Ära) ein Sharpe mehr als 0,5 unter Buy-and-hold |
| P2-7 Mehrfachtest | DSR ≥ 0,95 mit ehrlicher Zahl aller je auf diesen Daten geprüften Varianten |
| P2-8 Nachbarn | jeder Zahlenparameter ±1 Rasterschritt: P2-2 und P2-3 (unkorrigiert) weiterhin erfüllt, sonst Zufallsspitze |
| P2-9 Unabhängige Bestätigung | auf der Prüfmenge nach D3: P2-2 und P2-3 erfüllt. Bei einem Vorwärtstest erst nach der vorab genannten Dauer |

**Status-Begriffe:**
- **verworfen:** eine Hürde ist nicht bestanden.
- **nicht ausreichend bewertbar:** P2-1 ist nicht erfüllt.
- **vorläufig:** P2-2 bis P2-8 sind bestanden, P2-9 steht noch aus.
- **belastbar:** alle Hürden sind bestanden.

## Werkzeuge

`forschung/code/tagesbewertung.py` (getestet in `tests/test_tagesbewertung.py`, nur künstliche Daten):
- Position mit Verzögerung
- Nettorendite mit Kosten und Leihe
- gepaarter Sharpe-Bootstrap und Mittelwert-Bootstrap
- Vergleich mit gleicher mittlerer Quote
- Zufallstiming
- Holm-Korrektur
- erwartetes Höchst-Sharpe für den DSR

## Ergänzung vom 04.12.2026: fester BTC-Anteil 23 % als eigener Benchmark

Freigegeben nach H-003. Für jede künftige Tagesstrategie gilt zusätzlich ein Benchmark (c):
- **fester Anteil von 23 %** des Kontos im jeweiligen Wert,
- gekauft zur Eröffnung des ersten Prüftags,
- nachgekauft oder verkauft nur, wenn der Anteil zur Eröffnung um mehr als 5 Prozentpunkte abweicht,
- gleiche Kosten wie die Strategie, kein Timing.

Der Wert 23 % ist der mittlere BTC-Anteil von Strategie A in H-003 und wird **nicht** mehr angepasst. Umsetzung:
`forschung/code/tagesbewertung.py` (`FESTER_ANTEIL`) und `forschung/code/h003_stufe_a.constant_account`. Der Benchmark
kommt zu (a) und (b) hinzu und verschärft P2-3 damit. Er ersetzt nichts.
