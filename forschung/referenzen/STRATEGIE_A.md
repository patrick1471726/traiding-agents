# Forschungsreferenz: Strategie A (archiviert, unverändert)

Stand 04.12.2026. Strategie A ist hier als **feste Referenz** festgehalten. Sie wird für die Forschung nicht mehr
verändert. Der laufende Paper-Betrieb und die Live-Konfiguration sind davon unberührt. Ob und wie er weiterläuft,
entscheidest du.

## Definition (Code-Stand der Prüfung: `6d0250b`)

| Baustein | Inhalt |
|---|---|
| Trend (`agents/trend_agent.py`, `MEMBERS`) | Anteil der Ja-Stimmen aus SMA 50, 100, 150, 200; EMA 20/100, 50/200; Donchian 50/25, 100/50 (Tagesschluss) |
| Schwankung (`agents/volatility_agent.py`) | Faktor min(1; 0,5 ÷ Jahresschwankung der letzten 20 Tage) |
| Bremse (`agents/brake_agents.py`) | Shock: ×0,5 für 5 Tage nach −10 % an einem Tag oder −15 % in 3 Tagen |
| Risiko (`agents/risk_agent.py`, `config.py`) | Höchstanteil 0,5, Band 0,05, Kauf- und Verkaufsschritt je 0,05, Tagesverlustgrenze 2 %, Notbremse 30 % (dauerhaft bis zur manuellen Freigabe), Mindestorder 5 |
| Ausführung | Entscheidung aus Kerzen bis zum Vortag, Order zur Tageseröffnung, nur Long (Spot) |
| Kosten | Gebühr 0,25 % und Slippage 0,05 % je Order |

## Prüfergebnis H-003 Stufe A (BTC/USD, 24.04.2012 bis 03.12.2026)

**Status: verworfen – P2-3 nicht bestanden (endgültig).**

| | Strategie A | Buy-and-hold | fester Anteil 23 % |
|---|---|---|---|
| Sharpe | 1,55 | 1,22 | 1,30 |
| Rendite pro Jahr | 31,0 % | 88,3 % | 23,7 % |
| größter Rückgang | 22 % | 85 % | 29 % |

- Nettoerwartung > 0: nachgewiesen (p = 0,0002).
- Besser als ein fester Anteil ohne Timing: **nicht nachgewiesen** (p = 0,067).

Bericht: `forschung/berichte/H-003_stufe_a.md`. Rohdaten: `forschung/ergebnisse/H-003/stufe_a.json`.

## Regeln

- Keine nachträglichen Änderungen an Strategie A, mit denen H-003 doch noch bestehen würde.
- Für H-003 werden keine ETH-, LTC- oder XRP-Daten geladen.
- Strategie A darf in künftigen Prüfplänen als **Vergleich** dienen. Jede Rechnung mit ihr auf neuen Daten zählt dort
  als Versuch.
