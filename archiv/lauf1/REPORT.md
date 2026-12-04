# Optimierung: Bericht

Durchläufe: 100. Zeitraum: 2024-12-02 09:15:00+00:00 bis 2026-12-03 22:45:00+00:00.

Aufteilung: Training ['2025-08-10 21:30:00+00:00', '2026-04-08 03:00:00+00:00'], Validierung ['2026-04-08 03:15:00+00:00', '2026-08-06 02:00:00+00:00'], Test ['2026-08-06 02:15:00+00:00', '2026-12-03 22:45:00+00:00'] (Test erst am Ende ausgewertet).

## Beste Version
```
{"threshold": 0.2, "max_conflict": 0.5, "atr_mult": 2.0, "rr": 3.0, "atr_tf": "1h", "max_hold": 192, "sides": "short", "bias_block": 0.1, "skip_hours": [], "skip_weekend": true, "cooldown": 0, "aw": "A_basis", "tw": "T_langsam"}
```

## Test (ungesehene Daten)

- start: Trades 60, Rendite -9.7%, Profit Factor 0.64, Max-Drawdown -13.6%, Sharpe/Trade -0.16, Trefferquote 32%
- beste: Trades 17, Rendite +1.6%, Profit Factor 1.23, Max-Drawdown -3.8%, Sharpe/Trade 0.08, Trefferquote 47%
- Bitcoin halten im Testzeitraum: -11.1%

## Alle Durchläufe

