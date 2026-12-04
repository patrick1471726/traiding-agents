# H-009, Ergänzung F: Vorab festgelegte Beobachtung von Funding Rates (Fassung 2)

Stand 04.12.2026. **Entwurf zur abschließenden Freigabe**, zusammen mit dem Hauptprüfplan
`forschung/hypothesen/H-009_vorwaertstest.md`. Fassung 1 ist in der Git-Historie erhalten (Commit `c94248a`). Fassung 2
ersetzt sie. Sie ergänzt die von dir verlangten Punkte zu Berechnung, zeitlicher Zuordnung, Statistik und Trennung.

Es wurden keine Funding-Daten geladen, keine Renditen berechnet und kein Code geschrieben. Es wurde nichts aktiviert.

## 0. Verbindliche Grenzen

1. **Erfassung nur ab Beobachtungsbeginn**, frühestens am 05.12.2026, 00:00 UTC. Es gibt keinen historischen Abruf und
   keine Rückfüllung vor diesem Zeitpunkt.
2. Börse, Kontrakt, Datenquelle, Abrechnungsintervall, Erfassungszeitpunkt, Schwellen, Fensterlänge und Testverfahren
   sind hier **abschließend festgelegt**. Sie werden nach Beobachtungsbeginn nicht mehr angepasst.
3. Es gibt **keine Zwischenbetrachtung von Renditen nach Funding-Zuständen**. Vor der Endauswertung werden nur
   Vollständigkeit und Protokoll geprüft.
4. **Kein Wechsel zu einer anderen Börse**, auch nicht bei einem Ausfall der API.
5. **Vor der Aktivierung** läuft nur ein Verbindungstest, ohne Abruf von Funding-Daten. Ist die API nicht erreichbar,
   wird nicht aktiviert.
6. Funding-Daten bleiben **vollständig getrennt** von Paper, Live und Risikokonfiguration. Es gibt keine Orders und keine
   Derivatepositionen.
7. Die Funding-Auswertung ist eine **eigenständige Beobachtungsstudie**. Sie beeinflusst weder das Ergebnis von H-009
   noch eine Entscheidung über Strategie A.

## 1. Geklärte Punkte aus H-010 (unverändert gegenüber Fassung 1)

