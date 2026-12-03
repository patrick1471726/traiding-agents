# Walk-Forward-Optimierung von System v1

**Nur Rückprüfung.** Die Optimierung handelt nicht, kennt kein Echtgeld und verändert den Paper-Betrieb nie.
Ihr Ergebnis ist höchstens ein **Vorschlag** (`champion.json` auf dem Branch `ergebnisse-opt`), den nur ein Mensch
übernehmen kann.

Lauf 1 (alter Optimierer mit fester Validierung, Ergebnis „nur Short“) ist unter `archiv/lauf1/` auf `ergebnisse-opt`
und in `docs/OPTIMIERUNG_lauf1.md` vollständig archiviert. Er ist **nicht** der Champion.

## Ablauf

```
|Einarbeitung 250 T| … Training k (180 T, rollierend) |Embargo| Test k (30 T) | … |Embargo| TRESOR (neueste ≥ 90 T) |
```

1. **Walk-Forward-Plan** (`core/walkforward.py`): Testfenster auf einem festen Kalenderraster. Neue Daten fügen Fenster
   hinzu, alte Grenzen bleiben. Embargo von 960 Kerzen (10 Tage) ist länger als die längste Haltedauer (480 Kerzen).
   Der Tresor wird von keiner Iteration benutzt. `check_plan()` bricht bei jeder Überlappung ab.
2. **Champion**: Start ist die aktuelle Live-Konfiguration (`START_PARAMS` = `DEFAULT_PARAMS` aus `core/system_live.py`).
3. **Kandidat**: Champion plus eine Änderung (vorhandene `candidates()`/`hints_from()`; Hinweise **nur aus
   Trainingsfenstern**), danach Kombinationen knapper Kandidaten, dazu Vorschläge aus der Analyse (schwache Seite abschalten).
4. **Hürden** in dieser Reihenfolge (die erste nicht bestandene beendet die Prüfung, alles wird protokolliert):

| Hürde | Bedingung |
|---|---|
| H1 Datenmenge | ≥ 60 Test-Trades und in ≥ ⅔ der Folds ≥ 5 Trades; sonst **„nicht ausreichend bewertbar“** |
| H2 besser als Champion | Bewertungszahl im Test ≥ Champion + 0,1, im Training besser, in ≥ 60 % der Folds besser |
| H5 Long/Short getrennt | jede eingeschaltete Seite für sich: Erwartung je Trade nach Kosten ≥ 0 (ab 10 Trades); getrennte Läufe nur Long / nur Short werden zusätzlich protokolliert |
| H4 Marktphasen | Trend (auf/ab/seit) × Schwankung (hoch/niedrig), nur aus Vortagesdaten: keine Phase mehr als 2 % des Kontos schlechter als beim Champion |
| H3 Kosten und Verzögerung | bei Kosten ×1,5 und ×2 sowie Einstieg 1 Kerze später: nicht schlechter als der Champion und nicht negativ |
| H6 Statistik | gepaarter Block-Bootstrap der Tagesdifferenz p < 0,05 **und** Deflated Sharpe Ratio der Verbesserung ≥ 0,95 (Messlatte steigt mit der Zahl aller bisherigen Versuche) |
| H7 Robustheit | Nachbarwerte der geänderten Zahl sind nicht schlechter als der Champion (Plateau statt Spitze) |
| H8 Tresor | ≥ 15 Trades, nicht schlechter als der Champion, nicht negativ, Zufallstest (zufällige Richtung) p ≤ 0,05; höchstens 3 Blicke je Tresor, danach „wartet auf neue Daten“ |

5. **Einstufung** eines neuen Champions: **belastbar** nur, wenn er zusätzlich signifikant besser ist als gar nicht zu
   handeln (Bootstrap p < 0,05, DSR ≥ 0,95, Gesamtergebnis positiv). Sonst „Forschungs-Champion (besser, aber ohne
   nachgewiesenen Vorteil)“.

Die Grenzwerte stehen in `core/optimizer.py` (`GATES`). Sie werden nicht gelockert, damit etwas als Erfolg gilt.

