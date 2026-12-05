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
