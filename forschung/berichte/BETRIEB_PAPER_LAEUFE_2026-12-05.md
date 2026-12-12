# Befund Betrieb: Der tägliche Paper-Lauf kann verdrängt werden (05.12.2026)

Nur gelesen, nichts geändert. `main`, Paper- und Workflow-Konfiguration sind unverändert. Die Änderung bleibt deine
Entscheidung.

## Befund

- `paper.yml`, `nachtbetrieb.yml` und `beobachter.yml` auf `main` nutzen dieselbe Gruppe `concurrency: paper-trading`.
  Das ist richtig, weil alle drei den Branch `paper-state` überschreiben.
- GitHub erlaubt je Gruppe **einen laufenden und einen wartenden** Lauf. Kommt ein neuer hinzu, wird der wartende
  abgebrochen. Das gilt auch mit `cancel-in-progress: false`.
- Der Nachtbetrieb läuft bis zu 5,5 Stunden (335 Minuten Schleife) und startet laut Zeitplan alle 3 Stunden
  (`7 */3 * * *`). Damit wartet fast immer ein Lauf.

**Beleg (04.12.2026, UTC):**

| angelegt | Lauf | Ergebnis |
|---|---|---|
| 02:14 | Nachtbetrieb | abgebrochen 02:29 (verdrängt durch Paper) |
| 02:29 | **Paper-Trading (täglich)** | **abgebrochen 03:48** (verdrängt durch Beobachter) |
| 04:17 | Nachtbetrieb | erfolgreich bis 10:25 |

Am 04.12.2026 gab es deshalb **keinen täglichen Paper-Lauf**.

Seit dem Merge vom 04.12.2026, 20:45, hat der Beobachter keinen Zeitplan mehr. Das verringert das Problem, löst es aber
nicht: Der nächste Nachtbetrieb-Lauf alle 3 Stunden kann einen wartenden Paper-Lauf genauso verdrängen, solange noch
ein Nachtbetrieb läuft.

## Folge

- Für H-009 hat das **keine Folge**. Die Auswertung rechnet Strategie A und die Benchmarks 2029 aus den
  Bitstamp-Tageskerzen nach, nicht aus `paper-state`.
- Für den Paper-Betrieb heißt das: Es fehlen Tage, also ist die Paper-Historie lückenhaft, und Entscheidungen werden
  verspätet ausgeführt.

## Vorschlag (deine Entscheidung, Änderung auf `main`)

**Variante 1 (kleinste Änderung):** Zeitplan des Nachtbetriebs von alle 3 auf alle 6 Stunden, also `7 */6 * * *`.

- Ein Lauf (≤ 5,6 Stunden mit Einrichtung) endet vor dem nächsten Start. Es wartet also höchstens der Paper-Lauf, und
  ihn verdrängt niemand mehr.
- Nachteil: Zwischen zwei Nachtbetrieb-Läufen entsteht eine Lücke von etwa 25 Minuten ohne Kursprüfung.

**Variante 2:** Paper bekommt eine eigene Gruppe. Dann laufen Paper und Nachtbetrieb aber gleichzeitig und überschreiben
`paper-state` gegenseitig per Force-Push. Dafür müsste der Speicherschritt Zustände zusammenführen. Das ist deutlich
aufwendiger und fehleranfälliger. **Nicht empfohlen.**

**Empfehlung: Variante 1.** Danach eine Woche lang prüfen, ob jeder Tag einen erfolgreichen Paper-Lauf hat.

## Umsetzung vorbereitet (05.12.2026)

Variante 1 liegt fertig auf Branch `claude/youthful-dirac-ba84ue`, Commit a3f3267, abgezweigt von `main` 9e2f4fd.
Geändert ist nur der Zeitplan in `.github/workflows/nachtbetrieb.yml`. **Nicht zusammengeführt.** Das Zusammenführen
in `main` bleibt deine Entscheidung, gemäß der Vorgabe „keine Merges“.

## Nachtrag 05.12.2026, 10:40 UTC: Fehler wiederholt, zweiter Vorschlag geprüft, Empfehlung geändert