Kosten im Backtest: Gebühr 0,25 % + Slippage 0,05 % je Seite (`core/risk_gate.py`, `COST_ONE_WAY`) und 0,03 %/Tag
Leihgebühr. Stop-Ausführung bei Kurslücken zum schlechteren Eröffnungskurs. Die Entscheidung des Risk Gate bleibt im
Kostenstress wie live, nur das Ergebnis wird mit den höheren Kosten gerechnet.

## Dateien auf `ergebnisse-opt`

| Datei | Inhalt |
|---|---|
| `REPORT.md` | Übersicht: Champion, Folds, Long/Short, Phasen, Champion-Wechsel, Laufzeiten, alle Versuche |
| `iterations.jsonl` | jeder Versuch (auch verworfene) mit allen Hürden, Folds, Phasen, Seiten, Statistik; nur anhängen |
| `champions.jsonl` | jeder Champion-Wechsel mit Begründung |
| `champion.json` | aktueller Champion (Vorschlag) mit „live 1:1 umsetzbar: ja/nein“ |
| `opt_state.json` | Spielstand für die exakte Fortsetzung |
| `ereignisse.jsonl` | Budget-Entscheidungen, neue Daten, Archivierung, Abgleich nach Abbruch |
| `plan.json` | Walk-Forward-Fenster des letzten Laufs |

Der Branch wird nicht mehr überschrieben (kein Force-Push); jeder Zwischenstand ist ein eigener Commit.

## Bedienung

- **Starten:** GitHub → Actions → „Optimierung“ → *Run workflow* → Branch `research/system-v1`.
  Eingaben: `max_iter`, `max_minutes` (höchstens 250), `force` (Wochenbudget übergehen, z. B. Probelauf).
- **Grenzen:** Job höchstens 300 Minuten; Rechenzeit höchstens 250 Minuten; höchstens 1 Lauf je 7 Tage.
  Es gibt keinen Zeitplan und keinen Selbst-Neustart. (Zeitgesteuerte Läufe startet GitHub nur vom Hauptzweig `main`;
  ein wöchentlicher Automatiklauf bräuchte daher eine bewusste Entscheidung, die Datei nach `main` zu bringen.)
- **Stoppen:** Lauf abbrechen (der Stand der letzten vollständigen Iteration bleibt; der Sicherungsschritt läuft auch
  nach dem Abbruch), Repository-Variable `OPT_ENABLED` auf `false` setzen, oder eine Datei `STOP` auf `ergebnisse-opt` anlegen.
- **Fortsetzen:** Stopp-Grund entfernen und neu starten. Der Lauf macht exakt an der letzten gespeicherten Iteration weiter
  (getestet: unterbrochene und durchgehende Läufe ergeben identische Protokolle).
- **Zwischensicherung:** alle 10 Minuten und am Ende (`scripts/save_opt.sh`).
- **Lokal:** `CANDLES_FILE=kerzen.csv OUT=results/opt python run_optimize.py`

## Übernahme in den Paper-Betrieb (nur von Hand)

Die Optimierung schreibt nie `system_params.json` und nie nach `paper/`/`paper-state` (durch Tests abgesichert).
Eine Übernahme ist eine bewusste, eigene Änderung per Pull Request. Ist `live_faehig` = nein, kennt der Live-Code
mindestens einen Parameter nicht (`sides`, `skip_weekend`, `skip_hours`, `cooldown`, `bias_block`, `aw`, `tw`); dann wäre
zusätzlich eine Änderung am Live-Code nötig, die gesondert geprüft werden muss.

## Bekannte Grenzen

- Endloses Optimieren auf denselben Daten passt sich irgendwann dem Zufall an. DSR, Tresor und Blickbegrenzung bremsen das,
  verhindern es aber nicht ganz. Die beste Prüfung sind neue Daten und danach der Papierhandel.
- Der Stimmungs-Agent (Sentiment) läuft nur live, nicht im Backtest; die Rückprüfung bildet den Live-Betrieb daher nicht
  vollständig ab.
- „Keine belastbare Verbesserung gefunden“ ist ein gültiges und wahrscheinliches Ergebnis.
