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

## 09.12.2026 (tägliche Prüfung)

| Konto | Konto seit Start | BTC | fester 23-%-Anteil | Rückgang vom Hoch | Warnung |
|---|---|---|---|---|---|
| Nachtbetrieb | +3,4 % (310,24) | −12,9 % | −3,0 % | 7,2 % | keine |
| Täglicher Lauf | −2,9 % (291,29) | +9,9 % | +2,3 % | 2,9 % | **5,1 Punkte hinter festem 23-%-Anteil** |

Paper-Lauf 09.12.: Run 48205590381, erfolgreich.

**Befund zur Warnung:** Der tägliche Lauf hat seine Short-Position gegen den steigenden Kurs (39 766 → 43 682) jeden
Tag weiter aufgestockt, von −15 % auf das Maximum von −50 %. Sein Trendsignal steht weiter auf Abwärtstrend, weil
es auf längeren Zeiträumen rechnet und die Erholung noch nicht als Trendwende erkennt. Das ist das erwartete
Verhalten eines Trendfolgers nach einem Umschwung, kein Fehler im Code. Die Notbremse (−30 % vom Hoch) ist weit weg.

**Vorschlag (Entscheidung beim Nutzer, Änderung der Paper-Konfiguration):** keine sofortige Änderung. Vier Tage und
fünf Punkte Abstand sind Rauschen in der Größenordnung einer einzigen BTC-Tagesbewegung; eine Regeländerung jetzt
wäre eine Anpassung an genau diese Tage. Wenn du das Verlustrisiko des Kontos trotzdem senken willst, ist die
kleinste wirksame Änderung, die Obergrenze `LIMIT` in `run_short.py` von 0,5 auf 0,25 zu halbieren (halbiert Gewinne
und Verluste gleichermaßen). Ein Stopp je Trade passt nicht zu dieser täglichen Ziel-Logik.

## 10.12.2026 (tägliche Prüfung)

| Konto | Konto seit Start | BTC | fester 23-%-Anteil | Rückgang vom Hoch | Warnung |
|---|---|---|---|---|---|
| Nachtbetrieb | +1,8 % (305,26) | −9,4 % | −2,2 % | 8,7 % | keine |
| Täglicher Lauf | −4,3 % (287,05) | +13,0 % | +3,0 % | 4,3 % | **7,3 Punkte hinter festem 23-%-Anteil** |

Paper-Lauf 10.12.: Run 48451901334, erfolgreich. Der tägliche Lauf hält weiter −50 % Short (BTC 44 940). Warnung
wie am 09.12., Abstand gewachsen. Nächste Schwelle mit Gewicht: Verlust seit Start ≥ 5 % (jetzt 4,3 %).
Vorschlag unverändert (`LIMIT` 0,5 → 0,25, Entscheidung beim Nutzer).

## 11.12.2026 (tägliche Prüfung)

| Konto | Konto seit Start | BTC | fester 23-%-Anteil | Rückgang vom Hoch | Warnung |
|---|---|---|---|---|---|
| Nachtbetrieb | +1,8 % (305,32) | −12,6 % | −2,9 % | 8,7 % | keine |
| Täglicher Lauf | −3,0 % (291,00) | +9,9 % | +2,3 % | 3,0 % | 5,2 Punkte hinter festem 23-%-Anteil (Vortag 7,3) |

Paper-Lauf 11.12.: Run 48693640152, erfolgreich. Abstand kleiner geworden, weil BTC leicht nachgab (43 688).
Vorschlag unverändert.

## 12.12.2026 (tägliche Prüfung)

| Konto | Konto seit Start | BTC | fester 23-%-Anteil | Rückgang vom Hoch | Warnung |
|---|---|---|---|---|---|
| Nachtbetrieb | +1,8 % (305,32) | −11,5 % | −2,6 % | 8,7 % | keine |
| Täglicher Lauf | −3,3 % (290,09) | +10,5 % | +2,4 % | 3,3 % | 5,7 Punkte hinter festem 23-%-Anteil |

Paper-Lauf 12.12.: Run 48915295309, erfolgreich. Vorschlag unverändert.

## 13.12.2026 (tägliche Prüfung)

| Konto | Konto seit Start | BTC | fester 23-%-Anteil | Rückgang vom Hoch | Warnung |
|---|---|---|---|---|---|
| Nachtbetrieb | +1,8 % (305,32) | −10,4 % | −2,4 % | 8,7 % | keine |
| Täglicher Lauf | −3,8 % (288,60) | +11,6 % | +2,7 % | 3,8 % | 6,4 Punkte hinter festem 23-%-Anteil |

Paper-Lauf 13.12.: Run 49053620640, erfolgreich. Vorschlag unverändert.

## 14.12.2026 (tägliche Prüfung)

| Konto | Konto seit Start | BTC | fester 23-%-Anteil | Rückgang vom Hoch | Warnung |
|---|---|---|---|---|---|
| Nachtbetrieb | +1,8 % (305,32) | −11,0 % | −2,5 % | 8,7 % | keine |
| Täglicher Lauf | −3,3 % (289,89) | +10,6 % | +2,4 % | 3,3 % | 5,8 Punkte hinter festem 23-%-Anteil |

Paper-Lauf 14.12.: Run 49194742885, erfolgreich. Vorschlag unverändert.
