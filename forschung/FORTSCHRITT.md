# Fortschritt und nächste Aufgabe

Diese Datei wird nach jedem Zyklus aktualisiert, damit die Arbeit nach einer Unterbrechung nahtlos weitergehen kann.

## Zyklus 1 (04.12.2026): Projektanalyse und Werkzeuge

| Schritt | Ergebnis |
|---|---|
| Hypothese / Frage | Welche Teile des Ziels sind unter den geltenden Grenzen umsetzbar? Was fehlt an Werkzeugen? |
| Datenprüfung | keine echten Daten geladen. Nur künstliche Kurse |
| Implementierung | `forschung/sim/multipos.py`, `forschung/sim/risiko.py`, `forschung/sim/walkforward_suche.py`, `forschung/code/teststaerke.py`, `forschung/code/sim_stopp_ziel_kuenstlich.py`, `forschung/code/niveau_bootstrap.py` |
| Test | 43 neue Tests: `test_sim_multipos.py` (23), `test_sim_risiko.py` (11), `test_walkforward_suche.py` (5), `test_teststaerke.py` (2), `test_niveau_bootstrap.py` (2). Gesamt 411 grün |
| Bewertung | `forschung/berichte/PROJEKTANALYSE_2026-12-04.md`, `forschung/berichte/SIM_STOPP_ZIEL_KUENSTLICH.md` |
| Kernaussagen | Stopp und Ziel erzeugen keinen Vorteil, sondern kosten nach Kosten umso mehr, je enger sie sind. Tageskerzen sind für Stopps unter etwa 2–4 % zu grob. Ein Sharpe-Vorsprung unter etwa 0,9 ist in 3 Jahren kaum nachweisbar. Die Bootstrap-Tests halten ihr Niveau auch bei dicken Rändern |
| Nächste Frage | Welche Prüfung mit unverbrauchten Daten hat die größte Teststärke? Daraus folgen die Entwürfe der Prüfpläne |

## Zyklus 2 (04.12.2026): H-011 Entwicklungsstudie

| Schritt | Ergebnis |
|---|---|
| Hypothese / Frage | Bringen Stopp, Ziel, Risiko je Trade und Hebel ≤ 3 auf 8 Trendsignale als eigene Positionen mehr als der feste 23-%-Anteil? |
| Datenprüfung | BTC täglich, SHA-256 `74eff91f…` geprüft, verbraucht. Ein Lauf nach eingefrorener Fassung 2 (83b2223), Code vorher committet (926ca3d) |
| Implementierung | `forschung/code/h011_risikoschicht.py`, Simulator um `Schliessen` erweitert |
| Test | `tests/test_h011_risikoschicht.py` (5, künstliche Kurse), 2 neue Simulatortests. Gesamt 418 grün |
| Bewertung | `forschung/berichte/H-011_ergebnis.md`: **kein Kandidat**, alle 4 Bedingungen verfehlt. Keine der 81 Varianten über dem festen Anteil |
| Kernaussagen | Hebel ist bei risikobasierter Größe wirkungslos und kostet nur Funding. Mittleres Exposure ≤ 14 % gegen 23 %. Notabschaltung in 45 von 81 Varianten. Die Kennzahl „offenes Risiko“ erfasst die Abgabe von Buchgewinnen nicht |
| Nächste Frage | H-008 (Trendfilter allein auf ETH/LTC/XRP) endgültig festlegen und über das einmalige Laden entscheiden |

## Zyklus 3 (05.12.2026): Betriebssicherheit und Werkzeug

| Schritt | Ergebnis |
|---|---|
| Ruleset `main` | vom Nutzer aktiviert, per API bestätigt: Ziel Default-Branch, Löschen und Force-Push gesperrt |
| CI-Fehler | „Tests“ und „Forschung“ auf `research/forschung` schlugen seit 926ca3d fehl. Ursache: ein verschachtelter f-String in `h011_risikoschicht.name()` ist erst ab Python 3.12 gültig, die CI nutzt 3.11. Behoben (nur Syntax, alle 81 Namen identisch). Alle Dateien unter 3.11 geparst. Testsuite unter 3.11: 419 bestanden, 1 übersprungen |
| Werkzeug | `Position.risiko_bis_stopp_markt` und `Ergebnis.risiko_markt`: Risiko bis Stopp ab aktuellem Kurs, erfasst die Abgabe von Buchgewinnen (Befund aus H-011). 2 neue Tests. H-011 wurde **nicht** neu gerechnet |
| H-009 | Umgebung festgehalten: `forschung/umgebung/h009_pip_freeze.txt`. Hinweis: Die CI installiert ungepinnte Versionen (derzeit pandas 3.1.2), maßgeblich für 2029 bleibt die Festlegung im Plan |
| Schutz H-009 | Forschungs-Workflow lud bei jedem Push die BTC-Historie bis heute und legte Backtests öffentlich ab. Laufenden Lauf abgebrochen (00:16 UTC, keine abgeschlossene Kerze des Prüfzeitraums), Push-Auslöser auf `research/forschung` entfernt (245974d). Siehe Nachtrag in `forschung/berichte/H-009_freigabe.md` |
| Betrieb `main` | Der tägliche Paper-Lauf wurde am 04.12.2026 verdrängt (gemeinsame `concurrency`-Gruppe mit dem Nachtbetrieb). Befund und Vorschlag: `forschung/berichte/BETRIEB_PAPER_LAEUFE_2026-12-05.md`. Nichts geändert, Entscheidung beim Nutzer |

