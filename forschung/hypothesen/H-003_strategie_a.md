# H-003: Strategie A unter Prüfrahmen P2 (Prüfplan, braucht Freigabe)

Stand 04.12.2026. Status: **Prüfplan zur Freigabe vorgelegt**. Es wurde noch keine Rendite berechnet und keine
Prüfdaten geladen.

## Hypothese

Das bestehende Tages-Trend-Ensemble (Strategie A) erzielt nach allen Kosten eine **positive Nettoerwartung** und einen
**besseren Sharpe als Buy-and-hold und als dieselbe mittlere Quote ohne Timing**.
- **Theoretische Grundlage:** Zeitreihen-Momentum, also das Fortsetzen mittelfristiger Trends (Moskowitz, Ooi und
  Pedersen 2012, über viele Anlageklassen). Für Kryptowerte ist der Effekt in mehreren Studien beschrieben, aber
  weniger gut abgesichert.
- **Empirische Grundlage im Projekt:** Das Ensemble wurde 2012 bis 2020 entworfen. Die Ursachenanalyse von System v1
  fand den Tageshorizont als einzigen nicht negativen.

Warum diese Hypothese zuerst kommt:
- Strategie A ist die einzige Strategie mit Tageshorizont.
- Sie wurde bisher **nie mit Signifikanztests gegen Benchmarks** geprüft.
- Sie braucht keine neuen Parameter. Getestet wird die vorhandene Live-Fassung unverändert, es entsteht also kein
  Suchraum.

## Die Variante (unverändert wie im Paper-Bot)

Ausgeführt wird `core/bot_backtest.py`, derselbe Code wie im Paper-Betrieb:
- **Trend:** 8 Tagessignale, aus deren Mehrheit sich der gewünschte Anteil ergibt: SMA 50, 100, 150, 200,
  EMA 20/100, EMA 50/200, Donchian 50/25 und Donchian 100/50.
- **Schwankung:** Ziel 50 % pro Jahr, 20 Tage.
- **Notbremse:** halbiert den Anteil 5 Tage lang nach −10 % an einem Tag oder −15 % in 3 Tagen.
- **Risiko-Agent:** höchstens 50 % Anteil, Band 5 %, je Order höchstens 5 % Kauf und 5 % Verkauf, Notabschaltung bei
  30 % Rückgang.
- **Kosten:** Gebühr 0,25 % und Slippage 0,05 % je Seite. Nur Long, keine Leihe.

## Daten und was davon schon angesehen wurde

| Menge | Zeitraum | Stand |
|---|---|---|
| BTC Entwurf | 2012–2020 | für die Auswahl der Signale verwendet (≥ 30 Varianten, `core/research.py`) |
| BTC „Prüfung“ alt | 2021–04.12.2026 | im ursprünglichen Forschungsskript als Holdout ausgewertet, also **nicht mehr unberührt** |
| **Prüfmenge X (neu)** | ETH/USD, LTC/USD, XRP/USD von Bitstamp, je ab 01.01.2018 bis 04.12.2026 | im Projekt **nie** geladen oder ausgewertet |
| **Vorwärtstest** | BTC ab 05.12.2026, 12 Monate | künftige Daten |

Die Liste von X ist vorab festgelegt: alle Werte mit Bitstamp-Handel vor 2018, ohne Stablecoins. Ob BCH dazugehört,
weiß ich nicht sicher, weil der Handelsbeginn bei Bitstamp nicht geprüft ist. BCH wird deshalb **nicht** aufgenommen.

**Einschränkungen:**
- Kryptowerte bewegen sich stark gemeinsam. X ist deshalb eine teilweise, keine vollständig unabhängige Bestätigung.
- Trendfolge in Krypto ist bekannt und veröffentlicht. Die Wahl dieser Strategieklasse ist also schon von fremden
  Ergebnissen beeinflusst.

## Prüfplan (P2)

1. **Daten laden** (nach Freigabe). Ein neuer manueller Workflow holt die Tageskerzen BTC, ETH, LTC und XRP von
   Bitstamp auf einen eigenen Daten-Branch. Prüfsummen werden protokolliert. Dafür muss `www.bitstamp.net` in Actions
   erreichbar sein, wie schon beim Paper-Lauf.
2. **BTC, Gesamtzeitraum** 2012 bis heute, gekennzeichnet als „**nicht unabhängig**“: P2-1 bis P2-8.
   - Hauptvergleiche: Buy-and-hold und gleiche Quote.
   - Phasen: 2012–2016, 2017–2020, 2021–heute.
   - DSR mit mindestens 30 Versuchen. Die genaue Zahl ist nicht dokumentiert, deshalb wird zusätzlich mit 100 gerechnet,
     und es gilt das strengere Ergebnis.
3. **P2-8 Nachbarn:** Das Ensemble hat keine einzelne Hauptzahl. Geprüft werden deshalb die vorab genannten Zahlen
   Schwankungsziel 0,4 und 0,6 (statt 0,5) sowie Höchstanteil 0,4 und 0,6 (statt 0,5). Es sind 4 Läufe, alle zählen
   als Versuche.
4. **P2-9 Prüfmenge X:** dieselbe Variante unverändert auf ETH, LTC und XRP.
   - Bestanden, wenn P2-2 und P2-3 **gepoolt** über die drei Werte erfüllt sind (gleich gewichtete Tagesrendite,
     Holm-korrigiert) und mindestens 2 von 3 Werten einzeln einen besseren Sharpe als Buy-and-hold haben.
   - Phasen: 2018–2020 und 2021–heute.
5. **Vorwärtstest BTC:** 12 Monate ab Freigabe, ausgewertet erst am Ende. Er entscheidet zwischen „vorläufig“ und
   „belastbar“, falls X allein nicht reicht.
6. **Abbruch:** bei der ersten nicht bestandenen Hürde. Bei P2-1 wird „nicht ausreichend bewertbar“ dokumentiert, ohne
   weitere Rechnung.

Hauptvergleiche gesamt für Holm:
- BTC: 2 Vergleiche (Buy-and-hold, gleiche Quote) und der Mittelwert.
- X gepoolt: 2 Vergleiche und der Mittelwert.
- Zusammen 6 p-Werte.

## Was das Ergebnis bedeuten würde

- **Ehrliche Erwartung:** Bei 50 % Höchstanteil wird Strategie A im Bullenmarkt deutlich weniger verdienen als
  Buy-and-hold. Ein besserer Sharpe ist möglich, weil Rückgänge abgefedert werden. Er ist aber nicht sicher.
- **Wenn P2-3 scheitert,** ist Strategie A vor allem eine Risikobegrenzung und keine Quelle eines eigenen Vorteils. Das
  wäre ebenfalls ein wichtiges Ergebnis, auch für die Frage, ob der Paper-Betrieb weiterlaufen soll.
- An der Live- oder Paper-Konfiguration ändert das Ergebnis nichts, solange du nichts anderes entscheidest.

## Benötigte Freigaben

1. Prüfrahmen P2 (`forschung/PRUEFRAHMEN_P2.md`)
2. dieser Prüfplan
3. Laden der Tageskerzen BTC, ETH, LTC und XRP über einen neuen manuellen Workflow
