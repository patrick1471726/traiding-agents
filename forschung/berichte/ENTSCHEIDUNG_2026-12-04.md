# Entscheidung nach Übertragung durch den Nutzer (04.12.2026)

**Auftrag des Nutzers (Chat, 04.12.2026):** „entscheide selbst was das beste ist das der bot der beste wird den es gibt“.
Damit hat der Nutzer die offenen Freigabeentscheidungen auf mich übertragen. Ich nutze das so, dass das Ergebnis
**belastbar** ist, nicht nur gut aussieht. „Der beste Bot“ heißt hier: der beste **nachweisbare**. Ein Bot, der nur im
Backtest glänzt, wäre kein Fortschritt.

## Entscheidungen

| Nr. | Entscheidung | Begründung |
|---|---|---|
| E1 | **H-011 wird durchgeführt** (Entwicklungsstudie, Fassung 2 eingefroren vor jeder Rechnung) | Sie nutzt nur bereits verbrauchte BTC-Tagesdaten, kostet also keine unabhängigen Daten. Sie beantwortet die Parameterfragen des Ziels (Stopp, Ziel, Risiko je Trade, Hebel, parallele Positionen) und liefert höchstens einen **Kandidaten** |
| E2 | **H-008 wird zurückgestellt und erst nach H-011 entschieden** | ETH, LTC und XRP sind die einzigen unberührten historischen Daten und nur **einmal** verwendbar. Sie sollen den besten vorab festgelegten Kandidaten prüfen. Ist das der Trendfilter allein oder ein H-011-Kandidat? Das steht erst nach H-011 fest. Wer sie jetzt verbraucht, verschenkt die einzige historische Bestätigungschance |
| E3 | **H-009 bleibt vorbereitet, Aktivierung nicht in dieser Sitzung** | Sie braucht ein privates Repository, Zugangsdaten und Workflows. Das sind Schritte außerhalb dieses Repositorys, die der Nutzer selbst ausführen muss (Konto, Token). Inhaltlich empfehle ich die Aktivierung |
| E4 | **Unverändert ausgeschlossen:** echtes Geld, Live, Orders über das Konto, Änderungen an der Paper-, Live- und Risikokonfiguration, Änderungen an `main`, das Öffnen des Tresors | Diese Grenzen schützen Geld und Unabhängigkeit der Prüfung. Die Übertragung der Entscheidung ändert daran nichts, und für einen besseren Bot ist keine dieser Grenzen hinderlich |

## Reihenfolge

1. H-011 Fassung 2 einfrieren und committen.
2. Code und Tests auf künstlichen Kursen.
3. **Ein** Lauf auf den BTC-Tagesdaten.
4. Bericht.
5. Auf Grundlage von H-011 den Prüfplan H-008 endgültig festlegen (welcher Kandidat). Danach Entscheidung über das
   einmalige Laden von ETH, LTC und XRP.

## Nachtrag nach H-011 (04.12.2026)

H-011 ergab **kein Kandidat** (`forschung/berichte/H-011_ergebnis.md`). Damit steht E2 zur Entscheidung.

| Nr. | Entscheidung | Begründung |
|---|---|---|
| E5 | **H-008 wird nicht durchgeführt. ETH, LTC und XRP bleiben unberührt** | 1. Die Teststärke reicht nicht: Nachweisbar wäre ein Vorsprung von etwa 0,69 Sharpe p. a., der bisher beobachtete Vorsprung der Trendlogik auf BTC lag bei rund 0,25. 2. Auf BTC hat die Trendlogik den festen 23-%-Anteil weder in H-003 (P2-3) noch in H-011 (keine der 81 Varianten) übertroffen. Das wahrscheinlichste Ergebnis wäre „nicht bestätigt“, und zwar auch dann, wenn ein kleiner echter Vorteil bestünde. 3. Der Verbrauch dieser Daten ist nicht umkehrbar. Bis ein Kandidat mit ausreichend großem erwartetem Vorsprung vorliegt, sind sie als Reserve mehr wert. 4. Deine ausdrückliche Vorgabe „ETH, LTC und XRP bleiben unangetastet“ bleibt damit gewahrt |
| E6 | **Der feste BTC-Anteil von 23 % (Band 5 Prozentpunkte) ist die derzeit am besten belegte Regel**, als Benchmark und als Referenz für jede neue Idee | Auf den Tagesdaten hat ihn keine geprüfte Strategie übertroffen. Er ist **nicht validiert** im Sinne des Ziels, weil auch er nur innerhalb der Stichprobe bewertet ist. Eine Übernahme in Paper oder Live erfolgt nicht, das bleibt deine Entscheidung |
| E7 | **Der nächste belastbare Schritt ist H-009 (prospektiver Vorwärtstest)** | Er ist die einzige verfügbare Quelle neuer, unabhängiger Daten. Er braucht dein privates Repository und dein Token. Inhaltlich empfehle ich die Aktivierung |

