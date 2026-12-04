# H-009, Ergänzung F: Vorab festgelegte Beobachtung von Funding Rates (Fassung 3)

Stand 04.12.2026. **Entwurf zur abschließenden Freigabe**, zusammen mit `H-009_vorwaertstest.md` (Fassung 2). Die
Fassungen 1 und 2 sind in der Git-Historie erhalten (Commits `c94248a` und `a82dc52`). Die Änderungen stehen in
`forschung/berichte/H-009_aenderungsbericht.md`.

Es wurden keine Funding-Daten geladen und keine Renditen berechnet. Es wurde nichts aktiviert, und auf `main` wurde nichts
geändert. Berechnungscode, Erfassungsskript und Workflow liegen als **inaktiver Entwurf** vor, mit Tests auf künstlichen
Daten (`tests/test_funding.py`, 18 Tests).

## 0. Verbindliche Grenzen

1. **Erfassung nur ab Beobachtungsbeginn**, frühestens am 05.12.2026, 00:00 UTC. Kein historischer Abruf, keine
   Rückfüllung.
2. Folgende Festlegungen sind abschließend und werden nach Beobachtungsbeginn nicht geändert:
   - Börse, Kontrakt, Quelle, Intervall und Erfassungszeitpunkt,
   - Berechnung, Schwellen und Fenster,
   - Testverfahren.
3. **Keine Zwischenbetrachtung von Renditen nach Funding-Zuständen.**
4. **Kein Wechsel zu einer anderen Börse**, auch nicht bei einem Ausfall.
5. **Vor der Aktivierung nur ein Verbindungstest** ohne Funding-Abruf. Ist die API nicht erreichbar, wird nicht
   aktiviert.
6. **Vollständig getrennt** von Paper, Live, Risiko und Orderausführung. Keine Orders, keine Derivatepositionen.
7. **Eigenständige Beobachtungsstudie.** Kein Einfluss auf das Ergebnis von H-009 oder auf Entscheidungen über
   Strategie A.

## 1. Geklärte Punkte aus H-010

