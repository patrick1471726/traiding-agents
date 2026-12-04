"""H-009 Teil F: Berechnung der Funding-Größen (reine Rechnung, kein Netzwerk, kein Bezug zu Bot, Paper oder Live).

Festlegung: forschung/hypothesen/H-009_ergaenzung_funding.md (Fassung 5), Abschnitte 4 bis 6.
- Tageswert F_d = Summe aller Abrechnungen mit Nominalzeit im UTC-Tag d, nur bei vollständigem Raster, sonst NaN.
- Signal S_t = Mittel der GÜLTIGEN F_d, d = t-30 ... t-1, geteilt durch die Zahl der gültigen Tage (nicht durch 30),
  nur bei mindestens 27 gültigen Tagen, sonst NaN. Fehlende Tage werden weder als null gezählt noch hochgerechnet.
- Zustand: erhöht S_t > 0,0006; negativ S_t < 0; sonst normal; ohne S_t kein Zustand.
"""

import math

import pandas as pd

SCHWELLE_ERHOEHT = 0.0006          # je Tag, doppelter Basiswert (0,01 % je 8 h × 3)
FENSTER = 30                       # Tage t-30 ... t-1
MIN_GUELTIG = 27                   # gültige Tageswerte im Fenster
TRENNUNG = 30                      # definierte, nicht erhöhte Tage zwischen getrennten Episoden
INTERVALLE = (1, 2, 4, 8)          # erlaubte Abrechnungsintervalle in Stunden
STANDARD_INTERVALL = 8


def nominalzeit(ms):
    """fundingTime (ms, UTC) auf die volle Minute gerundet."""
    return pd.Timestamp(int(ms), unit="ms", tz="UTC").round("min")


def _raster(tag, h):
    t0 = pd.Timestamp(tag, tz="UTC")
    return [t0 + pd.Timedelta(hours=h * k) for k in range(24 // h)]


def tageswerte(abrechnungen, tage, intervall_info=None):
    """abrechnungen: Folge von (fundingTime_ms, rate) in Abrufreihenfolge. Doppelte fundingTime: erster Wert gilt.
    tage: Liste von Datumsangaben (YYYY-MM-DD). intervall_info: {tag: Stunden} aus fundingInfo, sonst Standard 8 h.
    Ergebnis je Tag: F (NaN, wenn unvollständig), n, intervall, vollstaendig, abweichung, doppelt."""
    gesehen, doppelt = {}, set()
    for ms, rate in abrechnungen:
        ms, rate = int(ms), float(rate)
        if ms in gesehen:
            if gesehen[ms] != rate:
                doppelt.add(nominalzeit(ms).strftime("%Y-%m-%d"))
            continue
        gesehen[ms] = rate
    je_tag = {}
    for ms, rate in gesehen.items():
        n = nominalzeit(ms)
        je_tag.setdefault(n.strftime("%Y-%m-%d"), []).append((n, rate))
    zeilen = []
    for tag in tage:
        tag = str(pd.Timestamp(tag).date())
        werte = sorted(je_tag.get(tag, []))
        zeiten = [z for z, _ in werte]
        h = int((intervall_info or {}).get(tag, STANDARD_INTERVALL))
        voll, abw = False, False
        if len(set(zeiten)) == len(zeiten):
            if zeiten == _raster(tag, h):
                voll = True
            else:
                for h2 in INTERVALLE:
                    if h2 != h and zeiten == _raster(tag, h2):
                        voll, abw, h = True, True, h2
                        break
        f = math.fsum(r for _, r in werte) if voll else float("nan")
        zeilen.append({"tag": tag, "F": f, "n": len(werte), "intervall": h, "vollstaendig": voll,
                       "abweichung": abw, "doppelt": tag in doppelt})
    return pd.DataFrame(zeilen).set_index("tag")


def signal(F):
    """F: Tageswerte (Index Datum, NaN = fehlend). Tage, die im Index fehlen, gelten ebenfalls als fehlend.
    S_t nutzt nur F_{t-30} ... F_{t-1}: Daten eines Tages wirken frühestens auf das Signal des Folgetags."""
    F = pd.Series(F, dtype=float).copy()
    F.index = pd.to_datetime(F.index)
    voll = pd.date_range(F.index.min(), F.index.max() + pd.Timedelta(days=1), freq="D")
    F = F.reindex(voll)
    vorher = F.shift(1)                                       # Tag t sieht nur bis t-1
    summe = vorher.rolling(FENSTER, min_periods=1).sum()       # Summe der gültigen Werte (NaN ausgelassen)
    gueltig = vorher.rolling(FENSTER, min_periods=1).count()
    S = summe / gueltig                                       # Teilung durch die Zahl GÜLTIGER Tage
    S[gueltig < MIN_GUELTIG] = float("nan")
    S.iloc[:FENSTER] = float("nan")                           # erst nach vollem 30-Tage-Fenster
    return S


def zustand(S):
    """'erhoeht', 'negativ', 'normal' oder None (kein Signal). Schwelle unverändert, auch bei fehlenden Tagen."""
    def z(s):
        if s != s:
            return None
        if s > SCHWELLE_ERHOEHT:
            return "erhoeht"
        if s < 0:
            return "negativ"
        return "normal"
    return pd.Series([z(s) for s in S], index=S.index, dtype=object)


def episoden(Z):
    """Getrennte Episoden 'erhoeht': Läufe gehören zusammen, wenn weniger als 30 Tage MIT definiertem, nicht erhöhtem
    Zustand dazwischen liegen. Tage ohne Zustand zählen nicht zur Trennung. Ergebnis: Liste (Beginn, Ende)."""
    eps, beginn, ende, abstand = [], None, None, 0
    for t, z in Z.items():
        if z == "erhoeht":
            if beginn is None:
                beginn = t
            elif abstand >= TRENNUNG:
                eps.append((beginn, ende))
                beginn = t
            ende, abstand = t, 0
        elif z is not None and beginn is not None:
            abstand += 1
    if beginn is not None:
        eps.append((beginn, ende))
    return eps