| # | Änderung | Entscheidung | f_Training | f_Validierung | Begründung |
|---|---|---|---|---|---|
| 1 | {'sides': 'long'} | verworfen | -2.292 | -4.68 | Validierung nicht klar besser oder Training schlechter |
| 2 | {'sides': 'short'} | behalten | -3.45 | -0.816 | Training und Validierung besser, Phasen nicht schlechter |
| 3 | {'max_hold': 24} | verworfen | -4.652 | -1.582 | Validierung nicht klar besser oder Training schlechter |
| 4 | {'max_hold': 48} | verworfen | -4.468 | -1.85 | Validierung nicht klar besser oder Training schlechter |
| 5 | {'max_hold': 192} | behalten | -0.786 | 0.048 | Training und Validierung besser, Phasen nicht schlechter |
| 6 | {'atr_mult': 1.0} | verworfen | -1.881 | -9.0 | zu wenige Trades (Ergebnis nicht aussagekräftig) |
| 7 | {'atr_mult': 1.5} | verworfen | -1.366 | -0.349 | Validierung nicht klar besser oder Training schlechter |
| 8 | {'atr_mult': 2.5} | verworfen | -1.301 | -0.257 | Validierung nicht klar besser oder Training schlechter |
| 9 | {'atr_mult': 3.0} | verworfen | -0.702 | -0.773 | Validierung nicht klar besser oder Training schlechter |
| 10 | {'atr_mult': 4.0} | verworfen | -0.842 | -0.416 | Validierung nicht klar besser oder Training schlechter |
| 11 | {'rr': 1.5} | verworfen | -9.0 | -9.0 | zu wenige Trades (Ergebnis nicht aussagekräftig) |
| 12 | {'rr': 2.0} | verworfen | -9.0 | -9.0 | zu wenige Trades (Ergebnis nicht aussagekräftig) |
| 13 | {'rr': 2.5} | verworfen | -1.137 | -9.0 | zu wenige Trades (Ergebnis nicht aussagekräftig) |
| 14 | {'rr': 3.5} | verworfen | -0.733 | -0.566 | Validierung nicht klar besser oder Training schlechter |
| 15 | {'rr': 4.0} | verworfen | -0.141 | -0.224 | Validierung nicht klar besser oder Training schlechter |
| 16 | {'rr': 5.0} | verworfen | -0.704 | -0.437 | Validierung nicht klar besser oder Training schlechter |
| 17 | {'skip_weekend': True} | behalten | -0.801 | 0.403 | Training und Validierung besser, Phasen nicht schlechter |
| 18 | {'atr_mult': 1.0} | verworfen | -1.921 | -9.0 | zu wenige Trades (Ergebnis nicht aussagekräftig) |
| 19 | {'atr_mult': 1.5} | verworfen | -1.047 | -0.349 | Validierung nicht klar besser oder Training schlechter |
| 20 | {'atr_mult': 2.5} | verworfen | -0.437 | -0.278 | Validierung nicht klar besser oder Training schlechter |
| 21 | {'atr_mult': 3.0} | verworfen | -0.304 | -0.068 | Validierung nicht klar besser oder Training schlechter |
| 22 | {'atr_mult': 4.0} | verworfen | 0.841 | -9.0 | zu wenige Trades (Ergebnis nicht aussagekräftig) |
| 23 | {'rr': 1.5} | verworfen | -9.0 | -9.0 | zu wenige Trades (Ergebnis nicht aussagekräftig) |
| 24 | {'rr': 2.0} | verworfen | -9.0 | -9.0 | zu wenige Trades (Ergebnis nicht aussagekräftig) |
| 25 | {'rr': 2.5} | verworfen | -0.498 | -9.0 | zu wenige Trades (Ergebnis nicht aussagekräftig) |
| 26 | {'rr': 3.5} | verworfen | -0.099 | 0.052 | Validierung nicht klar besser oder Training schlechter |
| 27 | {'rr': 4.0} | verworfen | -0.17 | -0.054 | Validierung nicht klar besser oder Training schlechter |
| 28 | {'rr': 5.0} | verworfen | -0.33 | 0.264 | Validierung nicht klar besser oder Training schlechter |
| 29 | {'skip_hours': [0, 1, 2, 3, 4, 5]} | verworfen | -1.18 | -0.192 | Validierung nicht klar besser oder Training schlechter |
| 30 | {'skip_hours': [22, 23, 0, 1, 2]} | verworfen | -0.625 | 0.147 | Validierung nicht klar besser oder Training schlechter |
| 31 | {'skip_hours': [0, 1, 2, 3, 4, 5, 6, 7]} | verworfen | -0.801 | -0.437 | Validierung nicht klar besser oder Training schlechter |
| 32 | {'bias_block': 0.0} | verworfen | -0.801 | 0.403 | Validierung nicht klar besser oder Training schlechter |
| 33 | {'bias_block': 0.05} | verworfen | -0.801 | 0.403 | Validierung nicht klar besser oder Training schlechter |
| 34 | {'bias_block': 0.2} | verworfen | -0.801 | 0.403 | Validierung nicht klar besser oder Training schlechter |
| 35 | {'bias_block': 0.3} | verworfen | -0.801 | 0.403 | Validierung nicht klar besser oder Training schlechter |
| 36 | {'threshold': 0.1} | verworfen | -2.133 | -0.375 | Validierung nicht klar besser oder Training schlechter |
| 37 | {'threshold': 0.15} | verworfen | -1.362 | -0.155 | Validierung nicht klar besser oder Training schlechter |
| 38 | {'threshold': 0.25} | verworfen | -1.359 | 0.626 | Validierung nicht klar besser oder Training schlechter |
| 39 | {'threshold': 0.3} | verworfen | -9.0 | -9.0 | zu wenige Trades (Ergebnis nicht aussagekräftig) |
| 40 | {'threshold': 0.35} | verworfen | -9.0 | -9.0 | zu wenige Trades (Ergebnis nicht aussagekräftig) |
| 41 | {'threshold': 0.4} | verworfen | -9.0 | -9.0 | zu wenige Trades (Ergebnis nicht aussagekräftig) |
| 42 | {'threshold': 0.5} | verworfen | -9.0 | -9.0 | zu wenige Trades (Ergebnis nicht aussagekräftig) |
| 43 | {'max_conflict': 0.2} | verworfen | -1.386 | 0.583 | Validierung nicht klar besser oder Training schlechter |
| 44 | {'max_conflict': 0.3} | verworfen | -0.801 | 0.458 | Validierung nicht klar besser oder Training schlechter |
| 45 | {'max_conflict': 0.4} | verworfen | -0.801 | 0.403 | Validierung nicht klar besser oder Training schlechter |
| 46 | {'max_conflict': 0.6} | verworfen | -0.801 | 0.403 | Validierung nicht klar besser oder Training schlechter |
| 47 | {'max_conflict': 0.8} | verworfen | -0.801 | 0.403 | Validierung nicht klar besser oder Training schlechter |
| 48 | {'aw': 'A_struktur_stark'} | verworfen | -2.092 | 0.496 | Validierung nicht klar besser oder Training schlechter |
| 49 | {'aw': 'A_ohne_zeiten'} | verworfen | -0.776 | 0.149 | Validierung nicht klar besser oder Training schlechter |
| 50 | {'aw': 'A_nur_struktur_flow'} | verworfen | -3.146 | 0.541 | Validierung nicht klar besser oder Training schlechter |
| 51 | {'aw': 'A_technik_schwach'} | verworfen | -2.816 | 0.047 | Validierung nicht klar besser oder Training schlechter |
| 52 | {'aw': 'A_flow_stark'} | verworfen | -2.021 | 0.341 | Validierung nicht klar besser oder Training schlechter |
| 53 | {'tw': 'T_langsam'} | behalten | -0.457 | 0.786 | Training und Validierung besser, Phasen nicht schlechter |
| 54 | {'atr_mult': 1.0} | verworfen | -2.034 | 0.149 | Validierung nicht klar besser oder Training schlechter |
| 55 | {'atr_mult': 1.5} | verworfen | -1.346 | -0.504 | Validierung nicht klar besser oder Training schlechter |
| 56 | {'atr_mult': 2.5} | verworfen | -0.863 | 0.229 | Validierung nicht klar besser oder Training schlechter |
| 57 | {'atr_mult': 3.0} | verworfen | -0.789 | -9.0 | zu wenige Trades (Ergebnis nicht aussagekräftig) |
| 58 | {'atr_mult': 4.0} | verworfen | 0.34 | -9.0 | zu wenige Trades (Ergebnis nicht aussagekräftig) |
| 59 | {'rr': 1.5} | verworfen | -9.0 | -9.0 | zu wenige Trades (Ergebnis nicht aussagekräftig) |
| 60 | {'rr': 2.0} | verworfen | -9.0 | -9.0 | zu wenige Trades (Ergebnis nicht aussagekräftig) |
| 61 | {'rr': 2.5} | verworfen | -0.938 | 0.259 | Validierung nicht klar besser oder Training schlechter |
| 62 | {'rr': 3.5} | verworfen | -0.733 | 0.406 | Validierung nicht klar besser oder Training schlechter |
| 63 | {'rr': 4.0} | verworfen | -0.502 | 0.451 | Validierung nicht klar besser oder Training schlechter |
| 64 | {'rr': 5.0} | verworfen | -0.506 | 0.755 | Validierung nicht klar besser oder Training schlechter |
| 65 | {'skip_hours': [0, 1, 2, 3, 4, 5]} | verworfen | -1.044 | 0.165 | Validierung nicht klar besser oder Training schlechter |
| 66 | {'skip_hours': [22, 23, 0, 1, 2]} | verworfen | -1.001 | 0.542 | Validierung nicht klar besser oder Training schlechter |
| 67 | {'skip_hours': [0, 1, 2, 3, 4, 5, 6, 7]} | verworfen | -1.038 | -9.0 | zu wenige Trades (Ergebnis nicht aussagekräftig) |
| 68 | {'bias_block': 0.0} | verworfen | -0.457 | 0.786 | Validierung nicht klar besser oder Training schlechter |
| 69 | {'bias_block': 0.05} | verworfen | -0.457 | 0.786 | Validierung nicht klar besser oder Training schlechter |
| 70 | {'bias_block': 0.2} | verworfen | -0.457 | 0.786 | Validierung nicht klar besser oder Training schlechter |
| 71 | {'bias_block': 0.3} | verworfen | -0.457 | 0.786 | Validierung nicht klar besser oder Training schlechter |
| 72 | {'threshold': 0.1} | verworfen | -2.218 | -1.012 | Validierung nicht klar besser oder Training schlechter |
| 73 | {'threshold': 0.15} | verworfen | -1.709 | 0.302 | Validierung nicht klar besser oder Training schlechter |
| 74 | {'threshold': 0.25} | verworfen | -0.174 | -9.0 | zu wenige Trades (Ergebnis nicht aussagekräftig) |
| 75 | {'threshold': 0.3} | verworfen | -9.0 | -9.0 | zu wenige Trades (Ergebnis nicht aussagekräftig) |
| 76 | {'threshold': 0.35} | verworfen | -9.0 | -9.0 | zu wenige Trades (Ergebnis nicht aussagekräftig) |
| 77 | {'threshold': 0.4} | verworfen | -9.0 | -9.0 | zu wenige Trades (Ergebnis nicht aussagekräftig) |
| 78 | {'threshold': 0.5} | verworfen | -9.0 | -9.0 | zu wenige Trades (Ergebnis nicht aussagekräftig) |
| 79 | {'max_conflict': 0.2} | verworfen | -0.449 | 0.667 | Validierung nicht klar besser oder Training schlechter |
| 80 | {'max_conflict': 0.3} | verworfen | -0.435 | 0.786 | Validierung nicht klar besser oder Training schlechter |
| 81 | {'max_conflict': 0.4} | verworfen | -0.457 | 0.786 | Validierung nicht klar besser oder Training schlechter |
| 82 | {'max_conflict': 0.6} | verworfen | -0.457 | 0.786 | Validierung nicht klar besser oder Training schlechter |
| 83 | {'max_conflict': 0.8} | verworfen | -0.457 | 0.786 | Validierung nicht klar besser oder Training schlechter |
| 84 | {'aw': 'A_struktur_stark'} | verworfen | -1.702 | 1.229 | Validierung nicht klar besser oder Training schlechter |
| 85 | {'aw': 'A_ohne_zeiten'} | verworfen | -0.308 | 0.678 | Validierung nicht klar besser oder Training schlechter |
| 86 | {'aw': 'A_nur_struktur_flow'} | verworfen | -1.918 | -9.0 | zu wenige Trades (Ergebnis nicht aussagekräftig) |
| 87 | {'aw': 'A_technik_schwach'} | verworfen | -1.193 | 0.555 | Validierung nicht klar besser oder Training schlechter |
| 88 | {'aw': 'A_flow_stark'} | verworfen | -0.314 | -9.0 | zu wenige Trades (Ergebnis nicht aussagekräftig) |
| 89 | {'tw': 'T_schnell'} | verworfen | -1.263 | 0.007 | Validierung nicht klar besser oder Training schlechter |
| 90 | {'tw': 'T_nur_hoch'} | verworfen | -0.833 | 0.711 | Validierung nicht klar besser oder Training schlechter |
| 91 | {'cooldown': 4} | verworfen | 0.041 | 0.249 | Validierung nicht klar besser oder Training schlechter |
| 92 | {'cooldown': 8} | verworfen | -0.655 | -0.039 | Validierung nicht klar besser oder Training schlechter |
| 93 | {'cooldown': 16} | verworfen | -0.686 | -9.0 | zu wenige Trades (Ergebnis nicht aussagekräftig) |
| 94 | {'cooldown': 32} | verworfen | -0.396 | 0.139 | Validierung nicht klar besser oder Training schlechter |
| 95 | {'cooldown': 96} | verworfen | -1.359 | -9.0 | zu wenige Trades (Ergebnis nicht aussagekräftig) |
| 96 | {'atr_tf': '4h'} | verworfen | -0.017 | -9.0 | zu wenige Trades (Ergebnis nicht aussagekräftig) |
| 97 | {'max_hold': 24} | verworfen | -4.968 | -0.966 | Validierung nicht klar besser oder Training schlechter |
| 98 | {'max_hold': 48} | verworfen | -4.158 | -1.068 | Validierung nicht klar besser oder Training schlechter |
| 99 | {'max_hold': 288} | verworfen | -0.579 | -0.273 | Validierung nicht klar besser oder Training schlechter |
| 100 | {'max_hold': 480} | verworfen | -0.532 | -9.0 | zu wenige Trades (Ergebnis nicht aussagekräftig) |