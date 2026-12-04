# H-009, Ergänzung F: Vorab festgelegte Beobachtung von Funding Rates

Stand 04.12.2026. **Entwurf, nicht freigegeben.** Es wurden keine Funding-Daten geladen und keine Renditen berechnet.
Diese Ergänzung startet keine neue Hypothese. Sie legt fest, wie Funding Rates im künftigen Vorwärtstest H-009 **nur
beobachtet** werden.

Den Hauptprüfplan H-009 gibt es noch nicht. Er folgt nach gesonderter Freigabe. Diese Ergänzung ist so geschrieben, dass
sie sich unverändert anhängen lässt. Sie beeinflusst den Haupttest von H-009 nicht.

## 0. Grenzen (verbindlich, aus deiner Freigabe)

1. Funding Rates werden **ausschließlich ab Beginn der künftigen Beobachtungsperiode** erfasst. Es gibt keinen
   historischen Abruf und keine Rückfüllung vor dem Startzeitpunkt.
2. Börse, Kontrakt, Datenquelle, Abrechnungsintervall und Erfassungszeitpunkt sind unten **vorab festgelegt**.
3. Schwellen, Börsen und Kennzahlen werden **nicht nachträglich** anhand der Ergebnisse gewählt.
4. Funding Rates haben **keinen Einfluss** auf Strategie A, Paper oder Live. Kein Bot-Code liest sie.
5. **Keine Orders und keine Derivatepositionen.**
6. Die Funding-Daten werden **getrennt gespeichert** und nicht zur Optimierung von Strategie A verwendet.

## 1. Geklärte offene Punkte aus H-010

