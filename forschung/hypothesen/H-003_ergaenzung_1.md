# H-003, Ergänzung 1: Prüfmenge, Vorwärtstest, Datenrollen

Stand 04.12.2026. Diese Ergänzung **präzisiert** den Prüfplan `H-003_strategie_a.md` und geht ihm bei Widersprüchen vor.
Sie macht nichts lockerer. Noch sind keine Daten geladen und keine Tests gelaufen.

## 1. Wie ETH, LTC und XRP mit der unveränderten Strategie A geprüft werden

- **Gleicher Code, gleiche Parameter.** Es läuft `core/bot_backtest.py` mit `TradingBot()` und den Live-Einstellungen
  aus `config.py`. Geändert wird nur die Eingabe: die Tageskerzen des jeweiligen Werts statt BTC.
- **Die Regeln passen ohne Änderung auf andere Werte:**
  - Alle 8 Trendsignale vergleichen den Kurs nur mit dem eigenen Verlauf (Durchschnitte, Hochs und Tiefs).
  - Das Schwankungsziel und die Notbremse rechnen mit prozentualen Tagesrenditen.
  - Die absolute Preishöhe spielt keine Rolle.
- **Folge der unveränderten Regel:** Bei Werten mit höherer Schwankung als BTC fällt der Anteil kleiner aus, weil das
  Ziel bei 50 % pro Jahr bleibt. Das ist Teil der Strategie und wird nicht angepasst.
- **Ein eigenes Konto je Wert:** gleiches Startkapital, Höchstanteil 50 %, Band, Kauf- und Verkaufsschritt sowie
  Notabschaltung bei 30 % Rückgang. Zwischen den Konten fließt kein Geld.
- **Kosten wie bei BTC:** 0,25 % Gebühr und 0,05 % Slippage je Seite. Nur Long, keine Leihe.
  - Einschränkung: Bei kleineren Werten kann die Slippage höher sein. Ausgewiesen wird deshalb zusätzlich der
    Kostenstress × 2 aus P2-5, der ohnehin Pflicht ist.
- **Benchmarks je Wert:** Buy-and-hold desselben Werts sowie gleiche mittlere Quote ohne Timing und Zufallstiming auf
  denselben Tagen.
- **Gepoolt:** die gleich gewichtete Tagesrendite der drei Konten. Darauf laufen P2-2 und P2-3, Holm-korrigiert.
  Zusätzlich müssen mindestens 2 der 3 Werte einzeln einen besseren Sharpe als ihr Buy-and-hold haben.
- **Zeitraum je Wert:**
  - Die Strategie braucht 250 Tage Vorlauf.
  - Ausgewertet wird von **max(01.01.2018; erste Bitstamp-Kerze + 250 Tage)** bis **04.12.2026**. Spätere Kerzen
    werden abgeschnitten, auch wenn sie beim Laden schon vorliegen.
  - Hat ein Wert dadurch weniger als 3 Jahre Prüfzeitraum, wird er nach P2-1 als „nicht ausreichend bewertbar“
    ausgeschlossen. Die Liste wird nicht ergänzt.
- **Währung:** USD (Bitstamp), der Paper-Betrieb rechnet in EUR. Das ist für Sharpe-Vergleiche unerheblich und wird als
  Einschränkung vermerkt.

## 2. Vorwärtstest

- **Er ist nicht historisch verfügbar, sondern beginnt erst.** Gemeint ist der Zeitraum **05.12.2026 bis 04.12.2027**:
  365 Tageskerzen BTC/USD von Bitstamp, die es heute noch nicht gibt.
- Ausgewertet wird **einmal am Ende**. Dazwischen gibt es keine Zwischenauswertung.
- **Korrektur zum Prüfplan:** P2-1 verlangt mindestens 3 Jahre je Prüfmenge. 12 Monate allein können deshalb **keinen
  Status begründen**. Abschnitt 5 des Prüfplans („Vorwärtstest entscheidet zwischen vorläufig und belastbar“) wird
  ersetzt durch:
  - Der Status von H-003 wird allein durch BTC (P2-1 bis P2-8) und die Prüfmenge X (P2-9) bestimmt.
  - Der Vorwärtstest ist eine **nachgelagerte Plausibilitätsprüfung**. Liegt dort die Nettoerwartung unter null und
    der Sharpe unter Buy-and-hold, wird das dokumentiert und der Status „belastbar“ auf „unter Beobachtung“
    zurückgestuft. Er kann den Status **nicht anheben**.
- Der laufende Paper-Betrieb von Strategie A auf Bitvavo wird **nicht** als Vorwärtstest gewertet, weil er andere Daten
  und eine andere Ausführung nutzt. Er wird höchstens getrennt berichtet.

## 3. Rolle der Daten

| Rolle | Daten | Stand | Verwendung in H-003 |
|---|---|---|---|
| **Entwicklung** | BTC/USD Bitstamp täglich 2012–2020 | schon verwendet (Entwurf von Strategie A) | keine Entwicklung in H-003, die Strategie ist fest. Läuft nur als Teil von Stufe A mit |
| **Validierung (nicht unabhängig)** | BTC/USD Bitstamp täglich 2012 bis 04.12.2026 | 2021–2026 im alten Forschungsskript schon ausgewertet | Stufe A: P2-1 bis P2-8. Wird als „nicht unabhängig“ gekennzeichnet |
| **Endgültige Prüfung** | ETH, LTC, XRP (USD, Bitstamp) täglich bis 04.12.2026 | im Projekt nie geladen | Stufe B: P2-9, **ein** Blick |
| **Nachgelagerte Plausibilität** | BTC/USD 05.12.2026 bis 04.12.2027 | existiert noch nicht | Stufe C, nach 12 Monaten |
| **Nicht verwendet** | Bitvavo 15m inklusive Tresor (04.09.–04.12.2026) | Tresor nie geöffnet | bleibt für Intraday-Hypothesen reserviert |

**Reihenfolge und Unantastbarkeit:**
1. **Stufe A:** Nur BTC wird geladen und ausgewertet.
2. **Stufe B:** ETH, LTC und XRP werden **erst geladen, wenn Stufe A vollständig bestanden ist**. Scheitert Stufe A,
   werden sie nicht abgerufen und bleiben für spätere Hypothesen unberührt.
3. **Stufe C:** frühestens am 05.12.2027.

Die Datenabrufe für Stufe A und Stufe B sind getrennte manuelle Workflow-Läufe. Jede Prüfsumme wird festgehalten.

## 4. Was offen bleibt

- Den Handelsbeginn von ETH, LTC und XRP bei Bitstamp habe ich nicht verifiziert. Er bestimmt nur, ob Abschnitt 1 einen
  Wert wegen zu kurzer Historie ausschließt, und wird beim Laden in Stufe B protokolliert.
- Den Datenabruf für Stufe A (nur BTC) starte ich erst nach deiner Freigabe dieser Ergänzung.