Nur gelesen, nichts geändert.

**Wiederholung.** Der tägliche Lauf vom 05.12.2026 (angelegt 01:37 UTC) wurde ebenfalls abgebrochen
(`cancelled`, 04:00 UTC). Seit dem Neustart der Konten am 03.12.2026 gab es **keinen** erfolgreichen täglichen
Paper-Lauf. `paper-state` enthält deshalb kein Hauptkonto (`state.json`, `journal.csv`, `REPORT.md` im Wurzelordner fehlen).

**Wer schreibt was in `paper-state`** (Stand 27563a4):

| Ordner | Schreiber | Hinweis |
|---|---|---|
| `system/` | Nachtbetrieb (`run_system.py` von `research/system-v1`) | aktiv |
| Wurzel und `short/` | täglicher Paper-Lauf (`run_paper.py`) | Wurzel fehlt; `short/` zuletzt 04.12. 19:00 vom Beobachter fortgeschrieben |
| `hebel/`, `beobachter/` | Beobachter | ohne Zeitplan seit 04.12.2026, 20:45; nur mitgetragen |

**Zweiter Vorschlag:** Branch `fix/paper-eigener-branch`, Commit 66fb93f (aus einer anderen Sitzung). Der tägliche
Lauf bekommt eine eigene Gruppe (`paper-taeglich`) **und** einen eigenen Zustands-Branch (`paper-state-taeglich`).
Geändert ist nur `.github/workflows/paper.yml`.

| Kriterium | Variante 1 (a3f3267, Zeitplan 6 h) | Eigener Branch (66fb93f) |
|---|---|---|
| Verdrängung des täglichen Laufs | nur unwahrscheinlich (Lauf ≤ 5,6 h vor dem nächsten Start) | ausgeschlossen (eigene Gruppe) |
| Gegenseitiges Überschreiben | keins (eine Gruppe) | keins (getrennte Branches, getrennte Ordner) |
| Lücke im Nachtbetrieb | ca. 25 min je 6 h | keine |
| Fortführung des Kontos `short/` | ja | Neustart auf leerem Branch; alter Stand bleibt in `paper-state` stehen |
| Hauptkonto | ohnehin seit 03.12. ohne Lauf | ohnehin seit 03.12. ohne Lauf |

Meine frühere Ablehnung von Variante 2 setzte einen **gemeinsamen** Zustands-Branch voraus. Mit getrennten Branches
entfällt das Problem, weil sich die Schreiber nicht überschneiden: Der Nachtbetrieb schreibt nur `system/`, der
tägliche Lauf nur Wurzel und `short/`. Der Neustart von `short/` kostet nichts Wesentliches, weil seit dem
Kontoneustart am 03.12. erst gut ein Tag Historie besteht.

**Geänderte Empfehlung: 66fb93f statt a3f3267.** Es sollte nur **einer** der beiden zusammengeführt werden. Danach eine
Woche lang prüfen, ob jeder Tag einen erfolgreichen Lauf „Paper-Trading“ hat und ob `paper-state-taeglich` jeden Tag
einen Commit erhält. Für H-009 hat beides keine Folge (Auswertung aus Bitstamp-Tageskerzen, nicht aus Paper-Zuständen).
Zusammenführen bleibt deine Entscheidung (Vorgabe „keine Merges“, Paper-Konfiguration unverändert).

## Umsetzung 05.12.2026, 10:35 UTC (vom Nutzer erlaubt)

Erlaubnis des Nutzers: „paper korrektur kannst du machen nur bitcion keine anderen kryptos“.

- `main` per Fast-Forward von 9e2f4fd auf **66fb93f** gesetzt (kein Merge-Commit; nur `.github/workflows/paper.yml`).
- Geprüft: Der tägliche Lauf handelt nur `BTC-EUR` (`config.py`: `MARKET = "BTC-EUR"`); keine anderen Kryptowerte im Code des Laufs.
- Lauf von Hand gestartet: Run 47510114592, **erfolgreich**. Neuer Branch `paper-state-taeglich` mit `short/`
  (Konto neu gestartet; erste Einträge 05.12.2026 10:00).
