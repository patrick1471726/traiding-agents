"""
Manueller Test-Trade mit Spielgeld, getrennt vom Strategie-Konto.
Zeigt die echten Kosten eines Kaufs und Verkaufs zum aktuellen Kurs.
"""

import os

from config import CONFIG
from core.data import fetch_candles
from core.paper_account import PaperAccount


def main():
    df = fetch_candles(CONFIG.MARKET, "1h", 3, include_open=True)
    price = float(df["close"].iloc[-1])             # letzter bekannter Kurs
    t0 = str(df.index[-1])
    acct = PaperAccount(CONFIG.START_CAPITAL, fee=CONFIG.FEE_RATE,
                        slippage=CONFIG.SLIPPAGE_RATE)
    target = CONFIG.BOT_MAX_BUY_STEP                # 5 % des Kontos
    buy = acct.rebalance(target, price, t0)
    eq_after_buy = acct.equity(price)
    sell = acct.rebalance(0.0, price, t0)
    lines = [f"TEST-TRADE (Spielgeld, nicht Teil der Strategie-Ergebnisse)",
             f"Kurs {CONFIG.MARKET}: {price:,.2f} EUR (Stand {t0})",
             f"Kauf:  {buy['qty']:.6f} BTC zu {buy['price']:,.2f} EUR = "
             f"{buy['value']:.2f} EUR, Gebühr {buy['fee']:.2f} EUR",
             f"Konto direkt nach dem Kauf (bewertet zum Kurs): {eq_after_buy:.2f} EUR "
             f"({eq_after_buy - 300:+.2f} EUR)",
             f"Verkauf sofort danach: {sell['qty']:.6f} BTC zu {sell['price']:,.2f} EUR "
             f"= {sell['value']:.2f} EUR, Gebühr {sell['fee']:.2f} EUR",
             f"Ergebnis nach Kauf und Verkauf: Konto {acct.equity(price):.2f} EUR, "
             f"Gewinn/Verlust {acct.equity(price) - 300:+.2f} EUR, "
             f"Gebühren gesamt {acct.fees_paid:.2f} EUR",
             f"Kursbewegung, die nötig wäre, um die Kosten zu decken: "
             f"{(CONFIG.FEE_RATE + CONFIG.SLIPPAGE_RATE) * 2 * 100:.2f} %"]
    text = "\n".join(lines) + "\n"
    print(text)
    os.makedirs("results", exist_ok=True)
    open("results/test_trade.txt", "w", encoding="utf-8").write(text)


if __name__ == "__main__":
    main()
