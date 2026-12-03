"""Schwankungshandel (nur Simulation): sehr viele kleine Trades um die Trend-Zielposition.
WICHTIG: Jeder Trade kostet ca. 0,3 % (Gebühr + Preisabweichung). Ein Raster-Gewinn unter ca. 0,6 % je Runde
wird von den Kosten aufgefressen. Das Verfahren ist ein Experiment, kein erwiesener Vorteil."""

LIMIT, STEP, BAND = 0.5, 0.05, 0.15   # höchstens 50 % Anteil, 5 % je Trade, Raster höchstens 15 % unter Ziel
MOVE_MAIN = 0.002                     # Kursbewegung, ab der das Konto einen Rasterschritt macht (0,2 %)
TP_HEBEL, RE_HEBEL = 0.003, 0.002     # Hebel-Konto: Gewinn mitnehmen ab 0,3 %, Wiedereinstieg nach 0,2 % Gegenbewegung


def main_tick(acc, st, price, want, move=MOVE_MAIN, when=""):
    """Ein Prüfschritt für das normale Konto. Höchstens ein Trade. st['ref'] = Bezugskurs. Gibt Liste der Trades."""
    cur = acc.position(price)
    ref = st.get("ref") or price
    st["ref"] = ref

    def go(target):
        target = max(-LIMIT, min(LIMIT, target))
        if abs(target - cur) <= 0.002:
            return []
        t = acc.rebalance(target, price, when)
        if t:
            st["ref"] = price
            return [t]
        return []

    if abs(want) < 1e-9:                                   # Notbremse oder kein Signal: nur Richtung 0
        return go(cur - max(-STEP, min(STEP, cur))) if abs(cur) > 0.002 else []
    s = 1 if want > 0 else -1
    dev = (cur - want) * (-s)                              # >0: weniger Risiko als Ziel
    if dev < -0.002:
        return go(cur - s * min(STEP, -dev))               # zu viel Risiko: Schritt zum Ziel
    if dev <= 0.002:
        st["built"] = True
    if dev > (BAND if st.get("built") else 0.0) + 0.002:
        return go(cur + s * min(STEP, dev))                # zu wenig Risiko: Schritt zum Ziel
    fav = s * (price / ref - 1)                           # >0: Kurs läuft für uns
    if fav >= move and dev + STEP <= BAND + 0.002:
        return go(cur - s * STEP)                          # Gewinn mitnehmen
    if fav <= -move and dev >= STEP - 0.002:
        return go(cur + s * STEP)                          # Gegenbewegung: wieder aufbauen
    if dev <= 0.002:                                       # voll aufgebaut: Bezug dem Extrem nachführen
        st["ref"] = max(ref, price) if s < 0 else min(ref, price)
    return []


def hebel_tick(acc, st, price, sig, ts, tp=TP_HEBEL, re=RE_HEBEL, share=0.05, cooldown_h=24, now_ts=0.0):
    """Ein Prüfschritt für das Hebel-Konto. Stopp/Liquidation zuerst, dann Gewinn mitnehmen, dann Wiedereinstieg."""
    from run_leverage import manage_candle, margin_share
    events = []
    c = {"open": price, "high": price, "low": price}
    ev = manage_candle(acc, c, ts)
    if ev:
        events.append(ev)
        if ev["pnl"] < 0:
            st["consec_losses"] = st.get("consec_losses", 0) + 1
            st["cooldown_until"] = now_ts + cooldown_h * 3600
        else:
            st["consec_losses"] = 0
        st["last_exit"], st["exit_side"] = price, 1 if ev["side"] == "LONG" else -1
        return events
    p = acc.pos
    if p:
        if p["side"] * (price / p["entry"] - 1) >= tp:
            ev = acc.close(price, "GEWINN", ts)
            if ev:
                events.append(ev)
                st["consec_losses"] = 0 if ev["pnl"] >= 0 else st.get("consec_losses", 0) + 1
                st["last_exit"], st["exit_side"] = price, p["side"]
        return events
    if now_ts < st.get("cooldown_until", 0.0) or not sig or acc.equity(price) <= 1.0:
        return events
    le, es = st.get("last_exit"), st.get("exit_side")
    if le and es == sig:
        back = (price >= le * (1 + re)) if sig == -1 else (price <= le * (1 - re))
        if not back:
            return events
    m = acc.equity(price) * margin_share(st.get("consec_losses", 0))
    ev = acc.open(sig, min(m, acc.cash * 0.95), price, ts)
    if ev:
        acc.pos["best"] = acc.pos["entry"]
        acc.pos["opened_ts"] = now_ts
        events.append(ev)
    return events
