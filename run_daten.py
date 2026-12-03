"""Lädt 15-Minuten-Kerzen und speichert sie (für Auswertungen ohne Netzwerk)."""
import os
from config import CONFIG
from core.data import fetch_candles
os.makedirs("results", exist_ok=True)
df = fetch_candles(CONFIG.MARKET, "15m", int(os.environ.get("N_CANDLES", "70000")), pause=0.12)
df.to_csv("results/candles_15m.csv.gz")
print(len(df), df.index[0], df.index[-1])
