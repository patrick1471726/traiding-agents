# H-011: Risikoschicht mit mehreren Positionen für die Trendsignale (Entwurf einer Entwicklungsstudie, braucht Freigabe)

Stand 04.12.2026. Status: **Fassung 2, eingefroren vor jeder Rechnung; Durchführung entschieden nach Übertragung durch den
Nutzer (`forschung/berichte/ENTSCHEIDUNG_2026-12-04.md`)**. Abschnitt 7 legt alle Details fest. Danach wird nichts mehr geändert.

## 1. Zweck und ehrliche Einordnung

Dein Ziel verlangt, Stopp, Ziel, Positionsgröße, Risiko je Trade, Hebel und Zahl paralleler Positionen zu testen. Auf
den einzigen dafür verfügbaren Daten (BTC täglich, verbraucht) kann das **nur eine Entwicklungsstudie** sein:
- **Was sie leisten kann:** zeigen, wie empfindlich Rendite, Rückgang und Ruinrisiko auf diese Stellgrößen reagieren,
  und welche Bereiche klar schädlich sind, z. B. Hebel weit über Kelly oder enge Stopps nach Kosten.
- **Was sie nicht leisten kann:** einen Vorteil bestätigen. Jede beste Kombination ist ein Ergebnis innerhalb der
  Stichprobe. Die künstlichen Prüfungen in `forschung/berichte/SIM_STOPP_ZIEL_KUENSTLICH.md` zeigen, dass eine Suche
  über 40 Varianten ohne jeden Effekt einen Sharpe um 0,5 „findet“.
- **Ergebnisstatus höchstens:** „Kandidat für eine vorab festgelegte prospektive Prüfung“. Nie „bestätigt“, nie
  „profitabel“.

## 2. Aufbau

- **Signale (fest, keine Suche):** die 8 Mitglieder von `agents/trend_agent.MEMBERS`. Jedes Mitglied ist eine
  **eigene Teilstrategie mit eigener Position**: Einstieg Long zur Eröffnung nach einem Wechsel auf 1, Ausstieg bei
  Wechsel auf 0, Stopp, Ziel oder Notabschaltung. So entstehen bis zu 8 parallele Positionen mit eigener
  Stopp- und Zielverwaltung.
- **Simulator:** `forschung/sim/multipos.py` (pessimistische Kerzenlogik, Liquidation, Kosten 0,25 % + 0,05 % je
  Seite, Funding bei Hebel > 1 mit vorab festem Satz 0,01 % je 8 h als Annahme, weil keine historischen Funding-Daten
  geladen werden dürfen).
- **Daten:** BTC/USD täglich, Bitstamp, vorhandene Datei `74eff91f…`, 2012–03.12.2026. Gekennzeichnet als **verbraucht**.

## 3. Raster (vorab fest, 3 × 3 × 3 × 3 = 81 Varianten)

| Stellgröße | Werte | Begründung |
|---|---|---|
| Stopp | 4 %, 8 %, 12 % | unter 4 % sind Tageskerzen zu grob (bis 53 % mehrdeutige Ausstiege bei 1 %) |
| Ziel | keins, 2R, 3R | |
| Risiko je Trade | 0,5 %, 1 %, 2 % | Größe = Risiko / Stoppabstand. Offenes Risiko höchstens 8 × Risiko |
| Hebel | 1, 2, 3 | harte Obergrenze 3, Brutto-Hebel höchstens 3. Kein höherer Hebel ohne nachgewiesenen Vorteil (Kelly unter Unsicherheit) |

Fest für alle Varianten:
- Notabschaltung bei 30 % Rückgang;
- Tagesverlustsperre 5 %;
- nur Long.

Short ist ausgeschlossen, weil Short in H-001a schon vor Kosten negativ war.

## 4. Auswertung

1. **Zielgröße:** geometrisches Wachstum (mittleres log-Wachstum pro Jahr) nach Kosten, unter der Nebenbedingung
   größter Rückgang ≤ 30 %.
2. **Benchmarks:**
   - fester Anteil 23 % (Pflicht);
   - Buy-and-hold;
   - Strategie A (bekannt, nur Referenz).
3. **Gegen Überanpassung:**
   - Walk-Forward-Auswahl mit `forschung/sim/walkforward_suche.py`: Training 4 Jahre, Test 1 Jahr, Sperrzone 200 Tage.
     Berichtet wird die Out-of-Sample-Reihe der jeweils gewählten Variante neben dem Bestwert innerhalb der Stichprobe.
   - DSR mit N = 37 + 81 = 118 Versuchen.
   - Nachbarschaft: Gilt der Bestwert auch für alle direkten Rasternachbarn?
