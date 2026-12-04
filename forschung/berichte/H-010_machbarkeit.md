# H-010 Machbarkeitsprüfung: Finanzierungssätze (Funding Rates) von Perpetual-Futures

> **Korrekturhinweis (04.12.2026, nachträglich):** In Abschnitt 2, „Zu Frage 6“, steht, das Repository sei privat.
> Das ist **falsch**: Das Repository ist öffentlich (über die GitHub-API geprüft). Im Repository abgelegte Daten sind
> deshalb öffentlich einsehbar. Folgen und Entscheidung: `forschung/hypothesen/H-009_ergaenzung_funding.md`,
> Abschnitt 8.4. Der übrige Bericht bleibt unverändert.

Stand 04.12.2026. **Reine Machbarkeitsprüfung.** Es wurden keine Daten heruntergeladen, keine Renditen berechnet, keine
Backtests gerechnet und keine Hypothese gestartet. BTC-Tagesdaten und ETH/LTC/XRP wurden nicht geladen. Bestehende
Dateien sind unverändert.

## 0. Ergebnis in Kürze

- **Daten:** Für BTC-Perpetuals gibt es mehrere frei zugängliche Quellen mit ausreichender Länge. Binance (USDT-margined,
  seit etwa 2019) und BitMEX (XBTUSD, Mai 2016 bis zur Schließung der Börse am 23.09.2026) sind die längsten. Eine
  Vorwärtsfortschreibung ist nur mit noch aktiven Börsen möglich.
- **Lizenz:** Forschung und persönliches Backtesting sind bei Binance Vision ausdrücklich erlaubt. Ausdrücklich
  **ausgeschlossen** sind dort kommerzielle Nutzung und „live proprietary trading execution“. Vor einem späteren
  Echtgeldeinsatz müsste das rechtlich geklärt werden.
- **Fairness:** Eine **richtungsbezogene** BTC-Timing-Hypothese auf historischen Daten wäre nur eingeschränkt fair.
  1. Das Ziel wären wieder die verbrauchten BTC-Renditen (mindestens 37 Versuche).
  2. Funding hängt eng mit Trendphasen zusammen und könnte ein verdeckter Trendfilter sein.
  3. Die wenigen Extremphasen ergeben eine geringe Teststärke.
- **Empfehlung:** H-010 **nicht** als historischen BTC-Backtest starten. Falls Funding weiter verfolgt wird, dann nur als
  **vorab festgelegte Einzelregel, prospektiv aufgezeichnet** im Rahmen des H-009-Vorwärtstests. Eine Carry-Strategie
  (Spot long, Perpetual short) wäre fachlich sauberer, ist aber ein anderer Projektumfang mit Derivatekonto. Darüber
  müsstest du ausdrücklich entscheiden.

## 1. Was Funding misst

- Ein Perpetual-Future hat kein Verfallsdatum. Damit sein Preis nahe am Spotkurs bleibt, zahlen Longs an Shorts, wenn
  der Perpetual über dem Spot handelt. Liegt er darunter, zahlen Shorts an Longs.