| Punkt | Ergebnis | Beleg | Status |
|---|---|---|---|
| Start der Binance-BTCUSDT-Funding-Historie | Der USDT-margined BTC-Perpetual startete am **09.09.2019**. Das ist der erste Tag, an dem Funding möglich war | Binance selbst: [Rückblick nach einem Jahr](https://binance.com/en/blog/421499824684900979/binance-futures-first-year-review-making-a-difference-in-the-derivatives-landscape) und [Überblick 2019](https://www.binance.com/en/blog/all/leverage-and-derivatives-overview-of-binance-futures-in-2019-421499824684900356) | **belegt (Handelsstart).** Der Zeitstempel der ersten Abrechnung ist nicht belegt; er wäre nur über einen Datenabruf prüfbar, und der unterbleibt. Ein Binance-Research-Text nennt für „BTCUSDT contract 2“ den 2. September ([Quelle](https://www.binance.com/en/research/analysis/october-2019-devcon-and-the-meteoric-growth-of-binance-futures)). Der Widerspruch ist ungeklärt, für diese Ergänzung aber ohne Bedeutung, weil keine Historie genutzt wird |
| Funding-Dateien in Binance Vision | Die offizielle README nennt für Futures nur AggTrades, Klines und Trades, **kein fundingRate** ([README](https://github.com/binance/binance-public-data)). Der Pfad `data/futures/um/monthly/fundingRate/...` wird zwar oft genannt, ist aber nirgends offiziell belegt | README gelesen; data.binance.vision ist von hier nicht erreichbar | **nicht belegt.** Für diese Ergänzung irrelevant: Binance Vision wird **nicht** verwendet, auch wegen der dortigen Klausel gegen „live proprietary trading execution“ |
| BitMEX: Börse oder nur Kontrakt? | Die **gesamte Börse** wurde geschlossen: alle Derivate und Spot, Betreiber HDR Global Trading. Angekündigt am 23.07.2026, Ende des Betriebs am 23.09.2026, 04:00 UTC. Ab 26.08. waren nur noch Positionsabbauten möglich. Danach blieben nur Auszahlungen | [BitMEX](https://www.bitmex.com/blog/bitmex-closure/), [CoinDesk](https://www.coindesk.com/markets/2026/07/23/bitmex-s-11-year-run-comes-to-an-end-notifies-users-it-is-ending-operations-in-by-sept-23), [Cointelegraph](https://cointelegraph.com/news/bitmex-crypto-derivatives-exchange-shut-down), [Crypto Briefing](https://cryptobriefing.com/bitmex-shuts-down-regulatory-pressure-closure/) | **belegt.** Ob die BitMEX-API alte Funding-Werte noch ausliefert, ist **nicht belegt**. Das Archiv von Tardis endet am 22.09.2026 ([Tardis](https://docs.tardis.dev/historical-data-details/bitmex)). Ein Zeitplan aus einer Sekundärquelle nennt den 28.09. als Ende der API-Auszahlungen. Für eine Vorwärtsbeobachtung scheidet BitMEX damit aus |

## 2. Fragestellung (vorab, genau eine Hauptfrage)

- **F1 (Hauptfrage):** Ist die mittlere tägliche BTC-Rendite in Phasen **erhöhten Fundings** niedriger als an den übrigen
  Tagen der Beobachtungsperiode?
- **Richtung und Begründung:** Die Richtung ist vorab einseitig festgelegt. Grundlage ist der Befund, dass hoher Carry
  späteren Crashs vorausgeht ([Schmeling, Schrimpf, Todorov, BIS WP 1087](https://www.bis.org/publ/work1087.htm)). Die
  Richtung wurde also nicht aus eigenen Daten abgeleitet.
- **F2 (nur beschreibend, keine Hürde):**
  - Wie oft sind die Zustände „erhöht“, „normal“ und „negativ“?
  - Wie viele getrennte Episoden gibt es?
  - Wie ist die Datenabdeckung?
  - Im Bericht steht zusätzlich der Mittelwert im Zustand „negativ“, **ohne** Test.

Es gibt keine Handelsregel, keine Schattenstrategie und keine Kombination mit Strategie A. Eine spätere Strategie mit
Funding wäre eine **neue Hypothese** mit eigenem Prüfplan.

## 3. Festgelegte Datenquelle

| Merkmal | Festlegung |
|---|---|
| Börse | Binance Futures (USDⓈ-M) |
| Kontrakt | **BTCUSDT Perpetual** |
| Quelle | öffentliche REST-API `GET /fapi/v1/fundingRate` mit `symbol=BTCUSDT`, `startTime`, `endTime` ([Doku](https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Get-Funding-Rate-History)). **Nicht** Binance Vision |
| Abrechnungsintervall | derzeit 8 h, 00:00, 08:00 und 16:00 UTC ([Binance FAQ](https://www.binance.com/en/support/faq/360033525031)). Ändert Binance das Intervall, bleibt die Tagesgröße (Abschnitt 4) gültig, weil sie alle Abrechnungen eines Tages summiert. Jede Änderung wird protokolliert |
| Erfassungszeitpunkt | täglich **01:15 UTC**. Abgerufen werden alle Abrechnungen mit `fundingTime` im Vortag [00:00; 24:00) UTC. Startzeit und Endzeit begrenzen den Abruf auf genau diesen Tag |
| Einzige Quelle | Es gibt **keine zweite Börse** und keine Ersatzquelle. Fällt Binance aus oder wird der Kontrakt eingestellt, ist F1 „nicht auswertbar“. Es wird nicht zu einer anderen Börse gewechselt (Schutz gegen nachträgliche Auswahl) |
| BTC-Renditen | dieselben BTC/USD-Tagesdaten (Bitstamp), die H-009 ab 05.12.2026 ohnehin aufzeichnet, Eröffnung zu Eröffnung. Es gibt keine zweite Kursquelle |

## 4. Festgelegte Größen und Schwellen

- **Tageswert** F_d: Summe aller BTCUSDT-Funding-Raten mit `fundingTime` am UTC-Tag d. Bei 8 h sind das drei Werte.
- **Signal** S_t: Mittel von F_d über die **30 Tage d = t−30 … t−1**. Es ist also vor der Eröffnung von Tag t bekannt.
  S_t wird erst gebildet, wenn 30 erfasste Tage vorliegen. Bei mehr als 3 fehlenden Tagen im Fenster ist S_t nicht
  definiert.
- **Schwellen**, absolut und aus der Formel abgeleitet, nicht aus Daten:
  - Basiswert bei Binance: 0,01 % je 8 h, also 0,03 % je Tag. In ruhigen Phasen liegt der Satz genau dort.
  - **„erhöht“:** S_t > **0,06 % je Tag** (doppelter Basiswert)
  - **„negativ“:** S_t < **0**
  - **„normal“:** alle anderen Werte
  - Ändert Binance den Basiszins, gelten trotzdem die hier genannten Zahlen. Die Änderung wird nur protokolliert.
- **Rendite** r_t: BTC/USD von der Eröffnung t bis zur Eröffnung t+1, vor Kosten. Es wird nicht gehandelt, also fallen
  keine Kosten an.

## 5. Statistischer Test für F1

- **Prüfgröße:** D = Mittel(r_t | erhöht) − Mittel(r_t | nicht erhöht), über alle Tage mit definiertem S_t.
- **Nullhypothese:** D ≥ 0. **Alternative:** D < 0, einseitig.
- **Verfahren:** Kreis-Blockbootstrap über die gemeinsame Zeitreihe mit Block 20 Tagen und 5 000 Ziehungen, wie in P2.
  Der Zustand wird mitgezogen, damit die Häufung der Zustände erhalten bleibt. α = 0,05.
- **Mindestbedingungen**, sonst „nicht auswertbar“:
  - mindestens **60 Tage** im Zustand „erhöht“,
  - mindestens **3 getrennte Episoden** „erhöht“ (eine Episode: zusammenhängende Tage, Lücke höchstens 5 Tage),
  - mindestens **90 %** der Abrechnungen erfasst.
- **Versuchszählung:** F1 ist genau **ein** Test auf neuen Daten. Er bildet eine eigene Familie und wird nicht mit dem
  H-009-Haupttest gemeinsam korrigiert. Im Projektregister zählt er als zusätzlicher Versuch.
- **Mögliche Ergebnisse:** „Zusammenhang nachgewiesen“, „nicht nachgewiesen“ oder „nicht auswertbar“. Auch bei
  „nachgewiesen“ folgt daraus **keine** Änderung an Strategie A. Es wäre nur die Begründung für eine neue, getrennt
  freizugebende Hypothese.
- **Ehrliche Erwartung:** Seit 2024/25 liegt Funding meist am Basiswert (laut BitMEX-Berichten). Der Zustand „erhöht“
  könnte in 3 Jahren selten sein. „Nicht auswertbar“ ist deshalb ein wahrscheinliches Ergebnis. Das ist eine
  Einschätzung, keine Rechnung.

## 6. Zeitplan

| Schritt | Zeitpunkt | Inhalt |
|---|---|---|
| Freigabe dieser Ergänzung | offen | – |
| Umsetzung | nach Freigabe | Erfassungs-Workflow und Tests mit künstlichen Daten, committet **vor** dem ersten Abruf |
| Aktivierung | gesonderte Freigabe | Der erste Lauf erfasst den Vortag der Aktivierung. **Beginn der Beobachtungsperiode = 00:00 UTC des Tages vor der ersten Erfassung.** Es wird nicht bis 05.12.2026 zurückgefüllt, falls die Aktivierung später liegt |
| Laufende Kontrolle | monatlich | **nur** Vollständigkeit: Anzahl Abrechnungen, Lücken, Intervalländerungen. Keine Renditen nach Zustand, kein Blick auf S_t gegen Kurse |
| Zwischenstand nach 12 Monaten | zusammen mit der H-009-Plausibilitätsprüfung | nur F2-Häufigkeiten und Abdeckung, **kein Test von F1** |
| Auswertung F1 | am Auswertungstag von H-009 (frühestens 05.12.2029) | über die Überschneidung beider Perioden |

## 7. Speicherung und Trennung

- **Eigener Branch `daten-funding`**, getrennt von `daten-tag` und von allem Bot-Code. Abgelegt werden:
  - je Tag die unveränderte API-Antwort als JSON,
  - die Abrufzeit und der Workflow-Lauf,
  - eine SHA-256-Prüfsumme.
- Nur **Anhängen**, kein Überschreiben. Ein Abruf, der nach einer Panne nachgeholt wird, ist nur für Tage innerhalb der
  Beobachtungsperiode erlaubt, höchstens 14 Tage später. Er wird als „nachgeholt“ markiert. Ältere Lücken bleiben Lücken.
- **Intervall- und Formeländerungen** kommen in ein Protokoll `aenderungen.md` auf demselben Branch, mit Quelle der
  Binance-Ankündigung.
- **Technische Trennung**, durch Tests abgesichert:
  - `core/`, `agents/`, `config.py` sowie die Paper- und Live-Workflows enthalten kein „funding“.
  - Der Erfassungs-Workflow hat Schreibrecht nur auf `daten-funding` und kein Börsen-Konto.
  - Es gibt keinen API-Schlüssel; die Endpunkte sind öffentlich.
- **Abruf über GitHub Actions**, weil die Börsen-Hosts in dieser Umgebung gesperrt sind. Ob `fapi.binance.com` von den
  GitHub-Servern erreichbar ist, ist ungeprüft. Binance sperrt Zugriffe aus einigen Regionen, darunter die USA, wo die
  GitHub-Runner laufen. Das muss vor der Aktivierung geprüft werden. Ist der Host nicht erreichbar, findet die
  Beobachtung nicht statt; es wird **nicht** zu einer anderen Börse gewechselt. Darüber entscheidest du dann neu.
- **Lizenz:** Genutzt wird nur die öffentliche REST-API, für Forschung, ohne Weitergabe. Das Repository ist privat.
  Binance Vision wird nicht genutzt.

## 8. Abbruch und Sonderfälle

| Fall | Folge |
|---|---|
| BTCUSDT-Perpetual eingestellt oder Binance-Zugang dauerhaft weg | Erfassung endet, F1 „nicht auswertbar“, falls die Mindestbedingungen nicht erfüllt sind |
| Abdeckung unter 90 % | F1 „nicht auswertbar“ |
| Binance ändert Intervall, Obergrenze oder Formel | Erfassung läuft weiter, Änderung wird protokolliert, Schwellen bleiben gleich. Im Bericht wird die Zeit vor und nach der Änderung getrennt **beschrieben**, aber nicht getrennt getestet |
| Wunsch nach anderer Schwelle, Börse oder Fensterlänge | nur als **neue Hypothese** mit neuer Freigabe und auf Daten nach deren Freigabe |

## 9. Offene Punkte, die du entscheiden müsstest

1. Freigabe dieser Ergänzung in der vorliegenden Form, oder Änderungen **vor** dem Start, etwa an Schwellen oder
   Fensterlänge.
2. Ob Umsetzung und Aktivierung erst zusammen mit dem H-009-Hauptprüfplan kommen sollen. Das ist meine Empfehlung,
   damit beide Perioden möglichst gleich beginnen.
3. Zustimmung, dass ein neuer, zeitgesteuerter GitHub-Workflow angelegt wird. Er verändert Live und Paper nicht.

## 10. Eingehaltene Grenzen bei der Erstellung

Keine Funding-Daten und keine Kursdaten geladen. Keine Rendite berechnet. Kein Code geschrieben. Keine Hypothese
gestartet. Live, Paper und Risiko unverändert.