4. **Risiko getrennt von Größe:**
   - je Variante mittleres und höchstes offenes Risiko (Summe Verlust bis Stopp);
   - Netto- und Brutto-Exposure;
   - Liquidationen;
   - VaR und CVaR 99 % (historisch und Cornish-Fisher);
   - Ruinwahrscheinlichkeit (Rückgang 50 %, Block-Bootstrap, 3 Jahre).
5. **Anteil mehrdeutiger Ausstiege** je Variante. Ab 5 % ist die Variante als „nicht bewertbar“ markiert.

## 5. Was danach möglich ist

Höchstens ein Vorschlag für eine einzige, vorab festgelegte Variante als zusätzlicher Arm eines prospektiven Vergleichs
nach Art von H-009. Dafür gilt:
- Er braucht eine eigene Freigabe.
- Er läuft nicht im bestehenden Paper-Betrieb.
- Er kostet mindestens 3 Jahre.

## 6. Benötigte Freigaben

1. diese Entwicklungsstudie, einschließlich der Renditeberechnung auf verbrauchten BTC-Tagesdaten;
2. die Zählung der 81 Varianten als zusätzliche Versuche auf BTC täglich (dann ≥ 118).

## 7. Festlegungen für die Durchführung (Fassung 2, vor jeder Rechnung)

| Punkt | Festlegung |
|---|---|
| Daten | `btcusd_1d.csv`, SHA-256 `74eff91f…`, 18.08.2011 bis zur letzten Kerze der Datei. Handel ab der 251. Kerze (Vorlauf 250) |
| Signale | `core.research.sma_trend` (50, 100, 150, 200), `ema_cross` (20/100, 50/200), `donchian` (50/25, 100/50), je zum Tagesschluss |
| Einstieg | Wechsel des Mitglieds von 0 auf 1 am Schluss t → Long-Order zur Eröffnung t+1. Nach Stopp, Ziel oder Ablehnung erst beim nächsten Wechsel wieder |
| Ausstieg | Wechsel von 1 auf 0 am Schluss t → Schließen zur Eröffnung t+1, falls noch offen. Außerdem Stopp, Ziel, Notabschaltung |
| Kosten | `Kosten()`: Gebühr 0,25 %, Slippage 0,05 % je Seite, Wartungsmarge 0,5 % |
| Funding | Hebel 1 = Spot, ohne Funding. Hebel 2 und 3 = Perpetual, Funding fest 0,03 % je Tag auf alle offenen Positionen (Long zahlt). Annahme, keine Messung |
| Limits | 8 Positionen, Risiko je Trade = r, offenes Risiko ≤ 8·r, Brutto-Hebel ≤ 3, Hebel je Position = Variante (≤ 3), Notabschaltung 30 % (dauerhaft), Tagesverlust 5 % |
| Startkapital | 300 |
| Zielfunktion | mittleres log-Wachstum p. a. unter den Varianten mit größtem Rückgang ≤ 30 % |
| Benchmarks | fester Anteil 23 % (Band 5 Prozentpunkte, gleiche Kosten, `h009_auswertung.fester_anteil`, gleicher Zeitraum), Buy-and-hold, Strategie A nur als Referenzzahl aus H-003 |
| Walk-Forward | `walkforward_suche.suche`: Training 1 461, Test 365, Sperrzone 200 Tage. Güte = mittlere log-Tagesrendite, wenn der größte Rückgang im Training ≤ 30 % liegt, sonst −∞ |
| Mehrfachtest | `core.significance.dsr` der besten Variante mit N = 118, Streuung der Sharpe-Werte über die 81 Varianten |
| Risiko | VaR und CVaR 99 % (historisch, Cornish-Fisher), Ruin = Rückgang 50 % in 3 Jahren, Block-Bootstrap 20, 2 000 Pfade, Startwert 2026120601 |
| Nachbarn | alle Varianten, die sich in genau einer Stellgröße um eine Stufe unterscheiden |
| Bewertbarkeit | Anteil mehrdeutiger Ausstiege ≥ 5 % → Variante „nicht bewertbar“ |

**Vorab festgelegtes Urteil:** „**Kandidat**“ nur, wenn alle vier Bedingungen gelten:
1. Die beste Variante hat ein höheres log-Wachstum als der feste Anteil von 23 %.
2. Die Walk-Forward-Reihe hat auf denselben Tagen ein höheres log-Wachstum als der feste Anteil.
3. DSR ≥ 0,95.
4. Alle Nachbarn liegen im log-Wachstum über dem festen Anteil.

Sonst lautet das Urteil „**kein Kandidat**“. Auch ein Kandidat ist **nicht bestätigt**.
