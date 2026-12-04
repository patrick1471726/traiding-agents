# Fortschritt und nächste Aufgabe

Diese Datei wird nach jedem Zyklus aktualisiert, damit die Arbeit nach einer Unterbrechung nahtlos weitergehen kann.

## Zyklus 1 (04.12.2026): Projektanalyse und Werkzeuge

| Schritt | Ergebnis |
|---|---|
| Hypothese / Frage | Welche Teile des Ziels sind unter den geltenden Grenzen umsetzbar? Was fehlt an Werkzeugen? |
| Datenprüfung | keine echten Daten geladen. Nur künstliche Kurse |
| Implementierung | `forschung/sim/multipos.py`, `forschung/sim/risiko.py`, `forschung/sim/walkforward_suche.py`, `forschung/code/teststaerke.py`, `forschung/code/sim_stopp_ziel_kuenstlich.py`, `forschung/code/niveau_bootstrap.py` |
| Test | 41 neue Tests: `test_sim_multipos.py` (21), `test_sim_risiko.py` (11), `test_walkforward_suche.py` (5), `test_teststaerke.py` (2), `test_niveau_bootstrap.py` (2). Gesamt 409 grün |
| Bewertung | `forschung/berichte/PROJEKTANALYSE_2026-12-04.md`, `forschung/berichte/SIM_STOPP_ZIEL_KUENSTLICH.md` |
| Kernaussagen | Stopp und Ziel erzeugen keinen Vorteil, sondern kosten nach Kosten umso mehr, je enger sie sind. Tageskerzen sind für Stopps unter etwa 2–4 % zu grob. Ein Sharpe-Vorsprung unter etwa 0,9 ist in 3 Jahren kaum nachweisbar. Die Bootstrap-Tests halten ihr Niveau auch bei dicken Rändern |
| Nächste Frage | Welche Prüfung mit unverbrauchten Daten hat die größte Teststärke? Daraus folgen die Entwürfe der Prüfpläne |

## Nächste Aufgabe

1. Prüfplan-Entwurf H-008 (Trendfilter auf ETH, LTC und XRP) mit Teststärke-Abschätzung. Vorlage zur Freigabe, keine
   Daten laden.
2. Prüfplan-Entwurf H-011 (Risikoschicht mit mehreren Positionen als Entwicklungsstudie). Vorlage zur Freigabe.
3. A8 vervollständigen: Ablauf über mehrere Tage mit Zustandsspeicherung und Wiederanlauf nach Absturz.

## Offene Entscheidungen beim Nutzer

- Freigabe H-009 (Hauptplan Fassung 4, Ergänzung F Fassung 5).
- Ob die Zielbeschreibung die bisherigen Grenzen ändern soll. Bis zu einer ausdrücklichen Änderung gelten sie
  unverändert, siehe `forschung/FORSCHUNGSPLAN.md`.
