# Zentraler Forschungsplan

Stand 04.12.2026. Dieser Plan ordnet das langfristige Ziel (robustes, wissenschaftlich geprüftes BTC-Handelssystem) den
geltenden Grenzen zu. Er wird je Zyklus fortgeschrieben, ältere Einträge bleiben erhalten. Fortschritt und nächste
Aufgabe stehen in `forschung/FORTSCHRITT.md`.

## Geltende Grenzen (unverändert, bis du sie ausdrücklich änderst)

- Keine Renditeberechnung für eine neue Hypothese ohne einen von dir freigegebenen Prüfplan.
- Keine Datenerhebung ohne Freigabe.
- Der Tresor bleibt geschlossen.
- ETH, LTC und XRP bleiben unangetastet.
- Keine Änderung an Paper, Live, Risiko oder `main`, keine Merges.
- Keine echten Orders.
- BTC-Tagesdaten sind verbraucht. Jede künftige Bewertung zählt mindestens 118 Versuche (37 + 81 aus H-011).
- Der feste Anteil von 23 % ist Pflicht-Benchmark für Tagesstrategien.

## Arbeitspakete

### A – ohne Freigabe möglich (Werkzeuge, nur künstliche Daten)

| Nr. | Aufgabe | Status |
|---|---|---|
| A1 | Projektanalyse | erledigt: `berichte/PROJEKTANALYSE_2026-12-04.md` |
| A2 | Simulator für mehrere Positionen. Er bildet ab: Long und Short parallel, Stopp, Ziel, Trailing, Haltedauer, Größe aus Risiko, isolierte Margin mit Liquidation, Funding, Gebühren, Slippage, Notabschaltung, Tagesverlustsperre, Duplikat- und Ausfallschutz, kein Vorgriff | erledigt: `sim/multipos.py`, 23 Tests |
| A3 | Quant-Werkzeuge: Kennzahlen, Kelly unter Unsicherheit, VaR/CVaR, GARCH(1,1), Volatilitätsziel, Risk Parity, Markowitz, Ruin, Liquidationsabstand | erledigt: `sim/risiko.py`, 11 Tests |
| A4 | Teststärke-Analyse für Sharpe-Unterschiede | erledigt: `code/teststaerke.py`, Ergebnis in `ergebnisse/teststaerke.json` |
| A5 | Plausibilitätsprüfung Stopp und Ziel auf künstlichen Kursen | erledigt: `berichte/SIM_STOPP_ZIEL_KUENSTLICH.md` |
| A6 | Walk-Forward-Gerüst mit Bereinigung („purging“) und Sperrzone („embargo“). Dazu der Nachweis auf künstlichen Daten mit eingebautem Effekt bekannter Größe, dass eine Suche ohne Effekt nichts findet | erledigt: `sim/walkforward_suche.py`, 5 Tests, Bericht Abschnitt 3 in `berichte/SIM_STOPP_ZIEL_KUENSTLICH.md` |
| A7 | Prüfung der Bootstrap-Tests mit dicken Rändern (t-verteilt, GARCH-Pfade). Gemessen werden tatsächliches Niveau und Teststärke | erledigt: Niveau 4,0–5,75 % (Soll 5 %), `code/niveau_bootstrap.py` |
| A8 | Paper-Simulator: Simulation des Tagesablaufs mit Ausfällen (fehlende Kerze, verspätete Daten, abgelehnte Order) und Notabschaltung, getrennt vom bestehenden Paper-Betrieb | erledigt: Daten- und Schnittstellenausfall, Zustand speichern und laden, Wiederanlauf ohne doppelte Ausführung (23 Tests) |

### B – nur mit deiner Freigabe (Prüfplan-Entwürfe, keine Rechnung vorher)

| Nr. | Hypothese | Daten | Warum sinnvoll | Haupt-Risiko |
|---|---|---|---|---|
| B1 | **H-008**: Trendfilter allein auf ETH, LTC und XRP gegen den festen Anteil | ETH/LTC/XRP täglich, einmalig | einzige unberührte historische Daten | Teststärke (Abschnitt 4 der Projektanalyse). Einmaliger Verbrauch |
| B2 | **H-009**: Vorwärtsvergleich ab 05.12.2026 | künftige Daten | vollständig unabhängig | sehr langsam, geringe Teststärke |
| B3 | **H-011 – erledigt 04.12.2026, kein Kandidat** (`forschung/berichte/H-011_ergebnis.md`): Risikoschicht für Strategie A mit mehreren Positionen und Stopp/Ziel, **nur** als Entwicklungsstudie auf verbrauchten BTC-Daten, ausdrücklich ohne Anspruch auf Bestätigung. Danach prospektiv in H-009-Form | BTC täglich (verbraucht) | Zielwunsch Parameter. Zeigt die Spannweite und Empfindlichkeit, nicht einen Vorteil | Ergebnisse sind innerhalb der Stichprobe. Versuchszahl ≥ 37 plus Rastergröße |
| B4 | Makro, On-Chain, Optionen, Orderbuch (Machbarkeit: `berichte/DATENQUELLEN_MACHBARKEIT.md`; fair historisch prüfbar nur Makro über ALFRED-Vintages) | neue Quellen | neue Information | historische Verfügbarkeit oft nur ab Erfassungsbeginn oder mit Nachträgen (Revisionen). Lizenz. Nur prospektiv voll fair (vgl. H-010) |
| B5 | Maschinelles Lernen | wie B1 bis B4 | nur, wenn es einfache Benchmarks schlägt | höchste Überanpassungsgefahr bei rund 5 000 Tagesbeobachtungen |

### C – mit den erlaubten Mitteln nicht ehrlich prüfbar

| Thema | Grund |
|---|---|
| Limit-Orders und Füllquoten (H-004) | aus OHLC-Kerzen nicht simulierbar, echte Orders ausgeschlossen |
| Kurzfristige Umkehr (H-005) | Testfenster verbraucht, der Tresor (91 Tage) reicht nicht |
| Bestätigung jeder Optimierung auf BTC 2011–2026 | Daten verbraucht |
| Orderbuch-Strategien historisch | keine zeitgenössischen Daten im Projekt |

## Reihenfolge

1. A1–A8 erledigt.
2. B3 (H-011) durchgeführt nach Übertragung der Entscheidung: kein Kandidat. B1 (H-008) prüft damit nur den Trendfilter allein.
3. Danach nur nach Freigabe rechnen, je Hypothese ein Lauf und Bericht.

## Abbruchkriterien gegen Endlosschleifen

- Eine widerlegte Hypothese wird nicht in Varianten auf denselben Daten wiederholt.
- Ein Arbeitspaket der Gruppe A wird abgeschlossen, sobald die Tests grün sind und der Bericht steht. Kein weiteres
  Feilen ohne neue Frage.
