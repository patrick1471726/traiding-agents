# H-009 Freigabe und Aktivierung (04.12.2026)

## Freigabe

- **Auftrag des Nutzers (Chat, 04.12.2026):** „mach alles selbst“. Das war die Antwort auf die Liste der Schritte:
  H-009 freigeben, Funding-Erfassung einrichten, `main` schützen.
- **Freigegeben, unverändert:**
  - Hauptplan `forschung/hypothesen/H-009_vorwaertstest.md`, Fassung 4;
  - Ergänzung `forschung/hypothesen/H-009_ergaenzung_funding.md`, Fassung 5.
- **Freigabe-Commit** im Sinne von Hauptplan Abschnitt 2 („Code-Stand“): der Commit, der diese Datei einführt, auf
  Branch `research/forschung`. Ausgewertet wird 2029 in einem Worktree dieses Commits.
- **Prüfzeitraum:** 05.12.2026 bis 04.12.2029 (1 096 Tage). Die Stichtag-Regel ist erfüllt: Die Freigabe liegt vor dem
  05.12.2026, und keine Kerze ab diesem Tag wurde angesehen.
- **Nächste Termine:**
  - frühestens 05.12.2027: 12-Monats-Zwischenstand, nur beschreibend;
  - frühestens 06.12.2029: Endabruf mit `daten.yml` und Auswertung.

Paper, Live, Risikokonfiguration und `main` bleiben unverändert. Es gibt keine Orders.

## Teil F (Funding-Beobachtung): nicht aktiviert

| Schritt | Ergebnis |
|---|---|
| Privates Repository | `patrick1471726/btc-funding-beobachtung` angelegt (privat) |
| Übertragung | `funding_erfassung.py` byte-gleich, SHA-256 `274e1ec5601d00c5b55130439a6c4eb61b0f10717d0804ebbccf03b0f9daf5fb` (Quelle: Commit 66dee8a). `funding.yml`: Inhalt ab `name:` unverändert, nur Kopfkommentar ersetzt |
| Abweichung | Die Aktionen laufen auf den Versions-Tags `@v4`, nicht auf Commit-SHAs: Die Sitzung darf fremde Repositorys nicht lesen, also auch die SHAs von `actions/*` nicht ermitteln. Ohne Aktivierung hat das keine Folge |
| Verbindungstest | manueller Lauf 47449930208, Modus `verbindungstest`: **fehlgeschlagen, HTTP 451** von `fapi.binance.com`. Binance sperrt die GitHub-Server, das ist das vorab benannte Risiko R5 |
| Folge nach Plan (Ergänzung F, Abschnitt 9.5) | **keine Aktivierung**. `BEOBACHTUNGSBEGINN` bleibt leer. Der Workflow ist deaktiviert (`disabled_manually`), damit keine täglichen Fehlläufe entstehen |

Ein anderer Datenanbieter (z. B. Bybit oder OKX) oder ein anderer Ausführungsort für den Abruf wäre eine **inhaltliche
Änderung von Teil F** und bräuchte eine neue Fassung. Der Hauptvergleich ist davon nicht betroffen. Teil F war nur eine
Ergänzung.

## Nicht umsetzbar aus dieser Sitzung

**Ruleset „Protect Main Branch“ im Handels-Repository:** Das Ändern wurde von der GitHub-Verbindung dieser Sitzung
abgelehnt (HTTP 403: Schreibzugriff auf diesen API-Pfad nicht erlaubt). Das muss der Nutzer selbst einstellen:
- Settings → Rules → Rulesets → „Protect Main Branch“;
- Target: „Default branch“;
- Enforcement: „Active“.

Die Regel sperrt nur Löschen und Force-Push auf `main`. Kein Workflow pusht nach `main`.

## Nachtrag 05.12.2026: Schutz des Prüfzeitraums vor automatischen Auswertungen

**Befund:** Der Workflow „Forschung“ (`.github/workflows/research.yml`) startete bei jedem Push auf `research/**`. Bei
jedem Lauf:
- lud er die BTC-Tageshistorie von Bitstamp bis zum aktuellen Tag (`fetch_history_daily("btcusd", start="2011-08-01")`);
- rechnete er Backtests, unter anderem für Strategie A;
- legte er die Ergebnisse öffentlich auf Branch `ergebnisse` ab.

Ab dem 06.12.2026 hätte jeder Push Kerzen des Prüfzeitraums ausgewertet. Das widerspricht der Stichtag-Regel.

**Maßnahmen:**

| Zeit (UTC) | Maßnahme |
|---|---|
| 05.12.2026 00:16 | Laufenden Lauf 47452639277 abgebrochen (gestartet 00:12 durch Push 0219b41). Er konnte höchstens die **angebrochene** Kerze des 05.12.2026 laden (≤ 16 Minuten). Eine abgeschlossene Kerze des Prüfzeitraums gab es noch nicht. Den Branch `ergebnisse` habe ich nicht angesehen |
| 05.12.2026 | Commit 245974d: Push-Auslöser auf `research/forschung` entfernt, nur noch manueller Start. Bei Push-Ereignissen verwendet GitHub die Workflow-Datei des gepushten Commits, daher wirkt die Änderung für diesen Branch. `main` und Paper sind unverändert |

**Bewertung:** Die Stichtag-Regel ist eingehalten. Ausgewertet wurden keine abgeschlossenen Kerzen ab 05.12.2026, und
niemand hat Ergebnisse dazu angesehen.

**Hinweise für dich:**
- Die anderen `research/*`-Branches enthalten den alten Auslöser. Er greift nur, wenn auf sie gepusht wird. Bitte bis
  2029 nicht auf sie pushen, auch nicht `research/system-v1`.
- Den Workflow „Forschung“ vor dem 06.12.2029 nicht von Hand starten.
- Der Paper-Betrieb auf `main` handelt Strategie A naturgemäß mit aktuellen Kursen. Das gehört zum Betrieb und ist
  keine Auswertung. Die Paper-Berichte sollten bis 2029 nicht als Leistungsvergleich zwischen A und dem festen Anteil
  gelesen werden.
