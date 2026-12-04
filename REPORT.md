# Optimierung System v1: Bericht (Walk-Forward)

> Nur Rückprüfung. Kein Handel, kein Echtgeld. `champion.json` ist ein Vorschlag; der Paper-Betrieb wird nie automatisch geändert.

- Status: **läuft**
- Daten: 2021-02-20 08:30:00+00:00 bis 2026-12-04 05:30:00+00:00 (202450 Kerzen, Version 39411ccdfaf56a90)
- Iterationen gesamt: 400, Versuche gesamt (für die Mehrfachtest-Korrektur): 400
- Walk-Forward: 51 Testfenster, Embargo 960 Kerzen, Tresor 2026-09-04 00:00:00+00:00 bis 2026-12-04 05:30:00+00:00 (Blicke: 0 von 3)

## Champion

```json
{"threshold": 0.2, "max_conflict": 0.5, "atr_mult": 2.0, "rr": 3.0, "atr_tf": "1h", "max_hold": 96, "sides": "both", "bias_block": 0.1, "skip_hours": [], "skip_weekend": false, "cooldown": 0, "aw": "A_basis", "tw": "T_basis"}
```
- Status: Startwert = aktuelle Live-Konfiguration (seit Iteration 0)
- Live 1:1 umsetzbar: ja
- Testfenster gesamt: 749 Trades, Summe -82.16%, Profitfaktor 0.52, Max-Drawdown -82.67%, Bewertung -9.559
- Datenmenge (H1): 749 Test-Trades (nötig 60), 50/51 Folds mit >= 5 Trades

| Fold | Test-Trades | Test-Summe | Train-Trades | Train-Summe |
|---|---|---|---|---|
| 1 | 19 | +0.25% | 92 | -26.15% |
| 2 | 14 | -4.58% | 101 | -14.62% |
| 3 | 9 | -0.74% | 100 | -14.51% |
| 4 | 13 | -4.56% | 93 | -13.40% |
| 5 | 8 | -3.91% | 91 | -13.96% |
| 6 | 17 | -3.23% | 87 | -13.69% |
| 7 | 9 | -1.54% | 81 | -14.82% |
| 8 | 18 | +2.46% | 69 | -18.93% |
| 9 | 23 | -5.85% | 65 | -14.85% |
| 10 | 21 | -2.29% | 81 | -14.32% |
| 11 | 15 | -1.67% | 86 | -14.72% |
| 12 | 14 | -2.51% | 96 | -10.39% |
| 13 | 11 | -1.49% | 103 | -14.17% |
| 14 | 21 | -5.08% | 102 | -13.18% |
| 15 | 5 | -0.45% | 112 | -15.25% |
| 16 | 9 | -3.93% | 90 | -15.41% |
| 17 | 11 | -2.85% | 84 | -13.76% |
| 18 | 31 | -2.95% | 68 | -17.07% |
| 19 | 22 | -4.21% | 79 | -15.34% |
| 20 | 10 | -3.78% | 95 | -13.00% |
| 21 | 14 | -3.45% | 87 | -16.37% |
| 22 | 23 | -7.99% | 90 | -16.12% |
| 23 | 17 | -4.94% | 106 | -20.84% |
| 24 | 14 | -7.88% | 115 | -23.26% |
| 25 | 5 | -2.64% | 105 | -30.59% |
| 26 | 23 | -6.66% | 88 | -31.18% |
| 27 | 20 | -1.22% | 91 | -31.85% |
| 28 | 17 | -8.76% | 102 | -29.50% |
| 29 | 10 | -2.45% | 95 | -28.35% |
| 30 | 21 | -0.59% | 94 | -28.29% |
| 31 | 16 | -2.45% | 89 | -23.12% |
| 32 | 14 | -2.71% | 104 | -19.77% |
| 33 | 8 | -4.28% | 98 | -19.40% |
| 34 | 22 | -3.44% | 90 | -20.73% |
| 35 | 12 | -5.04% | 85 | -16.53% |
| 36 | 11 | +1.53% | 91 | -18.50% |
| 37 | 14 | -5.20% | 86 | -18.72% |
| 38 | 7 | -1.88% | 81 | -21.86% |
| 39 | 5 | +0.11% | 76 | -17.39% |
| 40 | 10 | -3.42% | 69 | -17.02% |
| 41 | 17 | -3.48% | 69 | -12.65% |
| 42 | 18 | -6.36% | 53 | -11.97% |
| 43 | 16 | -3.59% | 70 | -12.52% |
| 44 | 10 | -2.22% | 68 | -15.45% |
| 45 | 25 | +0.60% | 74 | -15.68% |
| 46 | 16 | -11.79% | 82 | -20.89% |
| 47 | 13 | -5.87% | 97 | -24.68% |
| 48 | 15 | -5.20% | 106 | -26.38% |
| 49 | 20 | -0.02% | 90 | -27.33% |
| 50 | 12 | -2.86% | 91 | -25.79% |
| 51 | 4 | -1.80% | 94 | -21.31% |

Long/Short (Anteil im System | getrennt gerechnet):

- long: 393 Trades, Erwartung -0.17% | getrennt: 394 Trades, Summe -52.84%
- short: 356 Trades, Erwartung -0.28% | getrennt: 356 Trades, Summe -67.34%

Marktphasen (Testfenster):

- ab/hoch: 77 Trades, Summe -32.05%
- ab/niedrig: 87 Trades, Summe -21.68%
- auf/hoch: 47 Trades, Summe +1.33%
- auf/niedrig: 190 Trades, Summe -54.21%
- seit/hoch: 43 Trades, Summe -18.32%
- seit/niedrig: 305 Trades, Summe -43.92%

## Champion-Wechsel

- keiner

## Wo Versuche scheitern

- H1 Datenmenge: 210
- H2 besser als Champion: 98
- H5 Long/Short getrennt: 92

## Läufe (Laufzeit und Budget)

| Start | Kerzen | Iterationen | s/Iteration | Dauer s | Ende |
|---|---|---|---|---|---|
| 2026-12-04T05:54 | 202450 | - | - | - | läuft/abgebrochen |
| 2026-12-04T06:00 | 202450 | 400 | 6.79 | 2817.9 | Iterationsgrenze 400 erreicht |

## Alle Versuche (auch verworfene)

