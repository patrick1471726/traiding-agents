# H-011: Risikoschicht mit mehreren Positionen für die Trendsignale (Entwurf einer Entwicklungsstudie, braucht Freigabe)

Stand 04.12.2026. Status: **Entwurf, nicht freigegeben, keine Rendite berechnet**.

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