- Korrektur meines Nachtrags: Das fehlende Hauptkonto im Wurzelordner ist **gewollt**. `run_paper.py` führt seit dem
  Neustart nur noch ein Konto (`short/`); die früheren Konten sind eingefroren (Archiv `paper-archiv-2026-12-03`).
- Branch `claude/youthful-dirac-ba84ue` (a3f3267, Variante 1) ist damit **überholt** und wird nicht zusammengeführt.
- Nicht geändert: Risiko- und Live-Einstellungen, Nachtbetrieb, Forschungscode.
- Kontrolle: in den nächsten 7 Tagen täglich ein erfolgreicher Lauf „Paper-Trading“ und ein Commit auf `paper-state-taeglich`.

## Kontrolle Tag 1 (06.12.2026, 02:00 UTC, nur gelesen)

| Prüfung | Ergebnis |
|---|---|
| Zeitgesteuerter Lauf „Paper-Trading“ | Run 47592934372, angelegt 01:24 UTC (GitHub-Verzögerung gegenüber cron 00:12), **erfolgreich**, Commit 66fb93f |
| Neuer Commit auf `paper-state-taeglich` | ja, 102dcaa „Paper-Zustand 2026-12-06“ |
| Neuer Journaleintrag | 2026-12-06 01:00, BTC 40 260, Kontowert 299,21 |

Erster automatischer Lauf seit der Korrektur ohne Verdrängung. Weitere Kontrolle: über die nächsten Tage je ein
erfolgreicher Lauf pro Tag. Nichts geändert.

## Zwischenkontrolle 08.12.2026 (nur gelesen)

| Tag | Lauf „Paper-Trading“ (zeitgesteuert) | Commit `paper-state-taeglich` | Journal (01:00 UTC) |
|---|---|---|---|
| 06.12. | 47592934372, erfolgreich | 102dcaa | BTC 40 260, Konto 299,21 |
| 07.12. | 47729190795, erfolgreich | vorhanden | BTC 42 479, Konto 294,95 |
| 08.12. | 47962823930, erfolgreich | 5c96c71 | BTC 43 070, Konto 293,32 |

Drei von drei zeitgesteuerten Läufen seit der Korrektur erfolgreich. Nachtbetrieb: Jeder zweite Start wird als
wartender Lauf von seinem eigenen Nachfolger abgebrochen; die übrigen laufen erfolgreich und lösen sich lückenlos ab.
Das ist durch die Gruppe so gewollt und schadet nicht, kostet aber Warteschlangenplätze. Keine Änderung nötig.
Wochenkontrolle bleibt am 12.12.2026 eingeplant.

## Wochenkontrolle 06.–12.12.2026 (nur gelesen)

| Tag | Lauf „Paper-Trading“ (zeitgesteuert) | angelegt (UTC) | Journaleintrag |
|---|---|---|---|
| 06.12. | 47592934372 erfolgreich | 01:24 | ja |
| 07.12. | 47729190795 erfolgreich | 01:27 | ja |
| 08.12. | 47962823930 erfolgreich | 01:28 | ja |
| 09.12. | 48205590381 erfolgreich | 01:31 | ja |
| 10.12. | 48451901334 erfolgreich | 01:52 | ja |
| 11.12. | 48693640152 erfolgreich | 01:52 | ja |
| 12.12. | 48915295309 erfolgreich | 01:49 | ja |

**7 von 7 Tagen erfolgreich, kein Abbruch.** Die Korrektur 66fb93f gilt damit als bestätigt. Hinweis:
`paper-state-taeglich` wird bei jedem Lauf als einzelner Commit neu geschrieben (Force-Push); der Nachweis je Tag
steht deshalb im Journal `short/journal.csv`, nicht in der Commit-Historie. GitHub startet den Lauf 1¼–1¾ Stunden
nach der Cron-Zeit 00:12 UTC; das ist für einen Tageslauf unerheblich.