| # | Änderung | Entscheidung | Status | gescheitert an | Test-Bewertung | Champion |
|---|---|---|---|---|---|---|
| 1 | `{"sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -6.324 | -9.559 |
| 2 | `{"sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -7.777 | -9.559 |
| 3 | `{"atr_mult": 1.0}` | verworfen | verworfen | H2 besser als Champion | -8.302 | -9.559 |
| 4 | `{"atr_mult": 1.5}` | verworfen | verworfen | H2 besser als Champion | -9.244 | -9.559 |
| 5 | `{"atr_mult": 2.5}` | verworfen | verworfen | H2 besser als Champion | -8.609 | -9.559 |
| 6 | `{"atr_mult": 3.0}` | verworfen | verworfen | H2 besser als Champion | -7.862 | -9.559 |
| 7 | `{"atr_mult": 4.0}` | verworfen | verworfen | H2 besser als Champion | -6.985 | -9.559 |
| 8 | `{"rr": 1.5}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -9.000 | -9.559 |
| 9 | `{"rr": 2.0}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -3.880 | -9.559 |
| 10 | `{"rr": 2.5}` | verworfen | verworfen | H5 Long/Short getrennt | -7.619 | -9.559 |
| 11 | `{"rr": 2.5, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.857 | -9.559 |
| 12 | `{"rr": 2.5, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.010 | -9.559 |
| 13 | `{"rr": 3.5}` | verworfen | verworfen | H2 besser als Champion | -8.754 | -9.559 |
| 14 | `{"rr": 4.0}` | verworfen | verworfen | H2 besser als Champion | -9.287 | -9.559 |
| 15 | `{"rr": 5.0}` | verworfen | verworfen | H2 besser als Champion | -8.857 | -9.559 |
| 16 | `{"skip_weekend": true}` | verworfen | verworfen | H5 Long/Short getrennt | -8.550 | -9.559 |
| 17 | `{"skip_weekend": true, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -6.738 | -9.559 |
| 18 | `{"skip_weekend": true, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.469 | -9.559 |
| 19 | `{"skip_hours": [0, 1, 2, 3, 4, 5]}` | verworfen | verworfen | H2 besser als Champion | -10.500 | -9.559 |
| 20 | `{"skip_hours": [22, 23, 0, 1, 2]}` | verworfen | verworfen | H2 besser als Champion | -9.483 | -9.559 |
| 21 | `{"skip_hours": [0, 1, 2, 3, 4, 5, 6, 7]}` | verworfen | verworfen | H2 besser als Champion | -9.487 | -9.559 |
| 22 | `{"bias_block": 0.0}` | verworfen | verworfen | H2 besser als Champion | -9.559 | -9.559 |
| 23 | `{"bias_block": 0.05}` | verworfen | verworfen | H2 besser als Champion | -9.559 | -9.559 |
| 24 | `{"bias_block": 0.2}` | verworfen | verworfen | H2 besser als Champion | -9.559 | -9.559 |
| 25 | `{"bias_block": 0.3}` | verworfen | verworfen | H2 besser als Champion | -9.559 | -9.559 |
| 26 | `{"threshold": 0.1}` | verworfen | verworfen | H2 besser als Champion | -12.723 | -9.559 |
| 27 | `{"threshold": 0.15}` | verworfen | verworfen | H2 besser als Champion | -11.341 | -9.559 |
| 28 | `{"threshold": 0.25}` | verworfen | verworfen | H5 Long/Short getrennt | -6.625 | -9.559 |
| 29 | `{"threshold": 0.25, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.428 | -9.559 |
| 30 | `{"threshold": 0.25, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -3.746 | -9.559 |
| 31 | `{"threshold": 0.3}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.765 | -9.559 |
| 32 | `{"threshold": 0.35}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -4.045 | -9.559 |
| 33 | `{"threshold": 0.4}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -1.219 | -9.559 |
| 34 | `{"threshold": 0.5}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -9.000 | -9.559 |
| 35 | `{"max_conflict": 0.2}` | verworfen | verworfen | H5 Long/Short getrennt | -8.495 | -9.559 |
| 36 | `{"max_conflict": 0.2, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -6.104 | -9.559 |
| 37 | `{"max_conflict": 0.2, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.775 | -9.559 |
| 38 | `{"max_conflict": 0.3}` | verworfen | verworfen | H2 besser als Champion | -9.425 | -9.559 |
| 39 | `{"max_conflict": 0.4}` | verworfen | verworfen | H2 besser als Champion | -9.559 | -9.559 |
| 40 | `{"max_conflict": 0.6}` | verworfen | verworfen | H2 besser als Champion | -9.559 | -9.559 |
| 41 | `{"max_conflict": 0.8}` | verworfen | verworfen | H2 besser als Champion | -9.559 | -9.559 |
| 42 | `{"aw": "A_struktur_stark"}` | verworfen | verworfen | H2 besser als Champion | -10.288 | -9.559 |
| 43 | `{"aw": "A_ohne_zeiten"}` | verworfen | verworfen | H2 besser als Champion | -9.958 | -9.559 |
| 44 | `{"aw": "A_nur_struktur_flow"}` | verworfen | verworfen | H2 besser als Champion | -9.603 | -9.559 |
| 45 | `{"aw": "A_technik_schwach"}` | verworfen | verworfen | H2 besser als Champion | -9.201 | -9.559 |
| 46 | `{"aw": "A_flow_stark"}` | verworfen | verworfen | H5 Long/Short getrennt | -6.645 | -9.559 |
| 47 | `{"aw": "A_flow_stark", "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.072 | -9.559 |
| 48 | `{"aw": "A_flow_stark", "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -3.814 | -9.559 |
| 49 | `{"tw": "T_langsam"}` | verworfen | verworfen | H5 Long/Short getrennt | -7.361 | -9.559 |
| 50 | `{"tw": "T_langsam", "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.132 | -9.559 |
| 51 | `{"tw": "T_langsam", "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.848 | -9.559 |
| 52 | `{"tw": "T_schnell"}` | verworfen | verworfen | H2 besser als Champion | -10.834 | -9.559 |
| 53 | `{"tw": "T_nur_hoch"}` | verworfen | verworfen | H2 besser als Champion | -7.773 | -9.559 |
| 54 | `{"cooldown": 4}` | verworfen | verworfen | H2 besser als Champion | -8.952 | -9.559 |
| 55 | `{"cooldown": 8}` | verworfen | verworfen | H5 Long/Short getrennt | -8.599 | -9.559 |
| 56 | `{"cooldown": 8, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -7.183 | -9.559 |
| 57 | `{"cooldown": 8, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.550 | -9.559 |
| 58 | `{"cooldown": 16}` | verworfen | verworfen | H5 Long/Short getrennt | -9.436 | -9.559 |
| 59 | `{"cooldown": 16, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -7.486 | -9.559 |
| 60 | `{"cooldown": 16, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -6.571 | -9.559 |
| 61 | `{"cooldown": 32}` | verworfen | verworfen | H2 besser als Champion | -8.179 | -9.559 |
| 62 | `{"cooldown": 96}` | verworfen | verworfen | H5 Long/Short getrennt | -5.487 | -9.559 |
| 63 | `{"cooldown": 96, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -4.442 | -9.559 |
| 64 | `{"cooldown": 96, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -4.595 | -9.559 |
| 65 | `{"atr_tf": "4h"}` | verworfen | verworfen | H2 besser als Champion | -8.178 | -9.559 |
| 66 | `{"max_hold": 24}` | verworfen | verworfen | H2 besser als Champion | -14.159 | -9.559 |
| 67 | `{"max_hold": 48}` | verworfen | verworfen | H2 besser als Champion | -11.471 | -9.559 |
| 68 | `{"max_hold": 192}` | verworfen | verworfen | H2 besser als Champion | -7.617 | -9.559 |
| 69 | `{"max_hold": 288}` | verworfen | verworfen | H5 Long/Short getrennt | -7.228 | -9.559 |
| 70 | `{"max_hold": 288, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -6.266 | -9.559 |
| 71 | `{"max_hold": 288, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -4.504 | -9.559 |
| 72 | `{"max_hold": 480}` | verworfen | verworfen | H5 Long/Short getrennt | -6.930 | -9.559 |
| 73 | `{"max_hold": 480, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -6.120 | -9.559 |
| 74 | `{"max_hold": 480, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -3.690 | -9.559 |
| 75 | `{"atr_mult": 1.0, "rr": 2.5}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -4.836 | -9.559 |
| 76 | `{"atr_mult": 1.0, "rr": 3.5}` | verworfen | verworfen | H2 besser als Champion | -11.012 | -9.559 |
| 77 | `{"atr_mult": 1.0, "rr": 4.0}` | verworfen | verworfen | H2 besser als Champion | -11.752 | -9.559 |
| 78 | `{"atr_mult": 1.0, "rr": 5.0}` | verworfen | verworfen | H2 besser als Champion | -11.524 | -9.559 |
| 79 | `{"atr_mult": 1.0, "skip_weekend": true}` | verworfen | verworfen | H5 Long/Short getrennt | -7.354 | -9.559 |
| 80 | `{"atr_mult": 1.0, "skip_weekend": true, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.670 | -9.559 |
| 81 | `{"atr_mult": 1.0, "skip_weekend": true, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -4.752 | -9.559 |
| 82 | `{"atr_mult": 1.0, "skip_hours": [22, 23, 0, 1, 2]}` | verworfen | verworfen | H2 besser als Champion | -8.597 | -9.559 |
| 83 | `{"atr_mult": 1.0, "skip_hours": [0, 1, 2, 3, 4, 5, 6, 7]}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -7.797 | -9.559 |
| 84 | `{"atr_mult": 1.0, "threshold": 0.25}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -7.216 | -9.559 |
| 85 | `{"atr_mult": 1.0, "max_conflict": 0.2}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -6.884 | -9.559 |
| 86 | `{"atr_mult": 1.0, "max_conflict": 0.3}` | verworfen | verworfen | H2 besser als Champion | -8.518 | -9.559 |
| 87 | `{"atr_mult": 1.0, "aw": "A_technik_schwach"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -7.385 | -9.559 |
| 88 | `{"atr_mult": 1.0, "aw": "A_flow_stark"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -6.408 | -9.559 |
| 89 | `{"atr_mult": 1.0, "tw": "T_langsam"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -9.164 | -9.559 |
| 90 | `{"atr_mult": 1.0, "tw": "T_nur_hoch"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -8.807 | -9.559 |
| 91 | `{"atr_mult": 1.0, "cooldown": 4}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -6.922 | -9.559 |
| 92 | `{"atr_mult": 1.0, "cooldown": 8}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -6.949 | -9.559 |
| 93 | `{"atr_mult": 1.0, "cooldown": 16}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.258 | -9.559 |
| 94 | `{"atr_mult": 1.0, "cooldown": 32}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.331 | -9.559 |
| 95 | `{"atr_mult": 1.0, "cooldown": 96}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -4.727 | -9.559 |
| 96 | `{"atr_mult": 1.0, "atr_tf": "4h"}` | verworfen | verworfen | H2 besser als Champion | -9.324 | -9.559 |
| 97 | `{"atr_mult": 1.0, "max_hold": 192}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -7.904 | -9.559 |
| 98 | `{"atr_mult": 1.0, "max_hold": 288}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -6.864 | -9.559 |
| 99 | `{"atr_mult": 1.0, "max_hold": 480}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -6.776 | -9.559 |
| 100 | `{"atr_mult": 1.5, "rr": 2.5}` | verworfen | verworfen | H5 Long/Short getrennt | -7.685 | -9.559 |
| 101 | `{"atr_mult": 1.5, "rr": 2.5, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -6.273 | -9.559 |
| 102 | `{"atr_mult": 1.5, "rr": 2.5, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -4.421 | -9.559 |
| 103 | `{"atr_mult": 1.5, "rr": 3.5}` | verworfen | verworfen | H2 besser als Champion | -9.734 | -9.559 |
| 104 | `{"atr_mult": 1.5, "rr": 4.0}` | verworfen | verworfen | H2 besser als Champion | -9.527 | -9.559 |
| 105 | `{"atr_mult": 1.5, "rr": 5.0}` | verworfen | verworfen | H2 besser als Champion | -9.425 | -9.559 |
| 106 | `{"atr_mult": 1.5, "skip_weekend": true}` | verworfen | verworfen | H5 Long/Short getrennt | -8.078 | -9.559 |
| 107 | `{"atr_mult": 1.5, "skip_weekend": true, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.797 | -9.559 |
| 108 | `{"atr_mult": 1.5, "skip_weekend": true, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.905 | -9.559 |
| 109 | `{"atr_mult": 1.5, "skip_hours": [22, 23, 0, 1, 2]}` | verworfen | verworfen | H5 Long/Short getrennt | -8.604 | -9.559 |
| 110 | `{"atr_mult": 1.5, "skip_hours": [22, 23, 0, 1, 2], "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.473 | -9.559 |
| 111 | `{"atr_mult": 1.5, "skip_hours": [22, 23, 0, 1, 2], "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -7.880 | -9.559 |
| 112 | `{"atr_mult": 1.5, "skip_hours": [0, 1, 2, 3, 4, 5, 6, 7]}` | verworfen | verworfen | H5 Long/Short getrennt | -8.766 | -9.559 |
| 113 | `{"atr_mult": 1.5, "skip_hours": [0, 1, 2, 3, 4, 5, 6, 7], "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.926 | -9.559 |
| 114 | `{"atr_mult": 1.5, "skip_hours": [0, 1, 2, 3, 4, 5, 6, 7], "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -6.946 | -9.559 |
| 115 | `{"atr_mult": 1.5, "threshold": 0.25}` | verworfen | verworfen | H5 Long/Short getrennt | -7.100 | -9.559 |
| 116 | `{"atr_mult": 1.5, "threshold": 0.25, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.153 | -9.559 |
| 117 | `{"atr_mult": 1.5, "threshold": 0.25, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -4.249 | -9.559 |
| 118 | `{"atr_mult": 1.5, "max_conflict": 0.2}` | verworfen | verworfen | H5 Long/Short getrennt | -7.921 | -9.559 |
| 119 | `{"atr_mult": 1.5, "max_conflict": 0.2, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.120 | -9.559 |
| 120 | `{"atr_mult": 1.5, "max_conflict": 0.2, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.928 | -9.559 |
| 121 | `{"atr_mult": 1.5, "max_conflict": 0.3}` | verworfen | verworfen | H2 besser als Champion | -8.717 | -9.559 |
| 122 | `{"atr_mult": 1.5, "aw": "A_technik_schwach"}` | verworfen | verworfen | H5 Long/Short getrennt | -8.487 | -9.559 |
| 123 | `{"atr_mult": 1.5, "aw": "A_technik_schwach", "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.804 | -9.559 |
| 124 | `{"atr_mult": 1.5, "aw": "A_technik_schwach", "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -6.701 | -9.559 |
| 125 | `{"atr_mult": 1.5, "aw": "A_flow_stark"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -6.321 | -9.559 |
| 126 | `{"atr_mult": 1.5, "tw": "T_langsam"}` | verworfen | verworfen | H5 Long/Short getrennt | -8.307 | -9.559 |
| 127 | `{"atr_mult": 1.5, "tw": "T_langsam", "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.418 | -9.559 |
| 128 | `{"atr_mult": 1.5, "tw": "T_langsam", "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -6.838 | -9.559 |
| 129 | `{"atr_mult": 1.5, "tw": "T_nur_hoch"}` | verworfen | verworfen | H5 Long/Short getrennt | -9.301 | -9.559 |
| 130 | `{"atr_mult": 1.5, "tw": "T_nur_hoch", "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -6.885 | -9.559 |
| 131 | `{"atr_mult": 1.5, "tw": "T_nur_hoch", "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -7.053 | -9.559 |
| 132 | `{"atr_mult": 1.5, "cooldown": 4}` | verworfen | verworfen | H5 Long/Short getrennt | -8.796 | -9.559 |
| 133 | `{"atr_mult": 1.5, "cooldown": 4, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -6.730 | -9.559 |
| 134 | `{"atr_mult": 1.5, "cooldown": 4, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -6.117 | -9.559 |
| 135 | `{"atr_mult": 1.5, "cooldown": 8}` | verworfen | verworfen | H5 Long/Short getrennt | -8.167 | -9.559 |
| 136 | `{"atr_mult": 1.5, "cooldown": 8, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.894 | -9.559 |
| 137 | `{"atr_mult": 1.5, "cooldown": 8, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -6.162 | -9.559 |
| 138 | `{"atr_mult": 1.5, "cooldown": 16}` | verworfen | verworfen | H5 Long/Short getrennt | -8.514 | -9.559 |
| 139 | `{"atr_mult": 1.5, "cooldown": 16, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.206 | -9.559 |
| 140 | `{"atr_mult": 1.5, "cooldown": 16, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -7.422 | -9.559 |
| 141 | `{"atr_mult": 1.5, "cooldown": 32}` | verworfen | verworfen | H5 Long/Short getrennt | -8.530 | -9.559 |
| 142 | `{"atr_mult": 1.5, "cooldown": 32, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -6.486 | -9.559 |
| 143 | `{"atr_mult": 1.5, "cooldown": 32, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.695 | -9.559 |
| 144 | `{"atr_mult": 1.5, "cooldown": 96}` | verworfen | verworfen | H5 Long/Short getrennt | -7.450 | -9.559 |
| 145 | `{"atr_mult": 1.5, "cooldown": 96, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -4.509 | -9.559 |
| 146 | `{"atr_mult": 1.5, "cooldown": 96, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -6.286 | -9.559 |
| 147 | `{"atr_mult": 1.5, "atr_tf": "4h"}` | verworfen | verworfen | H2 besser als Champion | -8.982 | -9.559 |
| 148 | `{"atr_mult": 1.5, "max_hold": 192}` | verworfen | verworfen | H5 Long/Short getrennt | -8.339 | -9.559 |
| 149 | `{"atr_mult": 1.5, "max_hold": 192, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -6.712 | -9.559 |
| 150 | `{"atr_mult": 1.5, "max_hold": 192, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.295 | -9.559 |
| 151 | `{"atr_mult": 1.5, "max_hold": 288}` | verworfen | verworfen | H5 Long/Short getrennt | -8.021 | -9.559 |
| 152 | `{"atr_mult": 1.5, "max_hold": 288, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -6.608 | -9.559 |
| 153 | `{"atr_mult": 1.5, "max_hold": 288, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -4.640 | -9.559 |
| 154 | `{"atr_mult": 1.5, "max_hold": 480}` | verworfen | verworfen | H5 Long/Short getrennt | -7.437 | -9.559 |
| 155 | `{"atr_mult": 1.5, "max_hold": 480, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -6.103 | -9.559 |
| 156 | `{"atr_mult": 1.5, "max_hold": 480, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -3.854 | -9.559 |
| 157 | `{"atr_mult": 2.5, "rr": 2.5}` | verworfen | verworfen | H2 besser als Champion | -9.246 | -9.559 |
| 158 | `{"atr_mult": 2.5, "rr": 3.5}` | verworfen | verworfen | H2 besser als Champion | -8.439 | -9.559 |
| 159 | `{"atr_mult": 2.5, "rr": 4.0}` | verworfen | verworfen | H2 besser als Champion | -8.548 | -9.559 |
| 160 | `{"atr_mult": 2.5, "rr": 5.0}` | verworfen | verworfen | H2 besser als Champion | -8.450 | -9.559 |
| 161 | `{"atr_mult": 2.5, "skip_weekend": true}` | verworfen | verworfen | H5 Long/Short getrennt | -7.601 | -9.559 |
| 162 | `{"atr_mult": 2.5, "skip_weekend": true, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -6.073 | -9.559 |
| 163 | `{"atr_mult": 2.5, "skip_weekend": true, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.002 | -9.559 |
| 164 | `{"atr_mult": 2.5, "skip_hours": [22, 23, 0, 1, 2]}` | verworfen | verworfen | H2 besser als Champion | -8.597 | -9.559 |
| 165 | `{"atr_mult": 2.5, "skip_hours": [0, 1, 2, 3, 4, 5, 6, 7]}` | verworfen | verworfen | H2 besser als Champion | -7.972 | -9.559 |
| 166 | `{"atr_mult": 2.5, "threshold": 0.25}` | verworfen | verworfen | H5 Long/Short getrennt | -6.169 | -9.559 |
| 167 | `{"atr_mult": 2.5, "threshold": 0.25, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.288 | -9.559 |
| 168 | `{"atr_mult": 2.5, "threshold": 0.25, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -3.071 | -9.559 |
| 169 | `{"atr_mult": 2.5, "max_conflict": 0.2}` | verworfen | verworfen | H2 besser als Champion | -8.565 | -9.559 |
| 170 | `{"atr_mult": 2.5, "max_conflict": 0.3}` | verworfen | verworfen | H2 besser als Champion | -8.290 | -9.559 |
| 171 | `{"atr_mult": 2.5, "aw": "A_technik_schwach"}` | verworfen | verworfen | H5 Long/Short getrennt | -8.131 | -9.559 |
| 172 | `{"atr_mult": 2.5, "aw": "A_technik_schwach", "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -6.189 | -9.559 |
| 173 | `{"atr_mult": 2.5, "aw": "A_technik_schwach", "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -6.114 | -9.559 |
| 174 | `{"atr_mult": 2.5, "aw": "A_flow_stark"}` | verworfen | verworfen | H5 Long/Short getrennt | -6.771 | -9.559 |
| 175 | `{"atr_mult": 2.5, "aw": "A_flow_stark", "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.012 | -9.559 |
| 176 | `{"atr_mult": 2.5, "aw": "A_flow_stark", "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -3.805 | -9.559 |
| 177 | `{"atr_mult": 2.5, "tw": "T_langsam"}` | verworfen | verworfen | H2 besser als Champion | -7.317 | -9.559 |
| 178 | `{"atr_mult": 2.5, "tw": "T_nur_hoch"}` | verworfen | verworfen | H2 besser als Champion | -7.756 | -9.559 |
| 179 | `{"atr_mult": 2.5, "cooldown": 4}` | verworfen | verworfen | H2 besser als Champion | -9.092 | -9.559 |
| 180 | `{"atr_mult": 2.5, "cooldown": 8}` | verworfen | verworfen | H2 besser als Champion | -8.089 | -9.559 |
| 181 | `{"atr_mult": 2.5, "cooldown": 16}` | verworfen | verworfen | H2 besser als Champion | -8.418 | -9.559 |
| 182 | `{"atr_mult": 2.5, "cooldown": 32}` | verworfen | verworfen | H2 besser als Champion | -9.018 | -9.559 |
| 183 | `{"atr_mult": 2.5, "cooldown": 96}` | verworfen | verworfen | H5 Long/Short getrennt | -6.810 | -9.559 |
| 184 | `{"atr_mult": 2.5, "cooldown": 96, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.572 | -9.559 |
| 185 | `{"atr_mult": 2.5, "cooldown": 96, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.653 | -9.559 |
| 186 | `{"atr_mult": 2.5, "atr_tf": "4h"}` | verworfen | verworfen | H2 besser als Champion | -7.171 | -9.559 |
| 187 | `{"atr_mult": 2.5, "max_hold": 192}` | verworfen | verworfen | H5 Long/Short getrennt | -6.675 | -9.559 |
| 188 | `{"atr_mult": 2.5, "max_hold": 192, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.950 | -9.559 |
| 189 | `{"atr_mult": 2.5, "max_hold": 192, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -4.243 | -9.559 |
| 190 | `{"atr_mult": 2.5, "max_hold": 288}` | verworfen | verworfen | H5 Long/Short getrennt | -6.634 | -9.559 |
| 191 | `{"atr_mult": 2.5, "max_hold": 288, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -6.094 | -9.559 |
| 192 | `{"atr_mult": 2.5, "max_hold": 288, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -3.516 | -9.559 |
| 193 | `{"atr_mult": 2.5, "max_hold": 480}` | verworfen | verworfen | H5 Long/Short getrennt | -5.231 | -9.559 |
| 194 | `{"atr_mult": 2.5, "max_hold": 480, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.197 | -9.559 |
| 195 | `{"atr_mult": 2.5, "max_hold": 480, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -2.465 | -9.559 |
| 196 | `{"atr_mult": 3.0, "rr": 2.5}` | verworfen | verworfen | H2 besser als Champion | -8.138 | -9.559 |
| 197 | `{"atr_mult": 3.0, "rr": 3.5}` | verworfen | verworfen | H2 besser als Champion | -7.814 | -9.559 |
| 198 | `{"atr_mult": 3.0, "rr": 4.0}` | verworfen | verworfen | H2 besser als Champion | -7.357 | -9.559 |
| 199 | `{"atr_mult": 3.0, "rr": 5.0}` | verworfen | verworfen | H2 besser als Champion | -7.898 | -9.559 |
| 200 | `{"atr_mult": 3.0, "skip_weekend": true}` | verworfen | verworfen | H5 Long/Short getrennt | -6.672 | -9.559 |
| 201 | `{"atr_mult": 3.0, "skip_weekend": true, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.141 | -9.559 |
| 202 | `{"atr_mult": 3.0, "skip_weekend": true, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -4.445 | -9.559 |
| 203 | `{"atr_mult": 3.0, "skip_hours": [22, 23, 0, 1, 2]}` | verworfen | verworfen | H2 besser als Champion | -7.995 | -9.559 |
| 204 | `{"atr_mult": 3.0, "skip_hours": [0, 1, 2, 3, 4, 5, 6, 7]}` | verworfen | verworfen | H5 Long/Short getrennt | -8.073 | -9.559 |
| 205 | `{"atr_mult": 3.0, "skip_hours": [0, 1, 2, 3, 4, 5, 6, 7], "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.778 | -9.559 |
| 206 | `{"atr_mult": 3.0, "skip_hours": [0, 1, 2, 3, 4, 5, 6, 7], "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.816 | -9.559 |
| 207 | `{"atr_mult": 3.0, "threshold": 0.25}` | verworfen | verworfen | H5 Long/Short getrennt | -5.596 | -9.559 |
| 208 | `{"atr_mult": 3.0, "threshold": 0.25, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -4.460 | -9.559 |
| 209 | `{"atr_mult": 3.0, "threshold": 0.25, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -3.078 | -9.559 |
| 210 | `{"atr_mult": 3.0, "max_conflict": 0.2}` | verworfen | verworfen | H2 besser als Champion | -7.931 | -9.559 |
| 211 | `{"atr_mult": 3.0, "max_conflict": 0.3}` | verworfen | verworfen | H2 besser als Champion | -8.167 | -9.559 |
| 212 | `{"atr_mult": 3.0, "aw": "A_technik_schwach"}` | verworfen | verworfen | H2 besser als Champion | -7.478 | -9.559 |
| 213 | `{"atr_mult": 3.0, "aw": "A_flow_stark"}` | verworfen | verworfen | H5 Long/Short getrennt | -6.349 | -9.559 |
| 214 | `{"atr_mult": 3.0, "aw": "A_flow_stark", "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -3.927 | -9.559 |
| 215 | `{"atr_mult": 3.0, "aw": "A_flow_stark", "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -4.395 | -9.559 |
| 216 | `{"atr_mult": 3.0, "tw": "T_langsam"}` | verworfen | verworfen | H2 besser als Champion | -7.613 | -9.559 |
| 217 | `{"atr_mult": 3.0, "tw": "T_nur_hoch"}` | verworfen | verworfen | H5 Long/Short getrennt | -7.065 | -9.559 |
| 218 | `{"atr_mult": 3.0, "tw": "T_nur_hoch", "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -4.600 | -9.559 |
| 219 | `{"atr_mult": 3.0, "tw": "T_nur_hoch", "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.321 | -9.559 |
| 220 | `{"atr_mult": 3.0, "cooldown": 4}` | verworfen | verworfen | H2 besser als Champion | -7.190 | -9.559 |
| 221 | `{"atr_mult": 3.0, "cooldown": 8}` | verworfen | verworfen | H2 besser als Champion | -6.875 | -9.559 |
| 222 | `{"atr_mult": 3.0, "cooldown": 16}` | verworfen | verworfen | H2 besser als Champion | -8.063 | -9.559 |
| 223 | `{"atr_mult": 3.0, "cooldown": 32}` | verworfen | verworfen | H2 besser als Champion | -8.640 | -9.559 |
| 224 | `{"atr_mult": 3.0, "cooldown": 96}` | verworfen | verworfen | H5 Long/Short getrennt | -7.672 | -9.559 |
| 225 | `{"atr_mult": 3.0, "cooldown": 96, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.523 | -9.559 |
| 226 | `{"atr_mult": 3.0, "cooldown": 96, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -6.854 | -9.559 |
| 227 | `{"atr_mult": 3.0, "atr_tf": "4h"}` | verworfen | verworfen | H2 besser als Champion | -7.984 | -9.559 |
| 228 | `{"atr_mult": 3.0, "max_hold": 192}` | verworfen | verworfen | H5 Long/Short getrennt | -6.020 | -9.559 |
| 229 | `{"atr_mult": 3.0, "max_hold": 192, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.033 | -9.559 |
| 230 | `{"atr_mult": 3.0, "max_hold": 192, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -4.129 | -9.559 |
| 231 | `{"atr_mult": 3.0, "max_hold": 288}` | verworfen | verworfen | H5 Long/Short getrennt | -5.534 | -9.559 |
| 232 | `{"atr_mult": 3.0, "max_hold": 288, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -4.971 | -9.559 |
| 233 | `{"atr_mult": 3.0, "max_hold": 288, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -3.341 | -9.559 |
| 234 | `{"atr_mult": 3.0, "max_hold": 480}` | verworfen | verworfen | H5 Long/Short getrennt | -4.534 | -9.559 |
| 235 | `{"atr_mult": 3.0, "max_hold": 480, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -4.453 | -9.559 |
| 236 | `{"atr_mult": 3.0, "max_hold": 480, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -2.822 | -9.559 |
| 237 | `{"atr_mult": 4.0, "rr": 2.5}` | verworfen | verworfen | H2 besser als Champion | -7.176 | -9.559 |
| 238 | `{"atr_mult": 4.0, "rr": 3.5}` | verworfen | verworfen | H2 besser als Champion | -7.806 | -9.559 |
| 239 | `{"atr_mult": 4.0, "rr": 4.0}` | verworfen | verworfen | H2 besser als Champion | -7.850 | -9.559 |
| 240 | `{"atr_mult": 4.0, "rr": 5.0}` | verworfen | verworfen | H2 besser als Champion | -7.717 | -9.559 |
| 241 | `{"atr_mult": 4.0, "skip_weekend": true}` | verworfen | verworfen | H5 Long/Short getrennt | -6.803 | -9.559 |
| 242 | `{"atr_mult": 4.0, "skip_weekend": true, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -4.662 | -9.559 |
| 243 | `{"atr_mult": 4.0, "skip_weekend": true, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -4.875 | -9.559 |
| 244 | `{"atr_mult": 4.0, "skip_hours": [22, 23, 0, 1, 2]}` | verworfen | verworfen | H5 Long/Short getrennt | -6.984 | -9.559 |
| 245 | `{"atr_mult": 4.0, "skip_hours": [22, 23, 0, 1, 2], "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -4.898 | -9.559 |
| 246 | `{"atr_mult": 4.0, "skip_hours": [22, 23, 0, 1, 2], "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.067 | -9.559 |
| 247 | `{"atr_mult": 4.0, "skip_hours": [0, 1, 2, 3, 4, 5, 6, 7]}` | verworfen | verworfen | H2 besser als Champion | -7.485 | -9.559 |
| 248 | `{"atr_mult": 4.0, "threshold": 0.25}` | verworfen | verworfen | H5 Long/Short getrennt | -4.174 | -9.559 |
| 249 | `{"atr_mult": 4.0, "threshold": 0.25, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -3.772 | -9.559 |
| 250 | `{"atr_mult": 4.0, "threshold": 0.25, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -2.014 | -9.559 |
| 251 | `{"atr_mult": 4.0, "max_conflict": 0.2}` | verworfen | verworfen | H5 Long/Short getrennt | -7.403 | -9.559 |
| 252 | `{"atr_mult": 4.0, "max_conflict": 0.2, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.673 | -9.559 |
| 253 | `{"atr_mult": 4.0, "max_conflict": 0.2, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -4.426 | -9.559 |
| 254 | `{"atr_mult": 4.0, "max_conflict": 0.3}` | verworfen | verworfen | H2 besser als Champion | -7.284 | -9.559 |
| 255 | `{"atr_mult": 4.0, "aw": "A_technik_schwach"}` | verworfen | verworfen | H5 Long/Short getrennt | -6.460 | -9.559 |
| 256 | `{"atr_mult": 4.0, "aw": "A_technik_schwach", "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -4.997 | -9.559 |
| 257 | `{"atr_mult": 4.0, "aw": "A_technik_schwach", "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -4.647 | -9.559 |
| 258 | `{"atr_mult": 4.0, "aw": "A_flow_stark"}` | verworfen | verworfen | H5 Long/Short getrennt | -5.359 | -9.559 |
| 259 | `{"atr_mult": 4.0, "aw": "A_flow_stark", "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -4.283 | -9.559 |
| 260 | `{"atr_mult": 4.0, "aw": "A_flow_stark", "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -3.019 | -9.559 |
| 261 | `{"atr_mult": 4.0, "tw": "T_langsam"}` | verworfen | verworfen | H5 Long/Short getrennt | -6.874 | -9.559 |
| 262 | `{"atr_mult": 4.0, "tw": "T_langsam", "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.101 | -9.559 |
| 263 | `{"atr_mult": 4.0, "tw": "T_langsam", "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -4.195 | -9.559 |
| 264 | `{"atr_mult": 4.0, "tw": "T_nur_hoch"}` | verworfen | verworfen | H5 Long/Short getrennt | -6.582 | -9.559 |
| 265 | `{"atr_mult": 4.0, "tw": "T_nur_hoch", "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -4.184 | -9.559 |
| 266 | `{"atr_mult": 4.0, "tw": "T_nur_hoch", "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -4.644 | -9.559 |
| 267 | `{"atr_mult": 4.0, "cooldown": 4}` | verworfen | verworfen | H5 Long/Short getrennt | -6.950 | -9.559 |
| 268 | `{"atr_mult": 4.0, "cooldown": 4, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.344 | -9.559 |
| 269 | `{"atr_mult": 4.0, "cooldown": 4, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -4.890 | -9.559 |
| 270 | `{"atr_mult": 4.0, "cooldown": 8}` | verworfen | verworfen | H2 besser als Champion | -6.305 | -9.559 |
| 271 | `{"atr_mult": 4.0, "cooldown": 16}` | verworfen | verworfen | H2 besser als Champion | -7.936 | -9.559 |
| 272 | `{"atr_mult": 4.0, "cooldown": 32}` | verworfen | verworfen | H2 besser als Champion | -8.352 | -9.559 |
| 273 | `{"atr_mult": 4.0, "cooldown": 96}` | verworfen | verworfen | H5 Long/Short getrennt | -7.112 | -9.559 |
| 274 | `{"atr_mult": 4.0, "cooldown": 96, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.558 | -9.559 |
| 275 | `{"atr_mult": 4.0, "cooldown": 96, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.366 | -9.559 |
| 276 | `{"atr_mult": 4.0, "atr_tf": "4h"}` | verworfen | verworfen | H5 Long/Short getrennt | -5.277 | -9.559 |
| 277 | `{"atr_mult": 4.0, "atr_tf": "4h", "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -2.704 | -9.559 |
| 278 | `{"atr_mult": 4.0, "atr_tf": "4h", "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -4.256 | -9.559 |
| 279 | `{"atr_mult": 4.0, "max_hold": 192}` | verworfen | verworfen | H2 besser als Champion | -6.087 | -9.559 |
| 280 | `{"atr_mult": 4.0, "max_hold": 288}` | verworfen | verworfen | H5 Long/Short getrennt | -4.234 | -9.559 |
| 281 | `{"atr_mult": 4.0, "max_hold": 288, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -4.267 | -9.559 |
| 282 | `{"atr_mult": 4.0, "max_hold": 288, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -2.046 | -9.559 |
| 283 | `{"atr_mult": 4.0, "max_hold": 480}` | verworfen | verworfen | H5 Long/Short getrennt | -2.040 | -9.559 |
| 284 | `{"atr_mult": 4.0, "max_hold": 480, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -2.612 | -9.559 |
| 285 | `{"atr_mult": 4.0, "max_hold": 480, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -2.013 | -9.559 |
| 286 | `{"rr": 2.5, "skip_weekend": true}` | verworfen | verworfen | H5 Long/Short getrennt | -6.767 | -9.559 |
| 287 | `{"rr": 2.5, "skip_weekend": true, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.303 | -9.559 |
| 288 | `{"rr": 2.5, "skip_weekend": true, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -4.029 | -9.559 |
| 289 | `{"rr": 2.5, "skip_hours": [22, 23, 0, 1, 2]}` | verworfen | verworfen | H5 Long/Short getrennt | -7.718 | -9.559 |
| 290 | `{"rr": 2.5, "skip_hours": [22, 23, 0, 1, 2], "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.935 | -9.559 |
| 291 | `{"rr": 2.5, "skip_hours": [22, 23, 0, 1, 2], "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.210 | -9.559 |
| 292 | `{"rr": 2.5, "skip_hours": [0, 1, 2, 3, 4, 5, 6, 7]}` | verworfen | verworfen | H5 Long/Short getrennt | -8.109 | -9.559 |
| 293 | `{"rr": 2.5, "skip_hours": [0, 1, 2, 3, 4, 5, 6, 7], "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -6.601 | -9.559 |
| 294 | `{"rr": 2.5, "skip_hours": [0, 1, 2, 3, 4, 5, 6, 7], "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -4.637 | -9.559 |
| 295 | `{"rr": 2.5, "threshold": 0.25}` | verworfen | verworfen | H5 Long/Short getrennt | -6.350 | -9.559 |
| 296 | `{"rr": 2.5, "threshold": 0.25, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -4.953 | -9.559 |
| 297 | `{"rr": 2.5, "threshold": 0.25, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -3.110 | -9.559 |
| 298 | `{"rr": 2.5, "max_conflict": 0.2}` | verworfen | verworfen | H5 Long/Short getrennt | -7.448 | -9.559 |
| 299 | `{"rr": 2.5, "max_conflict": 0.2, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.262 | -9.559 |
| 300 | `{"rr": 2.5, "max_conflict": 0.2, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -4.677 | -9.559 |
| 301 | `{"rr": 2.5, "max_conflict": 0.3}` | verworfen | verworfen | H5 Long/Short getrennt | -7.503 | -9.559 |
| 302 | `{"rr": 2.5, "max_conflict": 0.3, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.642 | -9.559 |
| 303 | `{"rr": 2.5, "max_conflict": 0.3, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -4.981 | -9.559 |
| 304 | `{"rr": 2.5, "aw": "A_technik_schwach"}` | verworfen | verworfen | H5 Long/Short getrennt | -7.946 | -9.559 |
| 305 | `{"rr": 2.5, "aw": "A_technik_schwach", "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.132 | -9.559 |
| 306 | `{"rr": 2.5, "aw": "A_technik_schwach", "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.579 | -9.559 |
| 307 | `{"rr": 2.5, "aw": "A_flow_stark"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -6.086 | -9.559 |
| 308 | `{"rr": 2.5, "tw": "T_langsam"}` | verworfen | verworfen | H5 Long/Short getrennt | -7.344 | -9.559 |
| 309 | `{"rr": 2.5, "tw": "T_langsam", "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.083 | -9.559 |
| 310 | `{"rr": 2.5, "tw": "T_langsam", "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.241 | -9.559 |
| 311 | `{"rr": 2.5, "tw": "T_nur_hoch"}` | verworfen | verworfen | H5 Long/Short getrennt | -7.630 | -9.559 |
| 312 | `{"rr": 2.5, "tw": "T_nur_hoch", "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.283 | -9.559 |
| 313 | `{"rr": 2.5, "tw": "T_nur_hoch", "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.945 | -9.559 |
| 314 | `{"rr": 2.5, "cooldown": 4}` | verworfen | verworfen | H5 Long/Short getrennt | -7.490 | -9.559 |
| 315 | `{"rr": 2.5, "cooldown": 4, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -6.336 | -9.559 |
| 316 | `{"rr": 2.5, "cooldown": 4, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -4.102 | -9.559 |
| 317 | `{"rr": 2.5, "cooldown": 8}` | verworfen | verworfen | H5 Long/Short getrennt | -7.515 | -9.559 |
| 318 | `{"rr": 2.5, "cooldown": 8, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.930 | -9.559 |
| 319 | `{"rr": 2.5, "cooldown": 8, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -4.742 | -9.559 |
| 320 | `{"rr": 2.5, "cooldown": 16}` | verworfen | verworfen | H5 Long/Short getrennt | -8.065 | -9.559 |
| 321 | `{"rr": 2.5, "cooldown": 16, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.451 | -9.559 |
| 322 | `{"rr": 2.5, "cooldown": 16, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -6.121 | -9.559 |
| 323 | `{"rr": 2.5, "cooldown": 32}` | verworfen | verworfen | H5 Long/Short getrennt | -7.073 | -9.559 |
| 324 | `{"rr": 2.5, "cooldown": 32, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.568 | -9.559 |
| 325 | `{"rr": 2.5, "cooldown": 32, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -4.254 | -9.559 |
| 326 | `{"rr": 2.5, "cooldown": 96}` | verworfen | verworfen | H5 Long/Short getrennt | -5.237 | -9.559 |
| 327 | `{"rr": 2.5, "cooldown": 96, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -3.377 | -9.559 |
| 328 | `{"rr": 2.5, "cooldown": 96, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -4.009 | -9.559 |
| 329 | `{"rr": 2.5, "atr_tf": "4h"}` | verworfen | verworfen | H2 besser als Champion | -8.337 | -9.559 |
| 330 | `{"rr": 2.5, "max_hold": 192}` | verworfen | verworfen | H5 Long/Short getrennt | -7.075 | -9.559 |
| 331 | `{"rr": 2.5, "max_hold": 192, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.632 | -9.559 |
| 332 | `{"rr": 2.5, "max_hold": 192, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -4.530 | -9.559 |
| 333 | `{"rr": 2.5, "max_hold": 288}` | verworfen | verworfen | H5 Long/Short getrennt | -5.877 | -9.559 |
| 334 | `{"rr": 2.5, "max_hold": 288, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.183 | -9.559 |
| 335 | `{"rr": 2.5, "max_hold": 288, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -2.686 | -9.559 |
| 336 | `{"rr": 2.5, "max_hold": 480}` | verworfen | verworfen | H5 Long/Short getrennt | -5.845 | -9.559 |
| 337 | `{"rr": 2.5, "max_hold": 480, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -4.834 | -9.559 |
| 338 | `{"rr": 2.5, "max_hold": 480, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -2.679 | -9.559 |
| 339 | `{"rr": 3.5, "skip_weekend": true}` | verworfen | verworfen | H5 Long/Short getrennt | -7.501 | -9.559 |
| 340 | `{"rr": 3.5, "skip_weekend": true, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -6.035 | -9.559 |
| 341 | `{"rr": 3.5, "skip_weekend": true, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -4.858 | -9.559 |
| 342 | `{"rr": 3.5, "skip_hours": [22, 23, 0, 1, 2]}` | verworfen | verworfen | H2 besser als Champion | -8.203 | -9.559 |
| 343 | `{"rr": 3.5, "skip_hours": [0, 1, 2, 3, 4, 5, 6, 7]}` | verworfen | verworfen | H5 Long/Short getrennt | -8.634 | -9.559 |
| 344 | `{"rr": 3.5, "skip_hours": [0, 1, 2, 3, 4, 5, 6, 7], "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -6.501 | -9.559 |
| 345 | `{"rr": 3.5, "skip_hours": [0, 1, 2, 3, 4, 5, 6, 7], "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.988 | -9.559 |
| 346 | `{"rr": 3.5, "threshold": 0.25}` | verworfen | verworfen | H5 Long/Short getrennt | -6.218 | -9.559 |
| 347 | `{"rr": 3.5, "threshold": 0.25, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.490 | -9.559 |
| 348 | `{"rr": 3.5, "threshold": 0.25, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -3.053 | -9.559 |
| 349 | `{"rr": 3.5, "max_conflict": 0.2}` | verworfen | verworfen | H2 besser als Champion | -7.897 | -9.559 |
| 350 | `{"rr": 3.5, "max_conflict": 0.3}` | verworfen | verworfen | H2 besser als Champion | -8.339 | -9.559 |
| 351 | `{"rr": 3.5, "aw": "A_technik_schwach"}` | verworfen | verworfen | H2 besser als Champion | -8.758 | -9.559 |
| 352 | `{"rr": 3.5, "aw": "A_flow_stark"}` | verworfen | verworfen | H5 Long/Short getrennt | -6.363 | -9.559 |
| 353 | `{"rr": 3.5, "aw": "A_flow_stark", "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.078 | -9.559 |
| 354 | `{"rr": 3.5, "aw": "A_flow_stark", "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -3.483 | -9.559 |
| 355 | `{"rr": 3.5, "tw": "T_langsam"}` | verworfen | verworfen | H5 Long/Short getrennt | -7.921 | -9.559 |
| 356 | `{"rr": 3.5, "tw": "T_langsam", "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.448 | -9.559 |
| 357 | `{"rr": 3.5, "tw": "T_langsam", "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -6.171 | -9.559 |
| 358 | `{"rr": 3.5, "tw": "T_nur_hoch"}` | verworfen | verworfen | H2 besser als Champion | -8.161 | -9.559 |
| 359 | `{"rr": 3.5, "cooldown": 4}` | verworfen | verworfen | H2 besser als Champion | -8.869 | -9.559 |
| 360 | `{"rr": 3.5, "cooldown": 8}` | verworfen | verworfen | H5 Long/Short getrennt | -8.592 | -9.559 |
| 361 | `{"rr": 3.5, "cooldown": 8, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -7.611 | -9.559 |
| 362 | `{"rr": 3.5, "cooldown": 8, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.400 | -9.559 |
| 363 | `{"rr": 3.5, "cooldown": 16}` | verworfen | verworfen | H5 Long/Short getrennt | -8.556 | -9.559 |
| 364 | `{"rr": 3.5, "cooldown": 16, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -7.037 | -9.559 |
| 365 | `{"rr": 3.5, "cooldown": 16, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.863 | -9.559 |
| 366 | `{"rr": 3.5, "cooldown": 32}` | verworfen | verworfen | H5 Long/Short getrennt | -8.347 | -9.559 |
| 367 | `{"rr": 3.5, "cooldown": 32, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -7.228 | -9.559 |
| 368 | `{"rr": 3.5, "cooldown": 32, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.105 | -9.559 |
| 369 | `{"rr": 3.5, "cooldown": 96}` | verworfen | verworfen | H5 Long/Short getrennt | -5.800 | -9.559 |
| 370 | `{"rr": 3.5, "cooldown": 96, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -4.930 | -9.559 |
| 371 | `{"rr": 3.5, "cooldown": 96, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -4.777 | -9.559 |
| 372 | `{"rr": 3.5, "atr_tf": "4h"}` | verworfen | verworfen | H2 besser als Champion | -8.039 | -9.559 |
| 373 | `{"rr": 3.5, "max_hold": 192}` | verworfen | verworfen | H2 besser als Champion | -7.681 | -9.559 |
| 374 | `{"rr": 3.5, "max_hold": 288}` | verworfen | verworfen | H5 Long/Short getrennt | -6.561 | -9.559 |
| 375 | `{"rr": 3.5, "max_hold": 288, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.191 | -9.559 |
| 376 | `{"rr": 3.5, "max_hold": 288, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -4.805 | -9.559 |
| 377 | `{"rr": 3.5, "max_hold": 480}` | verworfen | verworfen | H5 Long/Short getrennt | -5.445 | -9.559 |
| 378 | `{"rr": 3.5, "max_hold": 480, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -4.595 | -9.559 |
| 379 | `{"rr": 3.5, "max_hold": 480, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -3.339 | -9.559 |
| 380 | `{"rr": 4.0, "skip_weekend": true}` | verworfen | verworfen | H5 Long/Short getrennt | -8.031 | -9.559 |
| 381 | `{"rr": 4.0, "skip_weekend": true, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -6.832 | -9.559 |
| 382 | `{"rr": 4.0, "skip_weekend": true, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -4.738 | -9.559 |
| 383 | `{"rr": 4.0, "skip_hours": [22, 23, 0, 1, 2]}` | verworfen | verworfen | H2 besser als Champion | -9.214 | -9.559 |
| 384 | `{"rr": 4.0, "skip_hours": [0, 1, 2, 3, 4, 5, 6, 7]}` | verworfen | verworfen | H5 Long/Short getrennt | -9.152 | -9.559 |
| 385 | `{"rr": 4.0, "skip_hours": [0, 1, 2, 3, 4, 5, 6, 7], "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -6.708 | -9.559 |
| 386 | `{"rr": 4.0, "skip_hours": [0, 1, 2, 3, 4, 5, 6, 7], "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -6.341 | -9.559 |
| 387 | `{"rr": 4.0, "threshold": 0.25}` | verworfen | verworfen | H5 Long/Short getrennt | -6.462 | -9.559 |
| 388 | `{"rr": 4.0, "threshold": 0.25, "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -6.087 | -9.559 |
| 389 | `{"rr": 4.0, "threshold": 0.25, "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -2.969 | -9.559 |
| 390 | `{"rr": 4.0, "max_conflict": 0.2}` | verworfen | verworfen | H2 besser als Champion | -8.640 | -9.559 |
| 391 | `{"rr": 4.0, "max_conflict": 0.3}` | verworfen | verworfen | H2 besser als Champion | -9.209 | -9.559 |
| 392 | `{"rr": 4.0, "aw": "A_technik_schwach"}` | verworfen | verworfen | H2 besser als Champion | -9.089 | -9.559 |
| 393 | `{"rr": 4.0, "aw": "A_flow_stark"}` | verworfen | verworfen | H5 Long/Short getrennt | -6.746 | -9.559 |
| 394 | `{"rr": 4.0, "aw": "A_flow_stark", "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.248 | -9.559 |
| 395 | `{"rr": 4.0, "aw": "A_flow_stark", "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -3.868 | -9.559 |
| 396 | `{"rr": 4.0, "tw": "T_langsam"}` | verworfen | verworfen | H5 Long/Short getrennt | -7.830 | -9.559 |
| 397 | `{"rr": 4.0, "tw": "T_langsam", "sides": "short"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.530 | -9.559 |
| 398 | `{"rr": 4.0, "tw": "T_langsam", "sides": "long"}` | verworfen | nicht ausreichend bewertbar | H1 Datenmenge | -5.874 | -9.559 |
| 399 | `{"rr": 4.0, "tw": "T_nur_hoch"}` | verworfen | verworfen | H2 besser als Champion | -8.746 | -9.559 |
| 400 | `{"rr": 4.0, "cooldown": 4}` | verworfen | verworfen | H2 besser als Champion | -8.830 | -9.559 |

Details je Versuch (alle Hürden, Folds, Phasen, Long/Short): `iterations.jsonl`.
