# Forschungsübersicht

Zentrale Liste aller Hypothesen. Frühere Ergebnisse werden nie überschrieben, neue Zeilen kommen dazu.
Stand 04.12.2026. Prüfrahmen P2 für Tagesstrategien ist freigegeben (H1–H8 für Intraday unverändert). Branch: `research/forschung`.

| ID | Strategie | Status | Prüfplan | Ergebnis | Abbruchgrund | Daten | Nächster Schritt |
|---|---|---|---|---|---|---|---|
| H-001 | System v1 (Strategie B), Optimierung Lauf 1 und 2 | **verworfen** | `docs/OPTIMIERUNG.md` (H1–H8) | 500 Versuche, kein Champion-Wechsel. Champion: Profitfaktor 0,52, −0,23 % Konto je Trade | Gescheitert an H1 210×, an H2 98×, an H5 92× (Lauf 2) | Bitvavo 15m, 51 Testfenster 05/2022–08/2026, Prüfsumme `39411ccdfaf56a90` | abgeschlossen |
| H-001a | Ursachenanalyse System v1 | **abgeschlossen** | – | Vor Kosten kein Vorteil. 15m-Signale zeigen in die falsche Richtung, Short ist vor Kosten negativ | – | wie H-001, nur Testfenster | – |
| H-002 | System v1, Long-only, nur 1d, 3 Tage Haltedauer | **nicht ausreichend bewertbar** | `docs/HYPOTHESE_1D.md` | H1: 22/51 Fenster mit ≥ 5 Trades (nötig 34) | H1 nicht bestanden, Tresor geschlossen | wie H-001 | abgeschlossen (`docs/ABSCHLUSS_SYSTEM_V1.md`) |
| H-003 | Strategie A (Tages-Trend-Ensemble) unverändert unter P2 | **verworfen – P2-3 nicht bestanden** (endgültig). Strategie A archiviert als Forschungsreferenz (`forschung/referenzen/STRATEGIE_A.md`) | `forschung/hypothesen/H-003_strategie_a.md`, `H-003_ergaenzung_1.md` | Nettoerwartung > 0 signifikant (p 0,0002). Sharpe 1,55 vs Buy-and-hold 1,22 (p 0,027, Holm 0,136) und vs fester Anteil 23 % 1,30 (p 0,067). Rückgang 22 % vs 85 % | Timing-Vorteil gegenüber festem Anteil nicht nachgewiesen (schon unkorrigiert p > 0,05) | BTC/USD Bitstamp 2011–03.12.2026, SHA-256 `74eff91f…`; Stufe B entfällt, ETH/LTC/XRP unberührt | Bericht `forschung/berichte/H-003_stufe_a.md`. Keine ETH/LTC/XRP-Daten für H-003 |
| H-004 | Kostensenkung durch Limit-Orders (Maker statt Taker) | Idee | – | – | – | braucht Gebührenstaffel und Ausführungsdaten | Gebühren und Füllquote klären, erst danach Prüfplan |
| H-005 | Kurzfristige Gegenbewegung nach Extrembewegungen | Idee, zurückgestellt | – | Hinweis aus H-001a: 13–33 bp < 60 bp Kosten | – | – | nur sinnvoll, wenn H-004 die Kosten deutlich senkt |
| **H-006** | Volatilitätsgesteuerter Anteil ohne Trendfilter (Strategie A ohne Trend-Agent) | **Prüfplan zur Freigabe** | `forschung/hypothesen/H-006_volatilitaetssteuerung.md` | – | – | Stufe A: BTC täglich (vorhanden, verbraucht, nur Vorstufe). Stufe B: ETH/LTC/XRP erst nach bestandener Stufe A | Freigabe des Plans und Wahl zur Notbremse |
| H-007 | Trend über mehrere Kryptowerte (Querschnitt) | Idee | – | – | – | braucht Prüfmenge X | nicht vor H-003, sonst wäre X verbraucht |

## Benchmarks für Tagesstrategien

Seit 04.12.2026 gilt in P2-3 zusätzlich der **feste BTC-Anteil von 23 %** (Band 5 Prozentpunkte, gleiche Kosten) als eigener Benchmark, neben Buy-and-hold und gleicher mittlerer Quote.

## Priorität und Begründung (Stand vor H-003; aktuelle Empfehlung: H-006, siehe deren Prüfplan)

1. **H-003 zuerst.** Strategie A ist die einzige Strategie mit Tageshorizont, und dieser Horizont ist kostenverträglich.
   Sie ist unverändert prüfbar, ohne Suchraum. Sie wurde nie signifikanzgeprüft, und ihr Ergebnis entscheidet, ob
   Trendfolge im Projekt einen eigenen Vorteil hat.
2. **H-004 als Voraussetzung für alles Kurzfristige.** Die Kosten von 60 bp je Runde sind der stärkste Hebel, wie
   H-001a gezeigt hat. Bevor es eine kurzfristige Hypothese geben kann, müssen die tatsächlichen Maker-Gebühren und
   eine realistische Füllquote geklärt sein. Beides ist **nicht** verifiziert. Ich nenne hier bewusst keine Zahlen.
3. **H-005 und H-007 bewusst zurückgestellt.** H-005 liegt nach heutigem Stand unter den Kosten. H-007 würde die
   unabhängige Prüfmenge X verbrauchen, die H-003 braucht.

## Verbrauchte Daten (wichtig gegen Data-Snooping)

| Daten | Wofür schon angesehen |
|---|---|
| BTC Bitvavo 15m 2021–08/2026 | H-001 (518 Versuche), H-001a, H-002 |
| BTC Tresor 15m 04.09.–04.12.2026 | **nie geöffnet** |
| BTC Bitstamp täglich 2012–2020 | Entwurf von Strategie A |
| BTC Bitstamp täglich 2021–2026 | Holdout von Strategie A, schon ausgewertet |
| BTC Bitstamp täglich 2011–03.12.2026 | H-003 Stufe A (1 Strategie, Abbruch bei P2-3) |
| ETH, LTC, XRP täglich | **nie** |

## Verzeichnisse

- `forschung/hypothesen/`: Prüfpläne
- `forschung/ergebnisse/`: Rohergebnisse je Hypothese
- `forschung/berichte/`: Berichte
- `forschung/code/`: neuer Prüfcode

Ältere Dateien unter `docs/`, `core/` und `results/` bleiben an ihrem Ort.