- Der Satz ist ungefähr proportional zum mittleren Abstand zwischen Perpetual und Spot im letzten Intervall ([He, Manela,
  Ross, von Wachter: Fundamentals of Perpetual Futures, arXiv 2212.06888](https://arxiv.org/abs/2212.06888)).
- Binance-Formel: Funding = mittlerer Prämienindex + clamp(Zins − Prämienindex, ±0,05 %). Der Zins beträgt standardmäßig
  0,01 % je 8 Stunden (0,03 % pro Tag) ([Binance FAQ](https://www.binance.com/en/support/faq/360033525031)).
- **Folge:** Solange die Prämie im Band liegt, steht der Satz fest bei 0,01 %. Das Signal ist also in ruhigen Phasen
  „eingeklemmt“ und trägt nur in Ausnahmephasen Information
  ([BitMEX Q3-2025-Bericht](https://www.bitmex.com/en-gb/blog/2025q3-derivatives-report)).

## 2. Datenquellen (Fragen 1–6)

Legende: **belegt** = Primärquelle oder offizielle Doku gefunden; *ungeprüft* = nur Sekundärquelle oder gar nicht
gefunden.

| Quelle | Instrumente | Historie | Auflösung | Kosten | Lizenz / Nutzung | Belegstatus |
|---|---|---|---|---|---|---|
| **Binance REST** `GET /fapi/v1/fundingRate` | USDⓈ-M-Perpetuals, z. B. BTCUSDT; COIN-M über `dapi` | seit Start der Kontrakte. BTCUSDT laut Literatur ab 2019, genaues Startdatum *ungeprüft* | je Abrechnung (meist 8 h; einzelne Kontrakte 4 h oder 1 h) | kostenlos, ohne Schlüssel | Allgemeine API-Nutzungsbedingungen; eine eindeutige Regel für öffentliche Marktdaten fand sich nicht ([Forum](https://dev.binance.vision/t/public-rest-api-for-commercial-use-case/23067), Community-Antwort) | Endpunkt **belegt** ([Doku](https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Get-Funding-Rate-History)); Seitengröße und Limit *ungeprüft* |
| **Binance Vision** (Massendownloads) | Spot, USD-M, COIN-M | – | – | kostenlos | **CC BY-NC-SA 4.0.** Erlaubt sind „academic research“ und „algorithmic historical backtesting for purely personal non-production research“. Verboten ist „live proprietary trading execution“, kommerzielle Nutzung nur mit separatem Vertrag ([Terms v1.0, 26.08.2026](https://github.com/binance/binance-public-data/blob/master/TERMS_AND_CONDITIONS.md)) | Lizenz **belegt**. Dass Funding-Dateien existieren, ist *ungeprüft*: Die README listet für Futures nur AggTrades, Klines und Trades ([README](https://github.com/binance/binance-public-data)) |
| **BitMEX** `GET /api/v1/funding` | XBTUSD (inverse Perpetual) u. a. | Mai 2016 bis zur **Schließung am 23.09.2026** | 8 h | war kostenlos | Ob die API nach der Schließung noch Daten liefert, ist *ungeprüft* | Endpunkt **belegt** ([API-Explorer](https://docs.bitmex.com/api-explorer/funding)). Schließung **belegt** ([BitMEX](https://www.bitmex.com/blog/bitmex-closure/), [CoinDesk](https://www.coindesk.com/markets/2026/07/23/bitmex-s-11-year-run-comes-to-an-end-notifies-users-it-is-ending-operations-in-by-sept-23), [CNBC](https://www.cnbc.com/2026/07/23/cryptocurrency-exchange-bitmex-shut-down.html)) |
| **Bybit** `GET /v5/market/funding/history` | USDT/USDC-linear und inverse Perpetuals | Tiefe *ungeprüft*; 200 Einträge je Abruf | je Abrechnung (Intervall je Kontrakt) | kostenlos | Allgemeine Bedingungen, nicht geprüft | Endpunkt **belegt** ([Doku](https://bybit-exchange.github.io/docs/v5/market/history-fund-rate)) |
| **OKX** `funding-rate-history` | Swaps | **nur etwa 3 Monate** (Messung: 92,8 Tage, rollierend) | je Abrechnung | kostenlos | – | Tiefe nur Sekundärquelle ([Blog-Messung 15.08.2026](https://athenum.mataroa.blog/blog/how-much-crypto-funding-rate-history-can-you-actually-get-four-venues-four-silent-limits/)); Bitget dort etwa 90 Tage |
| **Deribit** `public/get_funding_rate_history` | BTC-PERPETUAL | Tiefe *ungeprüft* | **stündlich** | kostenlos | – | Endpunkt **belegt** ([Doku](https://docs.deribit.com/api-reference/market-data/public-get_funding_rate_history)) |
| **Kraken Futures** | PF_XBTUSD, PI_XBTUSD | CSV-Export „since inception“ | stündlich (Nicht-US), 8 h (US) | kostenlos | – | **belegt** ([Doku](https://docs.kraken.com/api-reference/historical-funding-rates/historical-funding-rates), [Support](https://support.kraken.com/fi/articles/export-historical-funding-rates), [Kraken](https://www.kraken.com/gb/pro/perps/crypto-perpetuals/funding-rates)) |
| **Coinalyze** (Aggregator) | viele Börsen | Tagesdaten bleiben erhalten; Intraday nur 1 500–2 000 Punkte, ältere werden täglich gelöscht | 1 min bis täglich | kostenlos mit Schlüssel | Quellenangabe erbeten | **belegt** ([API-Doku](https://api.coinalyze.net/v1/doc)) |
| **CoinGlass** (Aggregator) | viele Börsen, auch OHLC des Fundings | planabhängig | planabhängig | ab 29 $/Monat („Personal use“), kommerziell ab 699 $/Monat | Weitergabe *ungeprüft* | Preise **belegt** ([Preise](https://coinglass.com/pricing)) |
| **Coin Metrics** | Börsen-Funding, gewichtete Aggregate | Community-Version eingeschränkt | – | Community kostenlos, Pro kostenpflichtig | Creative Commons, genaue Variante *ungeprüft*. Ob Funding in der Community-Version enthalten ist: *ungeprüft* | ([Doku](https://docs.coinmetrics.io/market-data/market-data-overview/funding-rates/funding-rates), [Community](https://docs.coinmetrics.io/packages/coin-metrics-community-data)) |
| **CryptoQuant / Glassnode** | Börsen und Aggregate, nach Open Interest gewichtet (Glassnode) | – | CryptoQuant minütlich berechnet | überwiegend kostenpflichtig, Preise *ungeprüft* | *ungeprüft* | ([CryptoQuant](https://docs.cryptoquant.com/api-reference/btc-market-data/funding-rates), [Glassnode](https://studio.glassnode.com/charts/derivatives.FuturesFundingRatePerpetualAll)) |
| **Tardis.dev** (Rohdaten-Archiv) | BitMEX seit 30.03.2019 bis 22.09.2026; FTX 01.08.2019–13.11.2022; viele weitere | Tick-genau | Tick | kostenpflichtig, Preise *ungeprüft* | *ungeprüft* | Abdeckung **belegt** ([BitMEX](https://docs.tardis.dev/historical-data-details/bitmex), [FTX](https://docs.tardis.dev/historical-data-details/ftx)) |
| **Amberdata** | u. a. FTX-Historie (bleibt verfügbar) | – | – | kostenpflichtig | *ungeprüft* | ([Doku](https://docs.amberdata.io/docs/funding-rates-1)) |

**Wichtige Einschränkung dieser Prüfung:** Die Seiten von Binance, BitMEX und Binance Vision lassen sich aus dieser
Umgebung nicht direkt abrufen (Netzwerkfreigabe). Mehrere Angaben stammen daher aus Suchergebnissen und nicht aus dem
vollständig gelesenen Originaltext. Gelesen habe ich die Binance-Vision-Bedingungen (GitHub-Fassung) und die
Binance-README. Vor einem Datenabruf müssten vor allem geprüft werden: das Startdatum BTCUSDT, die Seitengröße bei
Binance und die Verfügbarkeit der BitMEX-API nach der Schließung.

### Zu Frage 6 (Lizenz), Einschätzung

- **Forschung auf heruntergeladenen Daten:** zulässig, jedenfalls bei Binance Vision (CC BY-NC-SA, „academic research“,
  persönliches Backtesting). Für die REST-APIs gibt es keine ausdrückliche Forschungsklausel, aber auch kein gefundenes
  Verbot.
- **Speichern im Repository:** Bei CC BY-NC-SA ist das mit Quellenangabe und gleicher Lizenz möglich. Das Repository ist
  privat. Kommerzielle Aggregatoren (CoinGlass, CryptoQuant, Tardis) verbieten Weitergabe üblicherweise. Das ist im
  Einzelfall *ungeprüft*.
- **Spätere Nutzung im Live-Betrieb:** Die Binance-Vision-Bedingungen schließen „live proprietary trading execution“
  ausdrücklich aus. Ob das einen privaten Bot mit eigenem Geld betrifft, ist eine Rechtsfrage. Die kann ich nicht
  verbindlich beantworten. Vor einer Übernahme müsste sie geklärt werden, oder es muss eine Quelle ohne diese Klausel
  genutzt werden.

## 3. Dokumentierte Probleme (Frage 7)

| Problem | Beleg | Folge für eine Hypothese |
|---|---|---|
| **Formel und Intervall ändern sich.** Binance hat ab 10/2023 einzelne Kontrakte auf 4 h umgestellt und die Obergrenzen teils auf ±3 % angehoben. Seit 2025 wird bei Erreichen der Grenze auf 1 h umgestellt. 09/2025 wurden Formel und Markpreis aktualisiert | [Binance 2023](https://www.binance.com/en/support/announcement/98d6b24d3e5c4f84a8ed04087997d8d0), [Binance 2025](https://www.binance.com/en/support/announcement/3243c81a35bd4f0c86a37315c3dc96cc), [Formel 2025](https://www.binance.com/en-AE/support/announcement/detail/c00588a7e8504b3eb28d02a2da00530b) | Rohwerte sind nicht über die Zeit vergleichbar. Sie müssen auf eine einheitliche Rate pro Tag umgerechnet werden. BTCUSDT selbst blieb nach den gefundenen Quellen bei 8 h. Das ist nicht vollständig geprüft |
| **Strukturbruch im Verhalten.** Extreme Funding-Werte gingen laut BitMEX seit 2016 um etwa 90 % zurück. Seit 2024/25 liegt der Satz meist am Basiswert 0,01 %. 71,4 % von 9 941 Zyklen waren positiv (Sekundärangabe) | [BitMEX Q2 2025](https://blog.bitmex.com/2025q2-derivatives-report), [BitMEX Q3 2025](https://www.bitmex.com/blog/2025q3-derivatives-report) | Schwellen aus 2016–2021 passen nicht auf heute. Das Signal ist nicht stationär, und die Zahl informativer Phasen nimmt ab |
| **Survivorship: Börsen verschwinden.** FTX endete am 13.11.2022, BitMEX am 23.09.2026 | Tardis, CoinDesk | Die längste BTC-Reihe (BitMEX) lässt sich nicht mehr fortschreiben. Eine Vorwärtsprüfung bräuchte eine andere Quelle, also einen Quellenwechsel |
| **Begrenzte Historie bei einigen Börsen.** OKX und Bitget etwa 90 Tage, Coinalyze intraday nur etwa 2 000 Punkte | Blog-Messung, Coinalyze-Doku | Mehrbörsen-Aggregate lassen sich nur aus kostenpflichtigen Archiven rückwirkend bilden |
| **Aggregate unterscheiden sich in der Methode.** Gewichtung nach Open Interest oder einfaches Mittel; Börsenauswahl wechselt | Glassnode, Coin Metrics | Aggregator-Reihen sind schwer reproduzierbar. Rückwirkende Neuberechnung ist möglich (Vorgriff-Gefahr) |
| **Datenlücken** | keine konkrete Dokumentation gefunden | Lücken müssten beim Laden geprüft werden. Das ist *ungeprüft* |

## 4. Verzerrungen durch das unvollständige Bild der Positionierung (Frage 8)

1. **Preis statt Menge.** Funding misst den Aufpreis des Perpetuals, nicht wie viele Positionen bestehen. Ein hoher Satz
   bei kleinem Open Interest bedeutet etwas anderes als bei großem. Für „Überfüllung“ bräuchte man zusätzlich Open
   Interest. Dessen Historie ist bei den Börsen meist kurz.
2. **Nur ein Teil des Marktes.** Spot, CME-Futures, Optionen und ETF-Ströme fehlen. Seit den US-Spot-ETFs (2024)
   verläuft ein großer Teil der Nachfrage außerhalb der Perpetuals. Das ist eine plausible Annahme und für diesen Bericht
   nicht quantifiziert.
3. **Einzelbörse ist nicht gleich Markt.** Die Sätze unterscheiden sich je nach Börse, Margin-Art (USDT- oder
   coin-margined) und Kundenkreis (Kraken US 8 h, sonst 1 h).
4. **Der Clamp verdeckt Information.** In normalen Phasen steht der Satz fest auf 0,01 %. Informativ sind nur Ausreißer,
   und davon gibt es wenige.
5. **Carry statt Meinung.** Ein Teil des Fundings spiegelt Zinsunterschiede und Arbitragekapital, nicht Stimmung.
   Schmeling/Schrimpf/Todorov finden, dass Zinsunterschiede den Crypto-Carry kaum erklären. Sie finden aber, dass hoher
   Carry mit späteren Crashs zusammenhängt ([BIS WP 1087](https://www.bis.org/publ/work1087.htm)).
6. **Gleichlauf mit dem Trend.** Hohes Funding tritt typischerweise in Aufwärtsphasen auf, negatives nach Einbrüchen.
   Eine Funding-Regel kann deshalb einen bereits geprüften Trendfilter nachbilden. Das ist eine Begründung, kein
   gemessenes Ergebnis.

## 5. Stand der Forschung (kurz)

| Quelle | Aussage | Bedeutung hier |
|---|---|---|
| [Christin, Routledge, Soska, Zetlin-Jones 2022](https://www.andrew.cmu.edu/user/azj/files/CarryTrade.v1.0.pdf) | Carry über Funding (marktneutral), Sharpe in-sample etwa 7–10 | Betrifft Carry, nicht die Richtung. In-sample |
| [Schmeling, Schrimpf, Todorov, BIS WP 1087](https://www.bis.org/publ/work1087.pdf) | Carry im Mittel etwa 7 % pro Jahr (04/2019–07/2024); hoher Carry geht Crashs voraus | Einziger seriöser Hinweis auf einen Zusammenhang mit der Richtung. Gefunden ist er für Crashs, nicht als handelbare Regel nach Kosten geprüft |
| [He, Manela, Ross, von Wachter](https://arxiv.org/abs/2212.06888) | Theorie und Empirie der Preisbildung; Funding-Arbitrage ist nicht risikofrei | Grundlage für das Verständnis |
| K33 (zitiert in [The Block](https://www.theblock.co/amp/post/315831/perp-signal-bitcoin-bottom-bullish-year-end-k33)) | Nach negativem 30-Tage-Funding im Mittel +79 % in 90 Tagen | **Nur 6 Episoden seit 2018.** Für eine Prüfung ungeeignet, eher ein Beispiel für Data-Snooping-Gefahr |

Eine begutachtete Studie, die Funding als BTC-Timingsignal out-of-sample und nach Kosten bestätigt, habe ich **nicht**
gefunden. Daraus folgt nicht, dass es keine gibt. Die Suche war aber nicht erfolgreich.

## 6. Kann daraus eine wissenschaftlich faire Hypothese werden?

Ich unterscheide drei Formen.

### A) Richtungs-Timing auf BTC, historisch (z. B. „Anteil senken, wenn das 30-Tage-Funding hoch ist“)

- **Neue Information:** ja. Funding ist ein Datentyp, der im Projekt nie verwendet wurde.
- **Aber das Ziel ist verbraucht.** Bewertet würde wieder gegen BTC-Renditen 2019–2026, auf denen H-003 und H-006 schon
  gerechnet wurden. Der DSR müsste mit mindestens 38 Versuchen arbeiten.
- **Geringe Teststärke.** Etwa 7 Jahre Binance-Daten, informative Phasen sind selten (Clamp, Strukturbruch). Bei 6–10
  Extremphasen ist kein P2-3-Test gegen den festen Anteil von 23 % mit nennenswerter Trennschärfe zu erwarten. Das ist
  eine Einschätzung, keine Rechnung.
- **Verwechslung mit dem Trend.** Ohne Kontrolle für den Trend ist ein Ergebnis nicht dem Funding zuzuordnen.
- **Urteil:** formal prüfbar, aber **nur eingeschränkt fair** und mit hoher Wahrscheinlichkeit „nicht ausreichend
  bewertbar“. Nicht empfohlen.

### B) Gleiche Regel, aber nur prospektiv (Vorwärtsdaten ab Freigabe)

- **Fair:** Die Regel wird vorher fixiert, die Daten sind neu, und es gibt keinen Vorgriff.
- **Nachteil:** dauert Jahre. BitMEX fällt als Quelle aus, möglich wären Binance oder Deribit plus Kraken.
- **Passt zu H-009:** Funding könnte dort als zusätzliche, vorab festgelegte Einzelregel parallel mitgeschrieben werden,
  ohne Live- oder Paper-Konfiguration zu ändern.
- **Urteil:** fair, aber langsam.

### C) Carry, marktneutral (Spot long, Perpetual short)

- **Fachlich am saubersten:** Die Rendite kommt hauptsächlich aus dem Funding selbst, nicht aus der BTC-Richtung. Das
  Ziel ist also nicht verbraucht, und es gibt Literatur dazu.
- **Aber:** Das ist eine ganz andere Strategieklasse, mit Derivatekonto, Margin, Liquidationsrisiko und Börsenrisiko
  (FTX und BitMEX zeigen das). Der heutige Aufbau ist ein Spot-Bot bei Bitvavo. Die Lizenzfrage zur Live-Nutzung ist
  offen.
- **Urteil:** prüfbar, aber außerhalb des bisherigen Projektrahmens. Nur nach deiner ausdrücklichen Grundsatzentscheidung.

## 7. Empfehlung

1. **H-010 in der Form A nicht starten.** Status in der Übersicht: „Machbarkeit geprüft – Daten verfügbar, historische
   BTC-Timing-Hypothese nur eingeschränkt fair, zurückgestellt“. Ich trage das erst nach deiner Zustimmung ein.
2. **Falls Funding weiterverfolgt werden soll:** im kommenden H-009-Prüfplan optional eine Einzelregel vorsehen (Form B).
   Die Regel wird vorher festgelegt, aus Binance-BTCUSDT-Funding und ab Freigabe nur aufgezeichnet. Keine historische
   Rendite, keine Änderung an Live oder Paper.
3. **Form C nur auf Grundsatzentscheidung.** Wenn du Carry als neue Strategieklasse willst, erstelle ich zuerst eine
   eigene Machbarkeitsprüfung: Börse, Kosten, Margin, Risiko, Lizenz.
4. **Vor jedem späteren Datenabruf zu klären:**
   - Startdatum und Seitengröße bei Binance BTCUSDT
   - ob die BitMEX-API noch Historie liefert
   - ob Funding-Dateien in Binance Vision existieren
   - Rechtslage zur Live-Nutzung

   Der Abruf würde wie bisher über GitHub Actions laufen, da die Börsen-Hosts hier gesperrt sind.

## 8. Eingehaltene Grenzen

Keine Daten heruntergeladen. Keine Renditen und keine Backtests. Keine BTC-, ETH-, LTC- oder XRP-Daten geladen. Keine
Hypothese gestartet. Keine bestehende Datei geändert, auch `UEBERSICHT.md` nicht. Live, Paper und Risiko unverändert.