| Punkt | Ergebnis |
|---|---|
| Start der Binance-BTCUSDT-Historie | Handelsstart **09.09.2019** laut Binance ([Rückblick](https://binance.com/en/blog/421499824684900979/binance-futures-first-year-review-making-a-difference-in-the-derivatives-landscape), [Überblick 2019](https://www.binance.com/en/blog/all/leverage-and-derivatives-overview-of-binance-futures-in-2019-421499824684900356)). Der Zeitpunkt der ersten Abrechnung ist nicht belegt und hier unerheblich |
| Binance-Vision-Funding-Dateien | nicht offiziell dokumentiert ([README](https://github.com/binance/binance-public-data)). Binance Vision wird nicht genutzt |
| BitMEX | gesamte Börse geschlossen seit 23.09.2026 ([BitMEX](https://www.bitmex.com/blog/bitmex-closure/), [CoinDesk](https://www.coindesk.com/markets/2026/07/23/bitmex-s-11-year-run-comes-to-an-end-notifies-users-it-is-ending-operations-in-by-sept-23)) |

## 2. Fragestellung

- **F1, die einzige getestete Frage:** Ist die mittlere tägliche BTC-Rendite in Phasen **erhöhten Fundings**
  niedriger als an den übrigen Tagen?
  - Die Frage ist einseitig gestellt.
  - Die Richtung stammt aus der Literatur ([BIS WP 1087](https://www.bis.org/publ/work1087.htm)).
- **F2, nur beschreibend:** Häufigkeit der Zustände, Episoden, Abdeckung und Mittel im Zustand „negativ“.
- Es gibt keine Handelsregel.

## 3. Datenquelle

| Merkmal | Festlegung |
|---|---|
| Börse, Kontrakt | Binance Futures USDⓈ-M, **BTCUSDT Perpetual**. Keine andere Börse |
| Endpunkte | `GET /fapi/v1/fundingRate` (symbol, startTime, endTime) und `GET /fapi/v1/fundingInfo`, nur als Metadaten zum Intervall. Für den Verbindungstest nur `GET /fapi/v1/ping` und `GET /fapi/v1/time`. Andere Endpunkte lehnt der Code ab |
| Intervall | Standard 8 h, um 00:00, 08:00 und 16:00 UTC ([Binance FAQ](https://www.binance.com/en/support/faq/360033525031)). Abweichungen werden nach 4.2 erkannt |
| Erfassungszeitpunkt | täglich **01:15 UTC** für den Vortag d. Fenster von max(d 00:00 − 30 min; Beobachtungsbeginn 00:00) bis d+1 00:30 |
| Ablage | Branch `daten-funding`, nur Anhängen (Abschnitt 8) |
| Nachholen | nur innerhalb der Beobachtungsperiode, höchstens 14 Tage später, markiert. Ältere Lücken bleiben Lücken |

## 4. Funding-Berechnung (`forschung/code/funding_berechnung.py`)

### 4.1 Einheiten und Zuordnung

- Abrechnung i hat den Zeitstempel T_i (ms, UTC) und die Rate f_i, einen Dezimalbruch **je Abrechnung**.
- **Nominalzeit** N_i = T_i, auf die volle Minute gerundet. Der Tag der Abrechnung ist Datum(N_i).
  - Beispiel: 00:00:00,004 am 02.01. gehört zum 02.01.
- **Doppelte T_i** werden einmal gezählt. Bei abweichender Rate gilt der erste Abruf, und der Tag wird markiert.

### 4.2 Vollständigkeit

- **Intervall h_d:** aus `fundingInfo`, falls BTCUSDT dort geführt wird. Sonst 8 h.
  - Was `fundingInfo` genau enthält, ist **ungeprüft**. Es wird beim ersten Erfassungslauf protokolliert.
- **Vollständig** ist ein Tag, wenn die Nominalzeiten genau das Raster 00:00 + k·h_d bilden.
- Bilden sie ein lückenloses Raster mit einem anderen h ∈ {1, 2, 4, 8}, gilt dieses. Die Abweichung wird protokolliert.
- Alles andere gilt als **fehlend**: fehlende oder zusätzliche Abrechnungen und ein Intervallwechsel mitten am Tag.

### 4.3 Tageswert

**F_d = Σ f_i über die Abrechnungen des UTC-Tages d, nur wenn der Tag vollständig ist. Sonst ist F_d fehlend (NaN).**

- **Vergleichbar über Intervalle:**
  - Binance skaliert den Zinsanteil je Intervall: 0,01 % je 8 h, 0,00125 % je 1 h
    ([Binance 2025](https://www.binance.com/en-AE/support/announcement/detail/c00588a7e8504b3eb28d02a2da00530b)).
  - Die Tagessumme ist deshalb die Funding-Zahlung für 24 h Long. Ihr Basiswert liegt bei jedem Intervall bei 0,0003.
- **Fehlende Tage** werden weder als null gezählt noch hochgerechnet, noch aus Teilwerten gebildet.

### 4.4 Signal: Teilung und Schwelle bei fehlenden Tagen

- **S_t = (Σ der gültigen F_d, d = t−30 … t−1) ÷ (Anzahl der gültigen F_d).**
  - Geteilt wird durch die **Zahl der gültigen Tage**, nicht durch 30.
  - Die Teilung durch 30 würde fehlende Tage stillschweigend als null zählen. Das ist ausgeschlossen.
- **Mindestens 27 gültige Tage.** Sonst ist S_t nicht definiert, und der Tag hat keinen Zustand.
- Tage, die in der Ablage ganz fehlen, gelten wie NaN als fehlend.
- **Schwelle:** Die Schwelle 0,0006 wird **unverändert** auf diesen Mittelwert angewandt. Sie wird bei fehlenden Tagen
  weder anteilig verkleinert noch anders umgerechnet.
  - Begründung: S_t ist ein Mittel je Tag. Eine Mittel-Schwelle je Tag hängt nicht von der Zahl der Tage ab.
- **Zustände:**
  - „erhöht“ bei S_t > 0,0006, streng größer
  - „negativ“ bei S_t < 0
  - sonst „normal“
- **Erster Zustand:** am 31. Tag der Beobachtung, wenn erstmals ein volles 30-Tage-Fenster existiert.

### 4.5 Rechenbeispiele mit künstlichen Daten (als Tests festgeschrieben)

| Fall | Eingabe | Ergebnis |
|---|---|---|
| 8-h-Tag | 3 × 0,0001 | F = 0,0003, vollständig |
| 4-h-Tag | 6 × 0,00005 | F = 0,0003, vollständig |
| 1-h-Tag | 24 × 0,0000125 | F = 0,0003, vollständig |
| 8-h-Tag, Abrechnung 08:00 fehlt | 2 × 0,0001 | F fehlend (NaN), nicht 0,0002 |
| Tag ohne jede Abrechnung | – | F fehlend |
| Wechsel 8 h → 4 h am Tag | 00:00, 08:00, 12:00, 16:00, 20:00 | F fehlend |
| erwartet 8 h, beobachtet 4-h-Raster | 6 × 0,00005 | F = 0,0003, Abweichung protokolliert |
| **Signal mit 27 gültigen Tagen** | 20 × 0,0003, 7 × 0,0015, 3 fehlend | S = 0,0165 ÷ 27 = **0,000611 → erhöht**. Teilung durch 30 ergäbe 0,00055, also „normal“. Das ist ausgeschlossen |
| Signal mit 26 gültigen Tagen | 26 × 0,0003, 4 fehlend | S nicht definiert, kein Zustand |
| 2 Tage ganz ohne Eintrag | 28 × 0,0003 | S = 0,0003 (normal) |
| Grenzwerte | 0,0006 / 0,00060001 / 0 / −0,000000001 | normal / erhöht / normal / negativ |
| Vorgriff | alle Werte ab Tag t verändert | S bis einschließlich t unverändert |

## 5. Zeitliche Zuordnung

| Größe | Zeitstempel (UTC) | Regel |
|---|---|---|
| Abrechnung i | Nominalzeit N_i | gehört zu Tag Datum(N_i) |
| F_d | letzte Abrechnung von d (bei 8 h um 16:00) | erst nach Ablauf von Tag d abgeschlossen |
| Erfassung | Tag d+1, 01:15 | Der Abrufzeitpunkt ändert die Zuordnung nicht |
| S_t | F_{t−30} … F_{t−1} | Daten des Tages d wirken **frühestens auf S_{d+1}**. Die jüngste Information liegt mindestens 1 h vor der Eröffnung von t, bei 8 h mindestens 8 h davor |
| r_t | Bitstamp, Eröffnung t → Eröffnung t+1 | gemessen **nach** dem Zeitpunkt, zu dem S_t feststand |
| Paarung | (Zustand_t, r_t) | |

## 6. Statistik

- **Stichprobe:** Tage vom 31. Beobachtungstag bis 04.12.2029 mit definiertem Zustand und vorhandener Rendite, in
  zeitlicher Reihenfolge.
- **Prüfgröße:** D̂ = Mittel(r | erhöht) − Mittel(r | nicht erhöht).
- **Hypothesen:** H0: D ≥ 0. H1: D < 0. α = 0,05.
- **Hauptverfahren:** Kreis-Blockbootstrap der Paare (r_t, Zustand_t) gemeinsam.
  - **Block 30** (= Fensterlänge, deckt die Abhängigkeit durch überlappende Fenster ab), 10 000 Ziehungen, Startwert 0.
  - p = (Anzahl{D* − D̂ ≤ D̂} + 1) ÷ 10 001.
  - Eine Ziehung ohne einen der beiden Zustände ist ungültig und wird neu gezogen. Sind mehr als 5 % ungültig:
    „nicht auswertbar“.
- **Nur berichtet:** Block 60, 90-%-Intervall, Verschiebungstest (Versatz 60 bis N − 60), Mittel bei „negativ“, Zeiträume
  vor und nach Änderungen.
- **Getrennte Episoden:**
  - Zwischen zwei Läufen „erhöht“ müssen mindestens **30 Tage mit definiertem, nicht erhöhtem Zustand** liegen.
    Funding-Fenster getrennter Episoden überschneiden sich dann nicht.
  - Tage ohne Zustand zählen nicht mit.
  - Weniger als 30 solche Tage ergeben eine gemeinsame Episode. Das ist als Test festgeschrieben.
- **Mindestbedingungen,** sonst „nicht auswertbar“:
  - 60 Tage „erhöht“,
  - 3 getrennte Episoden,
  - 300 Tage mit Zustand,
  - 90 % der erwarteten Abrechnungen.
- **Ergebnis:** „Zusammenhang nachgewiesen“, „nicht nachgewiesen“ oder „nicht auswertbar“.
- **Zählung:** 1 Versuch, eigene Familie.
- **Erwartung:** „nicht auswertbar“ ist wahrscheinlich.

## 7. Trennung von H-009 und Strategie A

- Die Funding-Auswertung wird erst gerechnet, **nachdem** der Hauptbericht H-009 committet ist.
- Eigener Bericht. Kein Bestandteil des H-009-Status und keine Grundlage für Entscheidungen über Strategie A, Paper oder
  Live.
- Auch ein „nachgewiesen“ ändert nichts. Eine Nutzung wäre eine neue Hypothese auf Daten nach deren Freigabe.

## 8. Workflow, Rechte und Schutz

### 8.1 Geplanter Inhalt von `.github/workflows/funding.yml`

Der vollständige Entwurf liegt in **`forschung/workflows_entwurf/funding.yml`**. Er liegt bewusst außerhalb von
`.github/workflows` und ist damit **inaktiv**. Erst nach deiner Freigabe würde genau dieser Inhalt auf `main` abgelegt;
einzige Ergänzung wäre der feste Code-Commit in `CODE_COMMIT`.

Kurzbeschreibung:
- **Auslöser:** Zeitplan täglich 01:15 UTC (Erfassung) und manueller Start mit Modus `verbindungstest` oder `erfassung`
  (Nachholen). Kein `push`, kein `pull_request`.
- **Schritt 1:** Checkout des **festen Commits** von `research/forschung`, mit `persist-credentials: false`. Es wird
  kein Branch-Name verwendet; spätere Änderungen am Forschungs-Branch wirken also nicht.
- **Schritt 2:** Python 3.11.
- **Schritt 3:** `python -I forschung/code/funding_erfassung.py`.
  - Nur Standardbibliothek, nur die vier erlaubten Binance-Endpunkte, nur GET.
  - **Kein Token** in diesem Schritt.
- **Schritt 4:** nur bei Erfassung.
  - Klont `daten-funding` und kopiert den neuen Tagesordner hinein.
  - Bricht ab, wenn irgendeine bestehende Datei geändert oder gelöscht würde (nur Status „A“ erlaubt).
  - Push ausschließlich nach `refs/heads/daten-funding`, ohne `--force`. Nur dieser Schritt erhält das Token.

### 8.2 Berechtigungen, gelesene und geschriebene Dateien

| | Inhalt |
|---|---|
| Token-Rechte | `permissions: contents: write`, sonst nichts. Keine Issues, keine Actions-Rechte, keine Secrets, kein Binance-Schlüssel |
| liest | den festen Code-Commit (nur `forschung/code/funding_erfassung.py` wird ausgeführt), öffentliche Binance-Antworten, den Branch `daten-funding` |
| schreibt | nur neue Dateien `<tag>/fundingRate.json`, `<tag>/fundingInfo.json` und `<tag>/meta.json` auf `daten-funding` |
| Paper, Live, Risiko | werden weder gelesen noch geschrieben: kein `config.py`, kein `core/`, kein `agents/`, kein `paper-state` |

### 8.3 Schutz von `daten-funding`, mit ehrlicher Grenze

- **Durch den Code:**
  - festes Push-Ziel,
  - kein Force-Push,
  - Abbruch bei jeder Änderung bestehender Dateien,
  - eigene Concurrency-Gruppe.
- **Durch GitHub (deine Einstellung, von mir nicht vorgenommen):** ein Ruleset für `daten-funding` mit „Restrict
  deletions“ und „Block force pushes“. Rulesets sind für öffentliche Repositories verfügbar.
- **Grenze:**
  - Ein GitHub-Token mit `contents: write` lässt sich **nicht auf einen einzelnen Branch beschränken**. Technisch
    könnte der Ablageschritt jeden ungeschützten Branch beschreiben, auch `main`.
  - Dagegen schützen der feste, geprüfte Inhalt des Workflows und die Tests.
  - Auf GitHub-Seite schützt nur ein **aktives** Ruleset für `main`. Das vorhandene Ruleset „Protect Main Branch“ ist
    derzeit **deaktiviert**.
  - Der Paper-Workflow hat heute schon dieselbe Fähigkeit.
  - Meine Empfehlung, über die nur du entscheidest: das Ruleset für `main` aktivieren.

### 8.4 Öffentliche Sichtbarkeit (Korrektur und Entscheidung)

- **Das Repository ist öffentlich.** Meine Aussage im H-010-Bericht und in Fassung 1, es sei privat, war **falsch**.
- **Folge:** Funding-Rohdaten auf `daten-funding` und die Workflow-Protokolle wären öffentlich einsehbar. Das gilt heute
  schon für die Bitstamp-Kerzen auf `daten-tag`.
- **Lizenz:** Eine ausdrückliche Regel von Binance zur Weitergabe öffentlicher API-Daten habe ich nicht gefunden.
  Öffentliches Ablegen ist eine Form der Veröffentlichung. Das Risiko kann ich nicht abschließend bewerten.
- **Möglichkeiten:**
  1. Öffentlich ablegen wie `daten-tag`. Das ist am einfachsten.
  2. Ein **eigenes privates Repository** nur für die Daten. Dafür bräuchte der Workflow ein zusätzliches Token mit Zugriff
     darauf, als Secret gespeichert. Das ist mehr Aufwand und eine weitere Zugangsberechtigung.
  3. GitHub-Artefakte. Ungeeignet, weil die Aufbewahrung begrenzt ist und für 3 Jahre nicht reicht.
- Die Entscheidung liegt bei dir. Fachlich sind 1 und 2 gleichwertig.

### 8.5 Weitere Hinweise

- **Inaktivität:** GitHub deaktiviert Zeitpläne in öffentlichen Repositories nach längerer Inaktivität. Ich kenne das aus
  der Dokumentation als Frist von 60 Tagen, habe es aber **nicht geprüft**. Die monatliche Kontrolle prüft deshalb auch,
  ob der Workflow noch aktiv ist.
- **Länderzugriff:** Binance sperrt Zugriffe aus bestimmten Ländern, die GitHub-Server stehen überwiegend in den USA. Der
  Verbindungstest kann scheitern. Dann wird nicht aktiviert.
- **Tests** (`tests/test_funding.py`) sichern ab:
  - Der Funding-Code importiert nichts aus dem Projekt.
  - Er enthält keine Order-, Konto- oder Schlüsselbegriffe.
  - `core/`, `agents/`, `config.py`, alle Skripte im Hauptordner und alle aktiven Workflows kennen weder die
    Funding-Module noch `daten-funding`.
  - Der Workflow-Entwurf ist inaktiv, hat nur `contents: write`, nur ein Push-Ziel und keinen Force-Push.
  - Das Token liegt nur im Ablageschritt.
  - Ohne gesetzten Beobachtungsbeginn ist keine Erfassung möglich.
  - Der Verbindungstest ruft nur ping und time auf.

## 9. Ablauf bis zur Aktivierung

1. **Freigabe** dieser Fassung und des Hauptplans, einschließlich der Entscheidung aus 8.4.
2. **Ablage** von `funding.yml` auf `main` mit eingetragenem `CODE_COMMIT`. Erst nach deiner ausdrücklichen Zustimmung
   für diesen Schritt.
3. **Verbindungstest:** ein manueller Lauf, nur ping und time, keine Ablage. Erfolg heißt: beide HTTP 200, und die
   Serverzeit weicht weniger als 60 s ab.
4. **Bei Misserfolg:** keine Aktivierung, Bericht an dich.
5. **Bei Erfolg:** ein eigener Commit setzt `BEOBACHTUNGSBEGINN` auf den ersten vollen UTC-Tag nach der Aktivierung,
   frühestens 05.12.2026. Ab dann läuft der Zeitplan. Ende nach dem 04.12.2029.

## 10. Laufende Kontrolle

- **Monatlich:**
  - Anzahl der Abrechnungen und fehlende Tage,
  - Intervall- und Formeländerungen, protokolliert in `aenderungen.md` mit Quelle,
  - ob der Workflow noch aktiv ist.
- **Keine Betrachtung** von Zuständen gegen Kurse.
- **Fällt Binance oder BTCUSDT weg:** Die Erfassung endet. Es gibt keinen Ersatz.
