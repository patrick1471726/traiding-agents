# H-009, Ergänzung F: Vorab festgelegte Beobachtung von Funding Rates (Fassung 5)

Stand 04.12.2026. **Entwurf zur abschließenden Freigabe**, zusammen mit `H-009_vorwaertstest.md` (Fassung 4). Die
Fassungen 1 bis 4 sind in der Git-Historie erhalten (Commits `c94248a`, `a82dc52`, `fe4496d`, `2be3a8f`). Die Änderungen stehen in
`forschung/berichte/H-009_aenderungsbericht.md`.

Es wurden keine Funding-Daten geladen und keine Renditen berechnet. Es wurde nichts aktiviert, und auf `main` wurde nichts
geändert. Berechnungscode, Auswertungscode, Erfassungsskript und Workflow liegen als **inaktiver Entwurf** vor, mit Tests auf
künstlichen Daten (`tests/test_funding.py`, 18 Tests; `tests/test_funding_auswertung.py`, 7 Tests). Alle Parameter,
Startwerte und Entscheidungsregeln stehen damit vor der Freigabe fest; **es gibt keine spätere Kalibrierung**.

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
| Ablage | Branch `daten-funding` in einem **eigenen privaten Repository**, nur Anhängen (Abschnitt 8) |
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
- **Hauptverfahren** (Code `forschung/code/funding_auswertung.py` mit `h009_statistik.gruppen_diff_test`):
  Kreis-Blockbootstrap der Paare (r_t, Zustand_t) gemeinsam.
  - **Block 30** (= Fensterlänge, deckt die Abhängigkeit durch überlappende Fenster ab).
  - **9 999 gültige Ziehungen, Startwert 2026120510**, Zufallsquelle Python `random.Random`, nur `random()`, Blockstart
    = int(random() · n). Gleiches Verfahren wie V-2 und V-3 im Hauptplan. Fassung 4 nannte 10 000 Ziehungen und
    „Startwert 0“ ohne Zufallsquelle; das war nicht eindeutig.
  - **p = (Anzahl{D* − D̂ ≤ D̂} + 1) ÷ 10 000.** Entscheidung: „Zusammenhang nachgewiesen“ genau dann, wenn p < 0,05,
    ungerundet verglichen.
  - **Ungültige Ziehungen:** Eine Ziehung ohne einen der beiden Zustände ist ungültig. Sie wird verworfen, und es wird
    aus **demselben** Zufallsstrom weitergezogen, bis 9 999 gültige vorliegen. Sind es mehr als 499 ungültige (5 % von
    9 999): „nicht auswertbar“.
  - **Monte-Carlo-Fehler und grenznahe Ergebnisse:** wie Hauptplan Abschnitt 7.2. Keine Wiederholung, keine
    zusätzlichen Ziehungen, kein anderer Startwert. 99-%-Clopper-Pearson-Intervall wird berichtet; enthält es 0,05,
    heißt das Ergebnis „… (grenznah)“, ohne andere Entscheidung.
- **Nur berichtet:**
  - Block 60 mit Startwert 2026120511,
  - 90-%-Intervall der Bootstrap-Werte D*,
  - Verschiebungstest: alle zyklischen Versätze 60 bis N − 60 der Zustandsfolge, Anteil mit D ≤ D̂, ohne Zufall,
  - Mittel bei „negativ“,
  - Zeiträume vor und nach Änderungen, nur beschreibend.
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

## 8. Ablage im eigenen privaten Repository: Rechte und Schutz

### 8.1 Gewählte Lösung und Alternativen

Gewünscht ist: Funding-Daten in einem eigenen privaten Repository, Token mit möglichst wenig Zugriff.

| Möglichkeit | Zugriff des Schlüssels | Geheimnis nötig | Bewertung |
|---|---|---|---|
| **A. Workflow läuft im privaten Repository selbst (Empfehlung)** | automatisches GitHub-Token **nur für dieses eine Repository**, gültig nur während des Laufs | **keines** | geringste Rechte, kein Schlüssel zu verwalten, keine Änderung am Handels-Repository |
| B. Workflow im Handels-Repository, Schreiben per persönlichem Token (fine-grained) | auf das Daten-Repository beschränkbar, aber langlebig | ja, als Secret im öffentlichen Repository | Ablaufdatum muss erneuert werden; ein Leck wirkt bis zum Ablauf |
| C. wie B, mit GitHub-App | kurzlebige Tokens, auf ein Repository beschränkbar | ja, privater App-Schlüssel | sicher, aber deutlich mehr Einrichtung |
| D. wie B, mit Deploy-Key | ein Repository, kein Ablauf | ja, SSH-Schlüssel | einfach, aber dauerhaft gültig |

