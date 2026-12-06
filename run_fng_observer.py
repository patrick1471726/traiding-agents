"""Fear-&-Greed-Beobachter: schreibt den Tageswert des "Crypto Fear and Greed
Index" (Quelle: alternative.me) mit. Er handelt NICHT und kein Bot liest die
Datei. Bewusst ohne Bitcoin-Kurs und ohne Renditerechnung (Schutz H-009).
Start: python run_fng_observer.py"""

import csv
import datetime as dt
import os

import requests

URL = "https://api.alternative.me/fng/"
FIELDS = ["index_datum", "wert", "einstufung", "abgerufen_utc"]


def parse(payload, now):
    """Prüft die Antwort streng und gibt eine Zeile zurück, sonst ValueError."""
    try:
        item = payload["data"][0]
        value = int(item["value"])
        label = str(item["value_classification"]).strip()
        day = dt.datetime.fromtimestamp(int(item["timestamp"]), dt.timezone.utc).date()
    except (KeyError, IndexError, TypeError, ValueError, OverflowError, OSError) as e:
        raise ValueError(f"unerwartete Antwort: {e!r}") from e
    if not 0 <= value <= 100:
        raise ValueError(f"Wert außerhalb 0-100: {value}")
    # Nur bekannte Zeichen übernehmen: fremder Text soll nicht ungeprüft in die CSV.
    if not label or len(label) > 30 or not label.replace(" ", "").isalpha():
        raise ValueError("ungültige Einstufung")
    age = (now.date() - day).days
    if not 0 <= age <= 2:
        raise ValueError(f"Wert veraltet oder aus der Zukunft: {day}")
    return {"index_datum": day.isoformat(), "wert": value, "einstufung": label,
            "abgerufen_utc": now.strftime("%Y-%m-%d %H:%M")}


def append_row(path, row):
    """Hängt an; pro Index-Tag nur eine Zeile (der erste gesehene Wert bleibt)."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    new = not os.path.exists(path)
    if not new:
        with open(path, encoding="utf-8") as f:
            if any(l.startswith(row["index_datum"] + ",") for l in f):
                return False
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, FIELDS)
        if new:
            w.writeheader()
        w.writerow(row)
    return True


def main():
    r = requests.get(URL, timeout=20)
    r.raise_for_status()
    row = parse(r.json(), dt.datetime.now(dt.timezone.utc))
    paper = os.environ.get("PAPER_DIR", "paper")
    added = append_row(os.path.join(paper, "beobachter", "fear_greed.csv"), row)
    print(row, "neu" if added else "schon vorhanden")


if __name__ == "__main__":
    main()
