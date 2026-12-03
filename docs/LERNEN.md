# Was wir aus den beiden alten Konten gelernt haben

Die alten Konten (normales Short-Konto und Hebelkonto, Scalp-Logik) wurden am 2026-12-03 beendet und archiviert (Branch `paper-archiv-2026-12-03`). Der Code für die Scalp-Logik wurde entfernt. Die Erkenntnisse bleiben:

1. **Kosten entscheiden.** Gebühr 0,25 % + Slippage 0,05 % pro Seite (~0,3 %, ~0,6 % je Hin- und Rückweg). Kleine Kursschwankungen unter ~1 % bringen nach Kosten keinen Gewinn. Minutenhandel verliert damit systematisch. Der Risk Gate lehnt solche Trades deshalb ab (MIN_REWARD_RISK, COST_ONE_WAY).
2. **Hebel ändert den Erwartungswert nicht.** Hebel 10 vergrößert Gewinne und Verluste gleich stark, die Gebühren werden relativ größer, und die Liquidation liegt bei ca. 8,5 % Gegenbewegung. Deshalb: Stop-Loss Pflicht, Marge max. 5 %, Risiko pro Trade 1,5 %.
3. **Short und Long brauchen Regime-Logik.** Im Prüfzeitraum fiel Bitcoin um 39 %; ein einfacher Trend-Mix mit Volatilitätsskalierung vermeidet Verluste, verdient aber nicht zuverlässig.
4. **Rückprüfung der neuen Engine:** kein nachweisbarer Vorteil (OOS Profitfaktor 0,97, Zufallstest p=0,32). Nichts hochskalieren, bevor sich im Papierhandel ein Vorteil zeigt.
5. **Technische Fallen, die wir hatten:** Vorzeichenfehler bei Short-Gitter, Positionsaufbau-Band, veralteter paper-state-Abruf (mit `+paper-state:refs/remotes/origin/paper-state` holen), Look-ahead bei höheren Zeiteinheiten (nur nach Kerzenschluss verwenden).
6. **Betrieb:** Nachtbetrieb als 335-Minuten-Schleife mit Zustand auf `paper-state` (alle 10 Minuten), nur bei öffentlichem Repo kostenlos.
