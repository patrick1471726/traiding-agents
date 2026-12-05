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
| H-006 | Volatilitätsgesteuerter Anteil ohne Trendfilter (Strategie A ohne Trend-Agent, Notbremse aus) | **verworfen – P2-3 nicht bestanden** (endgültig, archiviert: `forschung/referenzen/H-006.md`) | `forschung/hypothesen/H-006_volatilitaetssteuerung.md`, `H-006_spezifikation.md` | Nettoerwartung > 0 (p 0,0004). Sharpe 1,18 unter allen Benchmarks: B&H 1,22, gleiche Quote 40 % 1,26, fest 23 % 1,30 (p 0,64/0,76/0,87). Rückgang 44,9 % | alle P2-3-Differenzen negativ | BTC/USD Bitstamp, vorhandene Datei `74eff91f…`; Stufe B entfällt, ETH/LTC/XRP unberührt | Bericht `forschung/berichte/H-006_stufe_a.md`; weitere Schritte nur nach Freigabe |
| H-007 | Trend über mehrere Kryptowerte (Querschnitt) | Idee | – | – | – | braucht Prüfmenge X | nicht vor H-003, sonst wäre X verbraucht |
| H-008 | Trendfilter allein (8 Signale von Strategie A, ohne Volatilität und Bremse), nur auf ETH/LTC/XRP | **zurückgestellt, nicht durchgeführt** (Entscheidung E5, `forschung/berichte/ENTSCHEIDUNG_2026-12-04.md`) | `forschung/hypothesen/H-008_trendfilter_altcoins.md` | – | – | ETH/LTC/XRP täglich (unberührt, Reserve) | erst mit einem Kandidaten mit erwartetem Vorsprung ≥ 0,7 Sharpe p. a. |
| H-009 | Prospektiver Vorwärtsvergleich Strategie A gegen festen Anteil 23 % ab 05.12.2026, mit eigenständiger Funding-Beobachtung (Teil F) | **freigegeben 04.12.2026, Prüfzeitraum 05.12.2026–04.12.2029 läuft**; Teil F nicht aktiviert (Binance HTTP 451 von GitHub-Servern), `forschung/berichte/H-009_freigabe.md` | `forschung/hypothesen/H-009_vorwaertstest.md`, `H-009_ergaenzung_funding.md`; Freigabebericht `forschung/berichte/H-009_freigabebericht.md` | – | – | künftige BTC-Tagesdaten 05.12.2026–04.12.2029; Funding BTCUSDT (Binance) nur ab Beobachtungsbeginn | Freigabe; danach privates Repository, Übertragung, Verbindungstest, Aktivierung in getrennten Schritten. Keine Kalibrierung nach der Freigabe |
| H-010 | Positionierung am Derivatemarkt (Finanzierungssätze von Perpetual-Futures) | **Machbarkeit geprüft – Daten verfügbar, historische BTC-Timing-Hypothese nur eingeschränkt fair, zurückgestellt** | – (kein historischer Backtest) | keine Rendite berechnet | – | keine Funding-Daten geladen; Quellen und Lizenzen: `forschung/berichte/H-010_machbarkeit.md` | nur prospektive Beobachtung im Rahmen von H-009 möglich: Entwurf `forschung/hypothesen/H-009_ergaenzung_funding.md`, nicht freigegeben |
| H-011 | Risikoschicht mit mehreren Positionen (8 Trendsignale als eigene Positionen; Stopp, Ziel, Risiko je Trade, Hebel ≤ 3) | **kein Kandidat** (alle 4 Bedingungen verfehlt; beste Variante log-Wachstum 0,113 gegen 0,212 des festen 23-%-Anteils, Walk-Forward 0,078 gegen 0,157, DSR 0,91) | `forschung/hypothesen/H-011_risikoschicht_entwurf.md` | `forschung/berichte/H-011_ergebnis.md` | `forschung/ergebnisse/H-011/ergebnis.json` | BTC täglich (verbraucht), 81 Varianten; jetzt ≥ 118 Versuche | abgeschlossen. Hebel > 1 bei risikobasierter Größe ohne Nutzen |
| H-012 | Strategie A unverändert auf unberührten Bitstamp-Kryptowerten (ohne BTC/ETH/LTC/XRP) gegen festen Anteil 23 %, gepoolt, 01.01.2022–04.12.2026 | **nicht bestanden** (6 Werte; Sharpe A 0,08 gegen fest 23 % 0,13, p = 0,54; 2 von 6 Werten für A) | `forschung/hypothesen/H-012_strategie_a_altcoins.md` | `forschung/berichte/H-012_ergebnis.md` | `forschung/ergebnisse/H-012/ergebnis.json` | Bitstamp täglich, alle zugelassenen USD-Paare, einmal (verbraucht) | abgeschlossen |