**Keine Variante kann ein Token auf einen einzelnen Branch beschränken.** GitHub vergibt Schreibrechte immer für ein
ganzes Repository. Branch-genauen Schutz geben nur Rulesets (8.4).

Variante A hält diesen Rest klein: Das Repository enthält nur den Erfassungscode und die Funding-Daten. Mit seinem Token
ist **kein** Zugriff auf das Handels-Repository, Paper, Live oder Risiko möglich.

### 8.2 Aufbau des privaten Repositorys (Vorschlag `btc-funding-beobachtung`)

| Branch | Inhalt |
|---|---|
| `main` (Standard) | `.github/workflows/funding.yml` und `funding_erfassung.py`, eine **byte-gleiche Kopie** des geprüften Skripts. Die SHA-256 wird bei der Übertragung protokolliert und hier im Forschungs-Branch festgehalten |
| `daten-funding` | nur Tagesordner `<tag>/fundingRate.json`, `fundingInfo.json`, `meta.json` |

- Angelegt wird das Repository **nur auf deine ausdrückliche Anweisung**. Bisher ist nichts angelegt.
- Zeitgesteuerte Workflows laufen vom Standard-Branch. Das ist hier `main` des privaten Repositorys. **`main` des
  Handels-Repositorys wird nicht berührt.**

### 8.3 Workflow (Entwurf `forschung/workflows_entwurf/funding.yml`, inaktiv)

| Teil | Rechte | was er tut |
|---|---|---|
| Grundeinstellung | `permissions: {}` | keine Rechte, solange ein Job nicht ausdrücklich welche verlangt |
| Job **abruf** | `contents: read`, nur für den Checkout des eigenen Codes; gespeicherte Zugangsdaten werden nicht behalten | führt `python3 -I funding_erfassung.py` aus: nur Standardbibliothek, nur die vier erlaubten Binance-Endpunkte, nur GET. **Kein Schreibrecht.** Übergibt das Ergebnis als Artefakt (7 Tage Aufbewahrung) |
| Job **ablage** | `contents: write`, nur dieses private Repository | führt **keinen** Projektcode aus, auch kein Python. Lädt das Artefakt, klont `daten-funding`, bricht ab, wenn eine bestehende Datei geändert oder gelöscht würde, und pusht nur nach `refs/heads/daten-funding`, ohne `--force` |
| Aktionen | – | nur GitHub-eigene: `actions/checkout`, `actions/upload-artifact`, `actions/download-artifact`. Bei der Umsetzung auf geprüfte Commit-SHAs festgelegt. Python kommt aus dem Runner-Abbild, ohne zusätzliche Aktion |
| Auslöser | – | Zeitplan 01:15 UTC und manueller Start (`verbindungstest` oder `erfassung`). Kein `push`, kein `pull_request` |
| Secrets | – | keine |

**Gelesen werden:** der eigene `main`-Stand, öffentliche Binance-Antworten, `daten-funding`.
**Geschrieben werden:** nur neue Dateien auf `daten-funding`.

### 8.4 Schutz von `main` und `daten-funding`

**Im privaten Repository (deine Einstellungen; ich nehme dort nichts vor):**

| Maßnahme | Wirkung | Voraussetzung |
|---|---|---|
| Ruleset für `daten-funding`: Löschen verbieten, Force-Push verbieten | Die Historie der Daten kann nicht umgeschrieben oder entfernt werden | Rulesets für **private** Repositories gibt es laut GitHub-Dokumentation erst ab **GitHub Pro**. Bei GitHub Free stehen sie dort nicht zur Verfügung. Deinen Tarif kann ich nicht einsehen |
| Ruleset für `main`: Löschen und Force-Push verbieten, **Änderungen nur für Repository-Admin** (Bypass) | Das Workflow-Token kann den Code auf `main` nicht ändern, du als Inhaber schon | ebenfalls GitHub Pro |
| Actions-Einstellungen: Standardrechte „Read repository contents“, nur GitHub-eigene Aktionen erlaubt, keine Pull-Request-Freigabe durch Actions | begrenzt alle Workflows auf das Nötigste | auch bei Free möglich |
| keine weiteren Mitarbeiter, keine Deploy-Keys, keine Secrets | kein zusätzlicher Zugang | – |

**Ohne GitHub Pro** schützen nur der geprüfte Workflow-Inhalt und eine **Integritätsprüfung**:
- Monatlich wird der Hash des letzten Commits auf `daten-funding` im Forschungs-Branch protokolliert.
- Vor der Auswertung wird die gesamte Historie geprüft. `git log --diff-filter=MDR daten-funding` muss leer sein, es darf
  also nur hinzugefügt worden sein.
