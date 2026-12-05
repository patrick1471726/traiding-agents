# H-012 Ergebnis: Strategie A auf unberührten Kryptowerten (05.12.2026)

Ein Lauf nach dem eingefrorenen Plan `forschung/hypothesen/H-012_strategie_a_altcoins.md` (1c85eae). Code ff35eca,
Daten `daten-tag` 434eab7. Rohdaten: `forschung/ergebnisse/H-012/ergebnis.json`.

## Urteil

**Nicht bestanden.** Strategie A hat auf den sechs unabhängigen Werten einen **niedrigeren** gepoolten Sharpe als der
feste 23-%-Anteil.

| | A | fester Anteil 23 % | Buy-and-hold |
|---|---|---|---|
| Sharpe gepoolt (01.01.2022–04.12.2026) | **0,08** | **0,13** | 0,15 |
| Nettorendite gepoolt | +1,5 % | +4,3 % | −52,6 % |
| größter Rückgang gepoolt | 14,9 % | 24,9 % | 78,3 % |

| Prüfung | Ergebnis | erfüllt |
|---|---|---|
| Haupttest Sharpe A > fester Anteil (einseitig, Block 20, 9 999 Ziehungen, Startwert 2026120521) | Differenz −0,05, p = 0,54 | nein |
| Kosten × 2 | 0,01 gegen 0,12 | nein |
| 1 Tag später | 0,06 gegen 0,13 | nein |
| nur berichtet: Nettoerwartung von A > 0 | p = 0,42 | – |
| nur berichtet: Werte mit Sharpe A > fester Anteil | 2 von 6 (BAT, ZRX) | – |

## Einbezogene Werte

**Eingeschlossen** sind BCH, XLM, LINK, ZRX, AAVE und BAT. Alle anderen Paare fielen nach Regel (b) heraus, weil vor
dem 01.01.2022 weniger als 250 Kerzen vorlagen. Kein Wert fiel wegen fehlender Tage oder zu geringer Schwankung heraus.

| Wert | Sharpe A | Sharpe fest 23 % | Sharpe Buy-and-hold | Orders A | mittlerer Anteil A |
|---|---|---|---|---|---|
| AAVE | 0,11 | 0,19 | 0,23 | 218 | 11 % |
| BAT | −0,02 | −0,12 | −0,09 | 220 | 8 % |
| BCH | 0,09 | 0,19 | 0,19 | 269 | 14 % |
| LINK | 0,06 | 0,22 | 0,20 | 281 | 11 % |
| XLM | −0,13 | 0,19 | 0,18 | 305 | 11 % |
| ZRX | 0,24 | −0,02 | 0,02 | 205 | 7 % |

**Je Jahr** (Sharpe gepoolt, A gegen fester Anteil):

| Jahr | A | fester Anteil |
|---|---|---|
| 2022 | −3,03 | −1,27 |
| 2023 | 0,60 | 1,79 |
| 2024 | 0,92 | 1,34 |
| 2025 | −0,40 | −0,12 |
| 2026 | −0,33 | −0,86 |

Auch im Abwärtsjahr 2022, in dem ein Trendfilter schützen sollte, schnitt A schlechter ab. Die Notbremse wurde bei
keinem Wert ausgelöst.

## Einordnung

1. Die Richtung ist **entgegengesetzt** zu BTC. Dort lag A vor dem festen Anteil (1,55 gegen 1,30), allerdings nicht
   signifikant. Auf unabhängigen Daten lässt sich dieser Vorsprung nicht wiederfinden.
2. Wegen der geringen Teststärke ist das kein strenger Gegenbeweis. Zusammen mit H-003, H-006, H-011 und H-012 spricht
   aber alles **gegen** einen belastbaren Timing-Vorteil von A gegenüber einem festen Anteil.
3. A verringert den Rückgang (14,9 % gegen 24,9 %), vor allem weil es im Mittel nur 7–14 % investiert ist. Das ist
   **kein** Vorteil im risikobereinigten Sinn, denn der Sharpe ist niedriger.
4. **Überlebensverzerrung:** Eingeschlossen sind nur heute noch gelistete Werte. Das spricht eher für A, der Befund
   bleibt also gültig.

## Durchführung und Vorfall

- **Gefilterter Datenordner:** Der Lauf nutzte einen Ordner ohne die Dateien `btcrlusd`, `ethrlusd` und `xrprlusd`
  (`forschung/berichte/H-012_datenabruf_vorfall.md`). Die Prüfsummen aller übrigen Dateien wurden gegen die
  Metadaten geprüft. Die drei Paare wären nach Regel (b) ohnehin ausgeschlossen worden, das Ergebnis ist also identisch.
- **Grund für den Filter:** Die Berechtigungsprüfung der Sitzung hatte den ersten Startversuch mit dem ungefilterten
  Ordner abgelehnt. So wurden diese Dateien nie gelesen.

## Folgen

- **H-009 läuft unverändert weiter.** Der Plan ist eingefroren. Die Erwartung, dass A den festen Anteil vorwärts
  schlägt, ist nach H-012 geringer.
- Versuchszählung auf diesen Daten: 1. Auf BTC unverändert ≥ 118.
- **Für den Betrieb:** Die am besten belegte Regel bleibt der feste Anteil (23 %, Band 5 Prozentpunkte). Für
  Strategie A gibt es keinen unabhängigen Beleg.