## Werkzeuge und methodische Prüfungen (keine Hypothese, nur künstliche Daten)

| Datum | Inhalt | Bericht |
|---|---|---|
| 04.12.2026 | Projektanalyse, zentraler Forschungsplan, Simulator für mehrere Positionen, Quant-Werkzeuge, Walk-Forward-Suche, Teststärke, Stopp/Ziel-Prüfung, Niveau der Bootstrap-Tests | `berichte/PROJEKTANALYSE_2026-12-04.md`, `berichte/SIM_STOPP_ZIEL_KUENSTLICH.md`, `FORSCHUNGSPLAN.md`, `FORTSCHRITT.md` |

## Gemeinsame Auswertung H-003 und H-006 (BTC/USD täglich 2012–2026, nach Kosten)

| Variante | Trend | Volatilität | Sharpe | Rendite/Jahr | größter Rückgang | mittl. Anteil |
|---|---|---|---|---|---|---|
| Strategie A (H-003) | ja | ja | 1,55 | 31,0 % | 22,1 % | 23 % |
| H-006 | nein | ja | 1,18 | 30,4 % | 44,9 % | 40 % |
| fester Anteil 23 % | nein | nein | 1,30 | 23,6 % | 28,5 % | 23 % |
| Buy-and-hold | nein | nein | 1,22 | 88,3 % | 84,9 % | 100 % |

- Kein Baustein ist nachweisbar besser als ein fester Anteil.
- Die Volatilitätssteuerung allein schadet eher.
- Der Trendfilter ist der einzige Kandidat für einen Timing-Beitrag. Das ist nur berichtet, nicht geprüft.
- Bewertung mit **mindestens 118 Versuchen** auf BTC täglich (37 + 81 aus H-011).
- Details: `forschung/berichte/BESTANDSAUFNAHME_2026-12-04.md`.

## Benchmarks für Tagesstrategien

Seit 04.12.2026 gilt in P2-3 zusätzlich der **feste BTC-Anteil von 23 %** (Band 5 Prozentpunkte, gleiche Kosten) als **Pflicht-Benchmark**, neben Buy-and-hold und gleicher mittlerer Quote. Die BTC-Tagesdaten gelten als verbraucht: Jede künftige Bewertung darauf zählt mindestens 118 Versuche (seit H-011).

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
| BTC Bitstamp täglich 2011–03.12.2026 | H-003 Stufe A und H-006 Stufe A (je 1 Lauf, Abbruch bei P2-3), H-011 (1 Lauf, 81 Varianten). Künftig mindestens 118 Versuche zählen |
| ETH, LTC, XRP täglich | **nie**, unberührt (für H-003 und H-006 nicht geladen) |

## Verzeichnisse

- `forschung/hypothesen/`: Prüfpläne
- `forschung/ergebnisse/`: Rohergebnisse je Hypothese
- `forschung/berichte/`: Berichte
- `forschung/code/`: neuer Prüfcode

Ältere Dateien unter `docs/`, `core/` und `results/` bleiben an ihrem Ort.