## Zyklus 4 (05.12.2026): H-012, erster unabhängiger Test von Strategie A

| Schritt | Ergebnis |
|---|---|
| Hypothese | Strategie A unverändert schlägt den festen 23-%-Anteil auf unberührten Kryptowerten (E8) |
| Datenprüfung | Plan vor Abruf eingefroren (1c85eae). 106 Paare geladen. Vorfall: RLUSD-Paare von BTC/ETH/XRP mitgeladen, nie gelesen. 6 Werte erfüllen die Einschlussregeln |
| Implementierung / Test | `daten_h012.py`, `h012_auswertung.py`, `tests/test_h012.py` (7) |
| Bewertung | **nicht bestanden**: Sharpe 0,08 gegen 0,13, p = 0,54. Robustheit ebenfalls verfehlt. `forschung/berichte/H-012_ergebnis.md` |
| Nächste Frage | Gibt es noch eine Prüfung mit unabhängigen Daten und ausreichender Teststärke? Sonst bleibt nur der Vorwärtstest H-009 |

## Zyklus 5 (05.12.2026): Höhe des festen Anteils, Betrieb

| Schritt | Ergebnis |
|---|---|
| Frage | Welcher feste BTC-Anteil ist ohne Wissen über die künftige Rendite robust? |
| Datenprüfung | keine Marktdaten. Szenarien vorab angenommen |
| Implementierung / Test | `forschung/code/anteil_analyse.py`, `tests/test_anteil_analyse.py` (4) |
| Bewertung | robuster Anteil ≈ 20 % (minimax regret mit Rückgangsgrenze). Der 23-%-Benchmark ist vertretbar. `forschung/berichte/ANTEIL_ENTSCHEIDUNGSANALYSE.md` |
| Betrieb | Korrektur des Nachtbetrieb-Zeitplans auf Branch `claude/youthful-dirac-ba84ue` (a3f3267), nicht zusammengeführt |

## Zyklus 6 (05.12.2026): Generalprobe der H-009-Endauswertung

Nur künstliche Kurse, keine Netzverbindung, keine Änderung am freigegebenen Auswertungscode (identisch mit db3c621).

| Prüfung | Ergebnis |
|---|---|
| Ganzer Weg Bitstamp-Antwort → `fetch_history_daily` → CSV wie `daten_tag.py` → `h009_auswertung.main()` | läuft; laufende Kerze 05.12.2029 wird verworfen, letzte Kerze 04.12.2029, V-1 bestanden |
| Schutz gegen zweiten Lauf | greift („kein Überschreiben“) |
| Prüfsumme der festgeschriebenen Zufallspfade bei voller Zahl | stimmt in der heutigen Umgebung |
| Laufzeit bei voller Zahl (bis Abbruch an V-2 auf künstlichen Daten) | 12 s |
| Zwischenstand 2027 über denselben Datenweg | 365 Kerzen, 365 Kalendertage |

Test: `tests/test_h009_generalprobe.py`. Zweck: Formatfehler heute finden, nicht erst 2029.

## Nächste Aufgabe

1. ~~Prüfplan-Entwurf H-008~~ erledigt: `forschung/hypothesen/H-008_trendfilter_altcoins.md` (wartet auf Freigabe)
2. ~~Entwurf H-011~~ erledigt: `forschung/hypothesen/H-011_risikoschicht_entwurf.md` (wartet auf Freigabe)
3. ~~A8~~ erledigt: Zustand speichern und laden, Wiederanlauf ohne doppelte Ausführung.
4. ~~H-011~~ erledigt: kein Kandidat (`forschung/berichte/H-011_ergebnis.md`).
5. ~~Entscheidung H-008~~ getroffen: nicht durchgeführt, Daten bleiben Reserve (E5).
6. Abschlussbericht: `forschung/berichte/ABSCHLUSSBERICHT_2026-12-04.md`.
7. **Blockiert:** Alle weiteren Schritte mit Renditeberechnung oder Datenerhebung (H-008, H-009, H-011, neue Datenarten)
   brauchen deine Freigabe. Ohne sie gibt es keine sinnvolle weitere Aufgabe in Gruppe A, die keine bloße Verfeinerung wäre.

Zusätzlich: Recherche zur Datenverfügbarkeit, `forschung/berichte/DATENQUELLEN_MACHBARKEIT.md`.

## Offene Entscheidungen beim Nutzer

- ~~Freigabe H-009~~ erteilt 04.12.2026 („mach alles selbst“), siehe `forschung/berichte/H-009_freigabe.md`. Offen beim Nutzer: Ruleset für `main` aktivieren (aus der Sitzung nicht möglich).
- Ob die Zielbeschreibung die bisherigen Grenzen ändern soll. Bis zu einer ausdrücklichen Änderung gelten sie
  unverändert, siehe `forschung/FORSCHUNGSPLAN.md`.