| Punkt | Ergebnis |
|---|---|
| Start der Binance-BTCUSDT-Historie | Handelsstart **09.09.2019** laut Binance ([Rückblick](https://binance.com/en/blog/421499824684900979/binance-futures-first-year-review-making-a-difference-in-the-derivatives-landscape), [Überblick 2019](https://www.binance.com/en/blog/all/leverage-and-derivatives-overview-of-binance-futures-in-2019-421499824684900356)). Der Zeitstempel der ersten Abrechnung ist nicht belegt. Er ist hier unerheblich, weil keine Historie genutzt wird |
| Funding-Dateien in Binance Vision | nicht offiziell dokumentiert ([README](https://github.com/binance/binance-public-data)). Binance Vision wird **nicht** genutzt |
| BitMEX | Die **gesamte Börse** ist seit 23.09.2026 geschlossen, nicht nur ein Kontrakt ([BitMEX](https://www.bitmex.com/blog/bitmex-closure/), [CoinDesk](https://www.coindesk.com/markets/2026/07/23/bitmex-s-11-year-run-comes-to-an-end-notifies-users-it-is-ending-operations-in-by-sept-23)). Ob die API noch alte Werte liefert, ist nicht belegt |

## 2. Fragestellung

- **F1, die einzige getestete Frage:** Ist die mittlere tägliche BTC-Rendite in Phasen **erhöhten Fundings** niedriger
  als an den übrigen Tagen?
  - Die Richtung ist einseitig festgelegt.
  - Sie folgt aus der Literatur (hoher Carry geht Crashs voraus, [BIS WP 1087](https://www.bis.org/publ/work1087.htm)),
    nicht aus eigenen Daten.
- **F2, nur beschreibend:**
  - Häufigkeit der Zustände „erhöht“, „normal“ und „negativ“
  - Anzahl der Episoden
  - Abdeckung
  - Mittelwert im Zustand „negativ“, ohne Test

Es gibt keine Handelsregel und keine Schattenstrategie.

## 3. Festgelegte Datenquelle

| Merkmal | Festlegung |
|---|---|
| Börse, Kontrakt | Binance Futures USDⓈ-M, **BTCUSDT Perpetual**. Keine andere Börse, kein anderer Kontrakt |
| Quelle | öffentliche REST-API `GET /fapi/v1/fundingRate` mit `symbol=BTCUSDT`, `startTime`, `endTime` ([Doku](https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Get-Funding-Rate-History)). Zusätzlich zu jedem Abruf die aktuelle Parameterliste `GET /fapi/v1/fundingInfo`, nur als Metadaten zum Intervall (Abschnitt 4.2) |
| Abrechnungsintervall | Standard 8 h, um 00:00, 08:00 und 16:00 UTC ([Binance FAQ](https://www.binance.com/en/support/faq/360033525031)). Abweichungen werden nach Abschnitt 4.2 erkannt und protokolliert |
| Erfassungszeitpunkt | täglich **01:15 UTC** für den Vortag d. Abfragefenster von max(d 00:00 − 30 min; Beobachtungsbeginn) bis d+1 00:30 UTC |
| Ablage | eigener Branch `daten-funding`, nur Anhängen. Je Abruf die unveränderte JSON-Antwort, Abrufzeit, Workflow-Lauf und SHA-256 |
| Nachholen | nur für Tage innerhalb der Beobachtungsperiode und höchstens 14 Tage später, markiert als „nachgeholt“. Ältere Lücken bleiben Lücken |

## 4. Funding-Berechnung

### 4.1 Einheiten

- Jede Abrechnung i hat einen Zeitstempel `fundingTime` T_i (Millisekunden, UTC) und eine Rate f_i.
- Die Rate ist ein Dezimalbruch **je Abrechnung**: „0.00010000“ bedeutet 0,01 % für dieses Intervall.
- Doppelte Einträge (gleiches T_i aus überlappenden Abfragefenstern) werden einmal gezählt. Bei abweichenden Raten für
  dasselbe T_i gilt der Wert des **ersten** Abrufs; die Abweichung wird protokolliert.
- **Nominalzeit** N_i: T_i, auf die volle Minute gerundet. Damit werden Zeitstempel wie 00:00:00,004 eindeutig
  zugeordnet.

### 4.2 Erwartete Abrechnungen eines Tages und Vollständigkeit

- **Intervall h_d des Tages d:**
  - Führt die Parameterliste (`fundingInfo`) dieses Tages BTCUSDT mit einem Intervall, gilt dieses.
  - Sonst gilt der Standard **8 h**.
  - Was `fundingInfo` genau enthält, ist **ungeprüft**. Es wird beim ersten Erfassungslauf protokolliert. Davon hängt nur
    die Erkennung ab, nicht die Formel.
- **Erwartete Nominalzeiten:** das Raster 00:00 + k·h_d für k = 0 … 24/h_d − 1.
- **Abweichendes Raster:** Bilden die beobachteten Nominalzeiten des Tages ein vollständiges, lückenloses Raster mit
  einem anderen h ∈ {1, 2, 4, 8} h, gilt dieses h als Intervall des Tages. Das wird mit Datum protokolliert.
- **Vollständig** ist ein Tag, wenn jede erwartete Nominalzeit genau einmal vorhanden ist und keine zusätzlichen
  vorkommen. Ein Wechsel des Intervalls mitten am Tag ergibt kein regelmäßiges Raster; der Tag gilt dann als **fehlend**.

### 4.3 Tageswert

**F_d = Σ f_i über alle Abrechnungen mit Nominalzeit im UTC-Tag d**, also im Bereich [d 00:00, d+1 00:00).

- **Warum die Summe vergleichbar ist:**
  - Jede Rate gilt für ihr eigenes Intervall. Binance skaliert den Zinsanteil mit der Intervalllänge: 0,01 % je 8 h,
    0,00125 % je 1 h ([Binance, Formel 2025](https://www.binance.com/en-AE/support/announcement/detail/c00588a7e8504b3eb28d02a2da00530b)).
  - Die Tagessumme ist deshalb die Funding-Zahlung für 24 h Long, unabhängig vom Intervall.
  - Der Basiswert liegt bei jedem Intervall bei 0,03 % je Tag.
- **Fehlende Werte:** Ist der Tag nicht vollständig, ist F_d **fehlend (NaN)**. Er wird **nicht als null** behandelt,
  nicht hochgerechnet und nicht aus Teilwerten gebildet.

### 4.4 Signal

- **S_t = Mittelwert der vorhandenen F_d für d = t−30 … t−1.**
- S_t ist nur definiert, wenn mindestens **27 der 30** Tageswerte vorhanden sind. Fehlende Tage werden ausgelassen, nicht
  durch null ersetzt.
- Ist S_t nicht definiert, hat der Tag keinen Zustand. Er fällt aus dem Test heraus und wird gezählt.

### 4.5 Zustände

Die Schwellen werden aus der Formel abgeleitet, nicht aus Daten. Sie sind absolut und werden nicht nachträglich
angepasst, auch wenn Binance den Basiszins ändert.

| Zustand | Bedingung |
|---|---|
| **erhöht** | S_t > **0,0006** je Tag (0,06 %, doppelter Basiswert) |
| **negativ** | S_t < 0 |
| **normal** | sonst |
| nicht erhöht | normal oder negativ (Vergleichsgruppe für F1) |

## 5. Zeitliche Zuordnung

| Größe | Zeitstempel (UTC) | Zuordnung und Regel |
|---|---|---|
| Abrechnung i | Nominalzeit N_i | gehört zum Tag d = Datum(N_i). Die Abrechnung um 00:00 von Tag d gehört zu d, nicht zu d−1 |
| Tageswert F_d | letzte Abrechnung von d: bei 8 h um 16:00 d, bei 1 h um 23:00 d | F_d ist erst nach Ablauf von Tag d (24:00) als abgeschlossen definiert |
| Erfassung von F_d | Abruf am Tag d+1 um 01:15 | Der Abrufzeitpunkt beeinflusst die Zuordnung nicht. Maßgeblich ist der Datenzeitstempel |
| Signal S_t | verwendet F_{t−30} … F_{t−1} | Daten eines abgeschlossenen Tages d fließen **frühestens in das Signal für Tag d+1** ein. Die jüngste enthaltene Information liegt bei 8 h um 16:00 an Tag t−1, also mindestens 8 h vor der Eröffnung von t, bei 1 h mindestens 1 h davor |
| Rendite r_t | Bitstamp BTC/USD, Eröffnung t (00:00) bis Eröffnung t+1 (00:00) | wird **nach** dem Zeitpunkt gemessen, zu dem S_t vollständig bekannt war. Die Rendite von Tag t geht nie in S_t ein |
| Paarung | (S_t, r_t) | Zustand von Tag t gegen die Rendite von Tag t |

**Test auf Vorgriff:** Mit künstlichen Daten wird geprüft, dass S_t sich nicht ändert, wenn alle Funding- und Kursdaten ab
Tag t verändert werden (Präfix-Invarianz). Der Test wird vor der Aktivierung committet.

## 6. Statistik

### 6.1 Stichprobe

- Alle Tage t vom **30. Tag nach Beobachtungsbeginn** bis **04.12.2029**, an denen S_t definiert ist und r_t vorliegt.
- Die Reihe wird in zeitlicher Reihenfolge ohne die Tage ohne Zustand gebildet.

### 6.2 Prüfgröße und Hypothesen

- **D̂ = Mittel(r_t | erhöht) − Mittel(r_t | nicht erhöht).**
- **Nullhypothese:** D ≥ 0.
- **Alternative:** D < 0.
- **α = 0,05**, einseitig.

### 6.3 Hauptverfahren

**Kreis-Blockbootstrap** der Paare (r_t, Zustand_t) gemeinsam:
- Blocklänge **30 Tage** (= Fensterlänge),
- **10 000** Ziehungen, Startwert 0.

**Warum Block 30:**
- Das 30-Tage-Fenster macht benachbarte Zustände stark abhängig. Zwei Tage teilen bis zu 29 von 30 Fensterwerten.
- Ein Block von mindestens Fensterlänge hält diese Abhängigkeit und die Häufung der Kursschwankungen innerhalb der
  Blöcke zusammen.
- Die Paare werden gemeinsam gezogen. Dadurch bleibt der Zusammenhang zwischen Zustand und Rendite erhalten.

**p-Wert:**
- p = (Anzahl{D*_b − D̂ ≤ D̂} + 1) ÷ (10 000 + 1).
- Das ist die Konvention von `forschung/code/tagesbewertung.mean_test`, gespiegelt für die Richtung „kleiner“.

**Ungültige Ziehungen:**
- Eine Ziehung ohne Tag „erhöht“ oder ohne Tag „nicht erhöht“ ist ungültig und wird neu gezogen.
- Sind mehr als 5 % der Ziehungen ungültig, ist F1 „nicht auswertbar“.

### 6.4 Nur berichtet (entscheidet nicht)

- dieselbe Rechnung mit Block 60,
- 90-%-Intervall von D (Perzentile 5 und 95 der D*),
- **Verschiebungstest:**
  - Die Zustandsreihe wird gegen die Renditen um jeden Versatz k von 60 bis N − 60 Tage zyklisch verschoben.
  - p = Anteil der Versätze mit D_k ≤ D̂.
  - Der Test erhält die Abhängigkeit beider Reihen vollständig.
- Mittelwert im Zustand „negativ“,
- Zeit vor und nach protokollierten Änderungen an Intervall oder Formel, getrennt beschrieben.

### 6.5 Getrennte Phasen

- Ein **Lauf** ist eine ununterbrochene Folge von Tagen im Zustand „erhöht“.
- Zwei Läufe gehören zu **getrennten Episoden**, wenn zwischen ihnen mindestens **30 Tage mit definiertem Zustand und
  nicht erhöht** liegen. Das entspricht der Fensterlänge. Getrennte Episoden beruhen damit auf überschneidungsfreien
  Funding-Fenstern.
- Tage ohne definierten Zustand zählen nicht zu diesen 30 Tagen.
- Liegen weniger als 30 solche Tage dazwischen, bilden beide Läufe samt Zwischenraum **eine** Episode.

### 6.6 Mindestbedingungen

Ist eine der folgenden Bedingungen nicht erfüllt, lautet das Ergebnis „nicht auswertbar“ und es wird kein Test
berichtet:
- mindestens **60 Tage** „erhöht“,
- mindestens **3 getrennte Episoden** „erhöht“,
- mindestens **300 Tage** mit definiertem Zustand,
- mindestens **90 %** der erwarteten Abrechnungen der Beobachtungsperiode erfasst.

### 6.7 Mögliche Ergebnisse und Versuchszählung

- **„Zusammenhang nachgewiesen“** (p < 0,05 und Mindestbedingungen erfüllt), **„nicht nachgewiesen“** oder **„nicht
  auswertbar“**.
- F1 ist **ein** Test in einer eigenen Familie, ohne gemeinsame Korrektur mit H-009. Im Projektregister zählt er als
  1 Versuch auf den künftigen Daten.
- **Ehrliche Erwartung:** Seit 2024/25 liegt Funding meist am Basiswert. „Nicht auswertbar“ ist wahrscheinlich.

## 7. Trennung von H-009 und Strategie A

- **Reihenfolge der Auswertung:**
  1. Der Hauptbericht von H-009 wird vollständig erstellt und committet.
  2. Erst **danach** wird die Funding-Auswertung gerechnet.

  Ihr Ergebnis kann H-009 deshalb nicht beeinflussen.
- **Eigener Bericht:** `forschung/berichte/H-009_funding.md`. Er ist kein Bestandteil des Status von H-009 und keine
  Grundlage für eine Entscheidung über Strategie A.
- **Folge eines Ergebnisses:** Auch bei „nachgewiesen“ wird nichts an Strategie A, Paper oder Live geändert. Eine
  Nutzung von Funding wäre eine **neue Hypothese** mit eigenem Prüfplan, geprüft nur auf Daten nach deren Freigabe.
- **Technische Trennung,** durch Tests abgesichert:
  - Erfassungscode und Auswertung importieren nichts aus `core/`, `agents/` oder `config.py`.
  - Dort, in `paper.yml` und in `nachtbetrieb.yml` kommt „funding“ nicht vor.
  - Die Daten liegen nur auf `daten-funding`.
  - Der Workflow hat Schreibrecht nur auf diesen Branch, keine Börsen-Zugangsdaten und keinen API-Schlüssel.

## 8. Ablauf bis zur Aktivierung

1. **Freigabe** dieser Fassung zusammen mit dem Hauptprüfplan H-009.
2. **Umsetzung,** committet vor jedem Abruf:
   - Erfassung `forschung/code/funding_erfassung.py`
   - Auswertung `forschung/code/h009_funding.py`
   - Tests mit künstlichen Daten
   - Workflow `funding.yml`
3. **Verbindungstest** (ein manueller Lauf):
   - Abgefragt werden **nur** `GET /fapi/v1/ping` und `GET /fapi/v1/time`. Es gibt keinen Funding-Abruf und keine
     Ablage auf `daten-funding`.
   - **Erfolg:** beide liefern HTTP 200, und die Serverzeit weicht weniger als 60 s ab.
   - **Hinweis:** Binance sperrt Zugriffe aus bestimmten Ländern, darunter die USA. Die GitHub-Server stehen
     überwiegend dort. Ein Scheitern ist deshalb möglich (Einschätzung, ungeprüft).
4. **Bei Misserfolg:** keine Aktivierung. Ich berichte dir, und du entscheidest.
   - Eine **vor** der Aktivierung getroffene andere Quellenwahl wäre keine Auswahl nach Ergebnissen, weil keine Daten
     gesehen wurden. Sie bräuchte aber eine neue Freigabe dieser Ergänzung.
5. **Bei Erfolg:** Aktivierung des Zeitplans.
   - **Beobachtungsbeginn** = 00:00 UTC des ersten vollen Tages nach der Aktivierung, frühestens 05.12.2026.
   - **Technische Voraussetzung:** Zeitgesteuerte GitHub-Workflows laufen nur vom Standard-Branch `main`. Dafür müsste
     **eine neue Datei** `.github/workflows/funding.yml` auf `main` liegen. Sie würde den Code von `research/forschung`
     auschecken. Paper-, Live- und Risikodateien auf `main` blieben unberührt.
   - Das ist eine Änderung an `main` und braucht deine ausdrückliche Zustimmung.
   - Ohne sie gibt es keinen verlässlichen Zeitplan, und die Beobachtung findet nicht statt.
6. **Ende:** Der letzte erfasste Tag ist der 04.12.2029. Danach beendet sich die Erfassung selbst.

## 9. Laufende Kontrolle

- **Monatlich** wird nur geprüft und protokolliert:
  - Anzahl der Abrechnungen,
  - fehlende Tage,
  - Intervall- und Formeländerungen (mit Binance-Ankündigung in `aenderungen.md`).
- **Nicht** angesehen werden: S_t gegen Kurse, Renditen nach Zustand, Verteilung der Zustände.
- Fällt BTCUSDT weg oder ist Binance dauerhaft nicht erreichbar, endet die Erfassung. F1 wird nach Abschnitt 6.6
  beurteilt, oft als „nicht auswertbar“. Es gibt keinen Ersatz.

## 10. Eingehaltene Grenzen bei der Erstellung

Keine Funding-, Kurs- oder Historiendaten geladen. Keine Rendite berechnet. Kein Code geschrieben, nichts aktiviert. Live,
Paper und Risiko unverändert.