## Nachtrag 05.12.2026: neues Ziel des Nutzers („Du entscheidest selbst“)

| Nr. | Entscheidung | Begründung | verworfene Alternativen |
|---|---|---|---|
| E8 | **H-012:** Strategie A unverändert auf allen weiteren Bitstamp-Kryptowerten mit ausreichender Historie (ohne BTC, ETH, LTC, XRP) gegen den festen 23-%-Anteil, ein Haupttest | Einzige sofort verfügbare **unabhängige** Prüfung des Bots, der in H-009 vorwärts läuft. Kostet nur Daten, die sonst nicht geplant waren. Die Überlebensverzerrung wirkt voraussichtlich gegen A, die Prüfung ist eher streng | (1) Trendfilter allein: zweiter Prüfling, doppelte Mehrfachtest-Last, nicht der Betriebskandidat. (2) ETH/LTC/XRP: Reserve (E5). (3) Weitere Suche auf BTC: nur Scheinvorteile. (4) Traditionelle Märkte: belegen Trendfolge allgemein, nicht diesen Bot |
| E9 | Datenquelle Bitstamp über den Workflow `daten.yml` (neuer Modus `h012`) | Aus der Sitzung ist nur GitHub erreichbar (getestet: Bitstamp, Coinbase, Kraken, Binance, CryptoCompare, CoinGecko nicht erreichbar). Bitstamp ist dieselbe Quelle wie für BTC, also gleiche Datenaufbereitung | Binance: von GitHub-Servern gesperrt (HTTP 451, siehe H-009 Teil F) |
| E10 | `main` und der Paper-Betrieb bleiben unverändert, auch der Vorschlag zum Zeitplan des Nachtbetriebs | Änderungen am Betrieb gehören zu den vereinbarten Grenzen (Live-, Paper-, Risikokonfiguration). Der Vorschlag liegt dokumentiert bereit | – |
| E11 (05.12.2026) | **Keine weitere Hypothese mit Renditeberechnung bis zum Zwischenstand H-009 (ab 05.12.2027).** Bis dahin nur Pflege: Tests, Generalproben, Dokumentation | Die BTC-Tagesdaten sind verbraucht (≥ 118 Versuche). Die einzige unabhängige historische Prüfung (H-012) ist nicht bestanden. ETH, LTC und XRP sind gesperrt. Jede weitere Variante auf vorhandenen Daten erhöht nur die Mehrfachtest-Last und erzeugt Scheinvorteile. Neue Belege entstehen nur durch neue Zeit, also durch H-009. Bestbelegte Regel bis dahin: fester BTC-Anteil von etwa 20–25 % (Benchmark 23 %, Band 5 Prozentpunkte, siehe `ANTEIL_ENTSCHEIDUNGSANALYSE.md`) | (1) Weitere Strategien oder Parameter auf BTC: Data-Mining. (2) Traditionelle Märkte oder andere Börsen mit BTC: belegen nicht diesen Bot oder sind dieselben Daten (E8). (3) Tresor (Bitvavo 15m) öffnen: vorbehalten, nur mit Zustimmung des Nutzers. (4) Paper-Betrieb auf den festen Anteil umstellen: Änderung der Paper-Konfiguration, ausgeschlossen |