- Jede `meta.json` muss zu ihrer SHA-256 passen.

Manipulation wäre damit erkennbar, aber nicht verhindert.

**Im Handels-Repository (öffentlich):**
- Für die Funding-Beobachtung wird dort **nichts** geändert, auch nicht `main`.
- **Befund:** Das vorhandene Ruleset „Protect Main Branch“ ist **deaktiviert**. Außerdem ist seine Zielbedingung
  **leer**; es würde selbst aktiviert keinen Branch schützen.
- **Empfehlung, über die nur du entscheidest:**
  - Ziel „Default branch“ eintragen und aktivieren.
  - Regeln „Restrict deletions“ und „Block force pushes“ (sind schon enthalten).
- **Verträglichkeit geprüft:**
  - Kein Workflow auf `main` pusht nach `main`.
  - `paper.yml` und `beobachter.yml` schreiben mit Force-Push nach `paper-state`, `research.yml` nach `ergebnisse`.
  - Diese Abläufe bleiben unberührt, solange das Ruleset nur `main` betrifft.

### 8.5 Weitere Hinweise

- **Inaktivität:**
  - Die 60-Tage-Abschaltung zeitgesteuerter Workflows gilt laut GitHub-Dokumentation für **öffentliche** Repositories.
  - Im privaten Repository entfällt dieses Risiko nach diesem Wortlaut. Die monatliche Kontrolle prüft trotzdem, ob der
    Workflow läuft.
- **Actions-Minuten:**
  - Private Repositories haben ein monatliches Freikontingent. Die genaue Höhe für deinen Tarif ist ungeprüft.
  - Bedarf: zwei kurze Jobs täglich, grob 60 bis 90 Minuten im Monat.
- **Länderzugriff:** Binance kann Zugriffe von GitHub-Servern sperren. Ist der Verbindungstest erfolglos, wird nicht
  aktiviert.
- **Spätere Auswertung:** Für die Auswertung 2029 muss das private Repository dieser Sitzung oder einer späteren
  freigegeben werden. Das geschieht durch dich.
- **Tests** (`tests/test_funding.py`) sichern ab:
  - Der Funding-Code importiert nichts aus dem Projekt und enthält keine Order-, Konto- oder Schlüsselbegriffe.
  - `core/`, `agents/`, `config.py`, alle Skripte im Hauptordner und alle aktiven Workflows kennen die Funding-Module
    nicht.
  - Der Workflow-Entwurf ist inaktiv. Er hat Grundrechte `{}`, `abruf` nur Lesen ohne Token, `ablage` nur Schreiben ohne
    Projektcode, nur GitHub-eigene Aktionen, nur ein Push-Ziel, keinen Force-Push, keine Secrets und keinen Verweis auf
    das Handels-Repository.
  - Ohne Beobachtungsbeginn ist keine Erfassung möglich.
  - Der Verbindungstest ruft nur ping und time auf.

## 9. Ablauf bis zur Aktivierung

Jeder Schritt erfolgt nur mit deiner ausdrücklichen Zustimmung, und ich berichte nach jedem Schritt.

1. **Freigabe** dieser Fassung und des Hauptplans.
2. **Privates Repository anlegen.** Danach stellst du die Einstellungen aus 8.4 ein, soweit dein Tarif es zulässt.
3. **Übertragung:**
   - `funding_erfassung.py` byte-gleich übertragen, SHA-256 protokolliert.
   - `funding.yml` mit Aktionen auf geprüften Commit-SHAs.
   - Im Handels-Repository wird nichts geändert.
4. **Verbindungstest:** ein manueller Lauf, nur ping und time, keine Ablage. Erfolg heißt: beide HTTP 200, und die
   Serverzeit weicht weniger als 60 s ab.
5. **Bei Misserfolg:** keine Aktivierung, Bericht an dich.
6. **Bei Erfolg:** Ein Commit im privaten Repository setzt `BEOBACHTUNGSBEGINN` auf den ersten vollen UTC-Tag nach der
   Aktivierung, frühestens 05.12.2026. Seine SHA wird hier protokolliert. Ende nach dem 04.12.2029.

## 10. Laufende Kontrolle

- **Monatlich:**
  - Anzahl der Abrechnungen und fehlende Tage,
  - Intervall- und Formeländerungen, protokolliert in `aenderungen.md` mit Quelle,
  - ob der Workflow noch aktiv ist.
- **Keine Betrachtung** von Zuständen gegen Kurse.
- **Fällt Binance oder BTCUSDT weg:** Die Erfassung endet. Es gibt keinen Ersatz.
