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
