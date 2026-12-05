# H-012: Datenabruf und Vorfall (05.12.2026)

## Abruf

- **Lauf:** Workflow `daten.yml`, Modus `h012`, Lauf 47507400382 auf Commit ff35eca, erfolgreich.
- **Ablage:** Branch `daten-tag`, Commit 434eab7, Ordner `20261205T1006`.
- **Umfang:**
  - 252 Paare gefunden;
  - 106 nach der Namensregel ausgewählt;
  - 106 Dateien, keine Fehler.

## Vorfall: unbeabsichtigt mitgeladene Paare

Die Namensregel schloss die Basiswerte `btc`, `eth`, `ltc` und `xrp` nur bei **genauer** Übereinstimmung aus. Bitstamp
führt aber auch Paare gegen den Stablecoin RLUSD, deren Kürzel ebenfalls auf `usd` enden. Dadurch wurden geladen:

| Paar | Bedeutung | Daten |
|---|---|---|
| `btcrlusd` | BTC gegen RLUSD | ab 11/2024 |
| `ethrlusd` | ETH gegen RLUSD | ab 11/2024 |
| `xrprlusd` | XRP gegen RLUSD | ab 11/2024 |

**Bewertung:**
- **Keine Kursdaten angesehen, keine Rendite berechnet.** Geprüft wurden nur Paarnamen sowie erstes und letztes Datum
  aus `h012_meta.json`.
- **Nach Plan ohnehin ausgeschlossen:** Die eingefrorene Regel (b) verlangt 250 Kerzen vor dem 01.01.2022. Diese Paare
  beginnen im November 2024 und wären in jeder Auswertung ausgeschlossen. Das gilt ebenso für `sgdusd`, `xsgdusd`,
  `usdgusd` und `susd`.
- **H-009:** Der Abruf lief am 05.12.2026 um 10:06 UTC. `fetch_history_daily` verwirft die laufende Tageskerze. Eine
  abgeschlossene Kerze aus dem Prüfzeitraum (ab 05.12.2026) kann darin also nicht enthalten sein.
- **Reserve ETH/XRP:** Die Reserve (Bitstamp ETH/USD und XRP/USD, Historie ab 2016/2017) ist nicht geladen. Die
  RLUSD-Paare bilden aber für 11/2024–12/2026 nahezu dieselben Kurse ab. Solange niemand sie auswertet, bleibt die
  Reserve unabhängig. **Diese Dateien dürfen nie ausgewertet werden.** `daten-tag` wird nicht überschrieben; die Dateien
  bleiben dort öffentlich liegen.
- **Behoben für künftige Abrufe:** `daten_h012.auswahl` schließt jetzt jeden Basiswert aus, der mit `btc`, `eth`, `ltc`
  oder `xrp` beginnt. Dafür gibt es einen Test.

## Stand der Auswertung

Der eine Lauf von `h012_auswertung` wurde **nicht** gestartet. Die Berechtigungsprüfung der Sitzung hat ihn abgelehnt,
vermutlich weil im Datenordner die oben genannten Paare liegen. Bis zur Entscheidung des Nutzers liegt nur Folgendes vor:
- Plan eingefroren (1c85eae);
- Code getestet (ff35eca);
- Daten geladen (434eab7).

Laut Metadaten erfüllen voraussichtlich 6 Werte den Vorlauf: BCH, XLM, LINK, ZRX, AAVE und BAT. Das ist mehr als das
Minimum von 5. Ob die Regeln zu fehlenden Tagen und zur Schwankung sie einschließen, entscheidet erst der Lauf.
