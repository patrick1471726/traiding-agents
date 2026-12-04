# Machbarkeit neuer Datenarten (nur Recherche, keine Daten geladen)

Stand 04.12.2026. Prüfkriterium ist, ob es **Point-in-Time-Stände** gibt: Werte, wie sie *damals* bekannt waren. Ohne sie
enthält jeder Backtest Vorgriff (Look-ahead), weil Datenreihen nachträglich revidiert werden.

| Datenart | Quelle (Beispiel) | Point-in-Time? | Historie | Einschätzung |
|---|---|---|---|---|
| Makro: Zinsen, Inflation, Beschäftigung, BIP | FRED / **ALFRED** (St. Louis Fed) | **ja**: ALFRED speichert jede Veröffentlichung (Vintage), abrufbar per API | je Reihe unterschiedlich, für BTC-Zeitraum ausreichend | **fair prüfbar**, sofern Vintages verwendet werden. Effekt auf BTC-Tagesrenditen ist vorab unklar |
| On-Chain (Börsenbestände, Entitäten, Adressen) | Glassnode | **nur teilweise**: Point-in-Time-Varianten werden laut Glassnode erst seit Juli 2025 für alle Kennzahlen geführt, ältere Werte sind revidiert | Point-in-Time-Historie kurz | historische Tests **verzerrt**. Glassnode berichtet selbst, dass eine einfache Börsenbestandsstrategie mit Point-in-Time-Daten deutlich schlechter abschneidet (Herstellerangabe, nicht unabhängig geprüft). Bezahlter Tarif nötig |
| Optionen, implizite Volatilität (DVOL) | Deribit über Tardis bzw. Amberdata | Marktdaten, keine Revision | DVOL ab etwa April/Mai 2021, Optionsrohdaten ab 2018/2019 (je nach Anbieter) | technisch fair, aber nur rund 5,5 Jahre. Laut Teststärke-Analyse reicht das nur für große Effekte. Kostenpflichtig |
| Funding | Börsen-API | keine Revision | Jahre | siehe H-010: verfügbar, historische BTC-Prüfung nur eingeschränkt fair. Prospektiv in H-009 Teil F vorgesehen |
| Open Interest, Liquidationen | Börsen-API, Datenhändler | Marktdaten | Bei Binance liefert die offene API für Open-Interest-Historie nach meinem Kenntnisstand nur einen kurzen Zeitraum. **Nicht verifiziert**, vor einem Prüfplan zu klären | Langhistorie meist nur über kostenpflichtige Anbieter |
| Orderbuch | Tardis u. a. | Rohdaten | Jahre, sehr groß | für Tagesstrategien wenig relevant. Ohne Ausführungssimulation mit Warteschlangenposition nicht ehrlich nutzbar (vgl. H-004) |
| ETF-Flüsse | Emittenten, Datenhändler | meist ohne Revision | erst seit 01/2024 | zu kurz für eine Prüfung |

## Folgerungen

1. **Die einzige neue Datenart, die historisch fair und kostenlos prüfbar ist, ist Makro über ALFRED-Vintages.** Ein
   Prüfplan muss die Vintage-Logik vorschreiben: Wert am Tag t = letzte Veröffentlichung vor t.
2. **On-Chain-Backtests vor 2025 sind wegen Revisionen nicht vertrauenswürdig.** Das gilt auch für veröffentlichte
   Erfolgsgeschichten. Fair ist nur ein prospektiver Test mit Point-in-Time-Daten.
3. **Für Optionen und Open Interest** gibt es zu kurze Historie oder Kosten. Ihr Ziel ist zudem verbraucht: BTC ist
   bekannt.
4. Jede dieser Prüfungen braucht laut den geltenden Vorgaben einen freigegebenen Prüfplan und eine Freigabe zur
   Datenerhebung.

## Quellen

- [ALFRED-Hilfe, St. Louis Fed](https://alfred.stlouisfed.org/help)
- [Data Revisions with FRED](https://www.stlouisfed.org/publications/page-one-economics/2022/08/01/data-revisions-with-fred)
- [FRED API: ALFRED und Echtzeitperioden](https://fred.stlouisfed.org/docs/api/fred/alfred.html)
- [Glassnode: Introducing Point-in-Time Data](https://insights.glassnode.com/introducing-point-in-time-data)
- [Glassnode: Why use Point-in-Time Data](https://insights.glassnode.com/why-use-point-in-time-data)
- [Glassnode Docs: Point-in-Time Metrics](https://docs.glassnode.com/data/point-in-time-metrics)
- [Tardis: Deribit Historical Data](https://docs.tardis.dev/historical-data-details/deribit)
- [Amberdata: Volatility Index](https://docs.amberdata.io/docs/volatility-index)
