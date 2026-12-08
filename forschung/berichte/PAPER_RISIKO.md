# Risikoprüfung der Paper-Konten

Nur Simulation, kein echtes Geld. Nur gelesen, Betrieb unverändert. Werkzeug: `python -m forschung.code.paper_risiko`
(Schwellen vor der ersten Auswertung festgelegt: Rückgang vom Hoch ≥ 10 %, Verlust seit Start ≥ 5 %, ≥ 5 Prozentpunkte
hinter dem festen 23-%-BTC-Anteil). Exit-Code 1 bei mindestens einer Warnung.

## 08.12.2026

| Konto | Zeitraum | Konto | BTC | fester 23-%-Anteil | größter Rückgang | Warnung |
|---|---|---|---|---|---|---|
| Nachtbetrieb (system, Hebel 10, Short) | 03.12. 22:00 – 08.12. 17:00 | **+4,1 %** (300 → 312,32) | −14,2 % | −3,3 % | 7,4 % | keine |
| Täglicher Lauf (short) | 05.12. 10:00 – 08.12. 01:00 | **−2,2 %** (299,87 → 293,32) | +8,3 % | +1,9 % | 2,2 % | keine (4,1 Punkte hinter 23 %) |

**Einordnung**

- Beide Konten können **Long und Short** handeln (Trendsignal entscheidet). Seit dem Start lag das Signal durchgehend auf Abwärtstrend, deshalb bisher nur Short-Positionen. Sie gewinnen, wenn BTC fällt, und verlieren, wenn BTC
  steigt. Der Nachtbetrieb lag im BTC-Rückgang vorn; der tägliche Lauf liegt seit der Gegenbewegung hinten.
- Fünf Tage sagen **nichts** über die Güte aus. Keine der beiden Strategien gehört zu den geprüften Hypothesen; validiert
  ist keine (siehe `UEBERSICHT.md`).
- Hauptrisiko: eine starke BTC-Aufwärtsbewegung. Der Nachtbetrieb begrenzt sie mit Stopps (Hebel 10, kleine Margin,
  bisher ein Stopp mit −4,68 €); der tägliche Lauf hat keinen Stopp je Trade, aber eine Notbremse: Ab 30 % Rückgang vom Höchststand geht er auf 0 % (`run_short.py`, `MAX_DD = 0.30`); seine Position ist auf ±50 % begrenzt.
- Der Rückgang vom Höchststand des Nachtbetriebs laut `state.json` (Hoch 335,21 innerhalb einer Stunde) beträgt 7,4 %
  bis 7,5 %; die Journale erfassen nur stündliche Stände.

**Wichtig:** „Kein Geld verlieren“ kann keine Strategie zusichern. Jede BTC-Position, lang oder kurz, kann verlieren.
Die Prüfung erkennt Verluste früh und meldet sie; eingreifen (Paper-Konfiguration ändern) bleibt deine Entscheidung.
