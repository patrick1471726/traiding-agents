"""Multi-Positions-Simulator (nur Forschung, nur Simulation, keine Orders, keine Börsenanbindung).

Mehrere parallele Long- und Short-Positionen auf einem Wert, jede mit eigenem Stopp, Ziel, Trailing-Stopp, Haltedauer und
Hebel (isolierte Margin). Die Positionsgröße folgt aus dem Risiko je Trade: Verlust beim Stopp inklusive Kosten =
risiko × Kontowert. Risiko und Positionsgröße werden deshalb getrennt ausgewiesen.

Ablauf je Kerze t (Zeitstempel = Eröffnung, OHLC):
  1. Wartende Orders (am Schluss von t−1 erzeugt) werden zur Eröffnung von t ausgeführt oder begründet abgelehnt
     (Duplikat, Schnittstellenausfall, Sperre, Limits, Stopp jenseits der Liquidation, zu wenig Geld).
  2. Jede offene Position wird gegen Hoch und Tief der Kerze geprüft, **pessimistisch**:
     - Kurslücke über den Stopp hinaus: Ausführung zur Eröffnung (bzw. Liquidation, wenn auch diese übersprungen ist);
     - Stopp und Ziel in derselben Kerze: der Stopp zählt (der Kursverlauf innerhalb der Kerze ist unbekannt),
       Grund „STOPP_MEHRDEUTIG“; ein hoher Anteil heißt: Kerzen zu grob für diese Abstände;
     - der Trailing-Stopp rückt erst nach der Kerze nach und gilt ab der nächsten Kerze.
  3. Finanzierung (Funding) je Kerze: Long zahlt bei positivem Satz, Short erhält; gebucht auf die isolierte Margin.
  4. Bewertung zum Schluss. Notabschaltung: Rückgang vom Höchststand ≥ kill_drawdown schließt alles zum Schluss und
     sperrt dauerhaft; Tagesverlust ≥ tagesverlust sperrt neue Orders bis zum nächsten Kalendertag.
  5. Die Strategie sieht nur Kerzen bis einschließlich t und liefert Orders für t+1 (kein Vorgriff). Bei einem
     Datenausfall in t wird sie nicht gefragt (keine neuen Orders); offene Stopps und Ziele gelten weiter.

Zustand: `zustand()` liefert ein JSON-fähiges Abbild, `Simulator.aus_zustand()` lädt es. Ein erneuter `lauf` mit
denselben (oder um neue Kerzen verlängerten) Daten verarbeitet nur Kerzen nach der zuletzt verarbeiteten; Orderkennungen
bleiben gespeichert, ein Wiederanlauf führt also nichts doppelt aus.

Bekannte Vereinfachungen (bewusst konservativ oder offen ausgewiesen):
  - Notabschaltung und Tagesverlust werden zum Kerzenschluss geprüft, nicht innerhalb der Kerze.
  - Füllungen zu Stopp- oder Zielkurs plus Slippage; reale Füllungen bei Sprüngen können schlechter sein.
  - Bei Liquidation geht die gesamte Margin der Position verloren (keine Restauszahlung).
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field, replace
from typing import Callable, Optional

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class Kosten:
    gebuehr: float = 0.0025        # je Seite auf den Nominalwert (wie config.FEE_RATE, Taker)
    slippage: float = 0.0005       # je Seite
    wartungsmarge: float = 0.005   # Anteil des Nominalwerts, ab dem liquidiert wird


@dataclass(frozen=True)
class Limits:
    max_positionen: int = 5
    max_risiko_trade: float = 0.02     # höchstes Risiko je Trade (Anteil Kontowert)
    max_risiko_offen: float = 0.06     # Summe Verlust bis Stopp aller offenen Positionen (konservativ, ohne Verrechnung)
    max_brutto_hebel: float = 3.0      # Summe Nominalwerte / Kontowert
    max_hebel_position: float = 10.0   # harte Obergrenze je Position (keine unbegrenzte Hebelwirkung)
    kill_drawdown: float = 0.25
    tagesverlust: float = 0.05


@dataclass(frozen=True)
class Order:
    id: str                         # eindeutige Kennung; eine zweite Order mit derselben Kennung wird abgelehnt
    seite: int                      # +1 Long, −1 Short
    risiko: float                   # Verlust beim Stopp inkl. Kosten als Anteil des Kontowerts
    stop: float                     # Stoppabstand als Anteil des Einstiegskurses (> 0)
    ziel: Optional[float] = None    # Zielabstand als Anteil (> 0) oder None
    trailing: Optional[float] = None
    hebel: float = 1.0
    max_kerzen: Optional[int] = None
    gruppe: str = ""


@dataclass(frozen=True)
class Schliessen:
    id: str                         # Kennung der zu schließenden Position; Ausführung zur nächsten Eröffnung


@dataclass
class Position:
    id: str
    seite: int
    menge: float
    einstieg: float
    margin: float
    stop: float                     # Kursniveau
    ziel: Optional[float]
    trailing: Optional[float]
    max_kerzen: Optional[int]
    eroeffnet: int                  # Kerzenindex
    gruppe: str
    gebuehren: float = 0.0
    funding: float = 0.0
    bestkurs: float = 0.0
    risiko_betrag: float = 0.0      # geplanter Verlust beim Stopp in Geld (= 1 R)

    def nominal(self, kurs: float) -> float:
        return self.menge * kurs

    def gewinn(self, kurs: float) -> float:
        return self.seite * self.menge * (kurs - self.einstieg)

    def liquidation(self, mm: float) -> float:
        """Kurs, bei dem Margin + Gewinn = Wartungsmarge × Nominal (isolierte Margin)."""
        q, e, m = self.menge, self.einstieg, self.margin
        if self.seite == 1:
            return max(0.0, (q * e - m) / (q * (1 - mm)))
        return (m + q * e) / (q * (1 + mm))

    def risiko_bis_stopp(self, kosten: Kosten) -> float:
        aus = self.stop * (1 - self.seite * kosten.slippage)
        return max(0.0, -self.gewinn(aus) + self.menge * aus * kosten.gebuehr)

    def risiko_bis_stopp_markt(self, kurs: float, kosten: Kosten) -> float:
        """Verlust vom aktuellen Kurs bis zum Stopp (einschließlich Abgabe von Buchgewinnen). Anders als
        risiko_bis_stopp, das vom Einstieg aus misst und bei Stopp über Einstieg 0 ergibt."""
        aus = self.stop * (1 - self.seite * kosten.slippage)
        return max(0.0, self.gewinn(kurs) - self.gewinn(aus) + self.menge * aus * kosten.gebuehr)


@dataclass
class Ergebnis:
    konto: pd.Series
    trades: list
    ablehnungen: list
    ereignisse: list
    offen_am_ende: int = 0
    gebuehren: float = 0.0
    funding: float = 0.0
    risiko_offen: pd.Series = field(default_factory=lambda: pd.Series(dtype=float))
    netto_exposure: pd.Series = field(default_factory=lambda: pd.Series(dtype=float))
    risiko_markt: pd.Series = field(default_factory=lambda: pd.Series(dtype=float))  # Anteil am Konto, ab aktuellem Kurs


Strategie = Callable[[dict], list]


class Simulator:
    def __init__(self, startkapital: float = 300.0, kosten: Kosten = Kosten(), limits: Limits = Limits(),
                 ausfall: Optional[Callable[[int, Order], bool]] = None,
                 datenausfall: Optional[Callable[[int], bool]] = None):
        if startkapital <= 0:
            raise ValueError("Startkapital muss positiv sein")
        self.k, self.lim = kosten, limits
        self.bar = float(startkapital)
        self.pos: list[Position] = []
        self.gesehen: set[str] = set()
        self.ausfall = ausfall
        self.datenausfall = datenausfall    # True: Daten zu t fehlen/veraltet → Strategie wird nicht gefragt
        self.trades, self.ablehnungen, self.ereignisse = [], [], []
        self.gesperrt = False
        self.tag_sperre = None
        self.gebuehren = self.funding = 0.0
        self._z = {"erste_ts": None, "letzte_ts": None, "spitze": None, "tagesstart": None, "tag": None,
                   "wartend": [], "verlauf": []}

    # ---------- Bewertung ----------
    def kontowert(self, kurs: float) -> float:
        return self.bar + sum(max(0.0, p.margin + p.gewinn(kurs)) for p in self.pos)

    def risiko_offen(self) -> float:
        return sum(p.risiko_bis_stopp(self.k) for p in self.pos)

    # ---------- Eröffnen ----------
    def _ablehnen(self, t, o, grund):
        self.ablehnungen.append({"kerze": t, "id": o.id, "grund": grund})

    def _pruefe_order(self, o: Order) -> Optional[str]:
        if o.seite not in (1, -1):
            return "SEITE_UNGUELTIG"
        if not (0 < o.risiko <= self.lim.max_risiko_trade):
            return "RISIKO_UEBER_LIMIT"
        if not (0 < o.stop < 1):
            return "STOPP_UNGUELTIG"
        if o.ziel is not None and o.ziel <= 0:
            return "ZIEL_UNGUELTIG"
        if o.trailing is not None and not (0 < o.trailing < 1):
            return "TRAILING_UNGUELTIG"
        if not (1.0 <= o.hebel <= self.lim.max_hebel_position):
            return "HEBEL_UEBER_LIMIT"
        return None

    def eroeffnen(self, t: int, o: Order, kurs_open: float, datum) -> Optional[Position]:
        if o.id in self.gesehen:
            self._ablehnen(t, o, "DUPLIKAT")
            return None
        self.gesehen.add(o.id)
        if self.ausfall is not None and self.ausfall(t, o):
            self._ablehnen(t, o, "SCHNITTSTELLE_AUSGEFALLEN")   # kein automatischer Wiederholversuch
            return None
        if self.gesperrt:
            self._ablehnen(t, o, "NOTABSCHALTUNG")
            return None
        if self.tag_sperre is not None and datum == self.tag_sperre:
            self._ablehnen(t, o, "TAGESVERLUST_SPERRE")
            return None
        fehler = self._pruefe_order(o)
        if fehler:
            self._ablehnen(t, o, fehler)
            return None
        if len(self.pos) >= self.lim.max_positionen:
            self._ablehnen(t, o, "ZU_VIELE_POSITIONEN")
            return None
        k = self.k
        konto = self.kontowert(kurs_open)
        px = kurs_open * (1 + o.seite * k.slippage)
        stop_kurs = px * (1 - o.seite * o.stop)
        aus = stop_kurs * (1 - o.seite * k.slippage)
        verlust_je_einheit = abs(px - aus) + px * k.gebuehr + aus * k.gebuehr
        menge = o.risiko * konto / verlust_je_einheit
        nominal = menge * px
        margin = nominal / o.hebel
        gebuehr = nominal * k.gebuehr
        p = Position(o.id, o.seite, menge, px, margin, stop_kurs,
                     px * (1 + o.seite * o.ziel) if o.ziel else None, o.trailing, o.max_kerzen, t, o.gruppe,
                     gebuehren=gebuehr, bestkurs=px, risiko_betrag=o.risiko * konto)
        liq = p.liquidation(k.wartungsmarge)
        if (o.seite == 1 and stop_kurs <= liq) or (o.seite == -1 and stop_kurs >= liq):
            self._ablehnen(t, o, "STOPP_JENSEITS_LIQUIDATION")
            return None
        brutto = sum(q.nominal(kurs_open) for q in self.pos) + nominal
        if brutto > self.lim.max_brutto_hebel * konto:
            self._ablehnen(t, o, "BRUTTO_HEBEL_UEBER_LIMIT")
            return None
        if self.risiko_offen() + p.risiko_bis_stopp(k) > self.lim.max_risiko_offen * konto + 1e-12:
            self._ablehnen(t, o, "OFFENES_RISIKO_UEBER_LIMIT")
            return None
        if margin + gebuehr > self.bar:
            self._ablehnen(t, o, "ZU_WENIG_GELD")
            return None
        self.bar -= margin + gebuehr
        self.gebuehren += gebuehr
        self.pos.append(p)
        return p

    # ---------- Schließen ----------
    def schliessen(self, t: int, p: Position, kurs: float, grund: str, datum):
        k = self.k
        if grund == "LIQUIDATION":
            zurueck, gebuehr, px = 0.0, 0.0, kurs
        else:
            px = kurs * (1 - p.seite * k.slippage)
            gebuehr = p.menge * px * k.gebuehr
            zurueck = max(0.0, p.margin + p.gewinn(px) - gebuehr)
        self.bar += zurueck
        self.gebuehren += gebuehr
        self.pos.remove(p)
        einsatz = p.margin + p.gebuehren - p.funding  # was die Position das Konto gekostet hat
        self.trades.append({"id": p.id, "gruppe": p.gruppe, "seite": p.seite, "von": p.eroeffnet, "bis": t,
                            "datum": str(datum), "einstieg": p.einstieg, "ausstieg": px, "grund": grund,
                            "ergebnis": zurueck - einsatz, "gebuehren": p.gebuehren + gebuehr,
                            "funding": p.funding, "risiko_betrag": p.risiko_betrag,
                            "R": (zurueck - einsatz) / p.risiko_betrag if p.risiko_betrag > 0 else 0.0})

    def _pruefe_kerze(self, t, p: Position, o, h, l, c, datum) -> bool:
        """True, wenn die Position in dieser Kerze geschlossen wurde."""
        liq = p.liquidation(self.k.wartungsmarge)
        s = p.seite
        jenseits = (lambda x, y: x <= y) if s == 1 else (lambda x, y: x >= y)
        if jenseits(o, liq):
            self.schliessen(t, p, o, "LIQUIDATION", datum)
            return True
        if jenseits(o, p.stop):
            self.schliessen(t, p, o, "STOPP_LUECKE", datum)
            return True
        extrem_gegen = l if s == 1 else h
        if jenseits(extrem_gegen, p.stop):
            beide = p.ziel is not None and ((s == 1 and h >= p.ziel) or (s == -1 and l <= p.ziel))
            self.schliessen(t, p, p.stop, "STOPP_MEHRDEUTIG" if beide else "STOPP", datum)
            return True
        if p.ziel is not None:
            extrem_fuer = h if s == 1 else l
            if (s == 1 and extrem_fuer >= p.ziel) or (s == -1 and extrem_fuer <= p.ziel):
                self.schliessen(t, p, max(p.ziel, o) if s == 1 else min(p.ziel, o), "ZIEL", datum)
                return True
        if p.max_kerzen is not None and t - p.eroeffnet + 1 >= p.max_kerzen:
            self.schliessen(t, p, c, "ZEIT", datum)
            return True
        if p.trailing is not None:                  # gilt erst ab der nächsten Kerze
            if s == 1:
                p.bestkurs = max(p.bestkurs, h)
                p.stop = max(p.stop, p.bestkurs * (1 - p.trailing))
            else:
                p.bestkurs = min(p.bestkurs, l)
                p.stop = min(p.stop, p.bestkurs * (1 + p.trailing))
        return False

    # ---------- Hauptschleife ----------
    def lauf(self, df: pd.DataFrame, strategie: Strategie, funding: Optional[pd.Series] = None) -> Ergebnis:
        """Verarbeitet alle Kerzen nach der zuletzt verarbeiteten (Wiederanlauf: schon verarbeitete Kerzen werden
        übersprungen, nichts wird doppelt ausgeführt). Am Ende wartende Orders bleiben im Zustand für die nächste Kerze."""
        for spalte in ("open", "high", "low", "close"):
            if spalte not in df:
                raise ValueError(f"Spalte {spalte} fehlt")
        if not df.index.is_monotonic_increasing or df.index.has_duplicates:
            raise ValueError("Index muss streng steigend sein")
        arr = df[["open", "high", "low", "close"]].to_numpy(float)
        if np.isnan(arr).any() or (arr <= 0).any():
            raise ValueError("Kurse müssen positiv und vollständig sein")
        fr = (funding.reindex(df.index).fillna(0.0).to_numpy(float) if funding is not None
              else np.zeros(len(df)))
        tage = [ts.date() if hasattr(ts, "date") else ts for ts in df.index]
        z = self._z
        if z["erste_ts"] is None:
            z.update(erste_ts=str(df.index[0]), spitze=self.kontowert(arr[0, 0]), tagesstart=None, tag=None)
            beginn = 0
        else:
            if str(df.index[0]) != z["erste_ts"]:
                raise ValueError("Daten beginnen nicht mit derselben Kerze wie der gespeicherte Zustand")
            letzte = pd.Timestamp(z["letzte_ts"])
            if letzte not in df.index:
                raise ValueError("zuletzt verarbeitete Kerze fehlt in den Daten")
            beginn = int(df.index.get_loc(letzte)) + 1
        for t in range(beginn, len(df)):
            o, h, l, c = arr[t]
            if str(tage[t]) != z["tag"]:
                z["tag"] = str(tage[t])
                z["tagesstart"] = self.kontowert(o)
            for order in z["wartend"]:
                if isinstance(order, Schliessen):
                    for p in [q for q in self.pos if q.id == order.id]:
                        self.schliessen(t, p, o, "SIGNAL", tage[t])
            for order in z["wartend"]:
                if isinstance(order, Order):
                    self.eroeffnen(t, order, o, tage[t])
            z["wartend"] = []
            for p in list(self.pos):
                self._pruefe_kerze(t, p, o, h, l, c, tage[t])
            if fr[t]:
                for p in self.pos:
                    zahlung = -p.seite * p.nominal(c) * fr[t]
                    p.margin += zahlung
                    p.funding += zahlung
                    self.funding += zahlung
                for p in list(self.pos):            # Funding kann eine Position an die Liquidation drücken
                    liq = p.liquidation(self.k.wartungsmarge)
                    if p.margin <= 0 or (p.seite == 1 and c <= liq) or (p.seite == -1 and c >= liq):
                        self.schliessen(t, p, c, "LIQUIDATION", tage[t])
            wert = self.kontowert(c)
            if not self.gesperrt and wert <= z["spitze"] * (1 - self.lim.kill_drawdown):
                for p in list(self.pos):
                    self.schliessen(t, p, c, "NOTABSCHALTUNG", tage[t])
                self.gesperrt = True
                self.ereignisse.append({"kerze": t, "ereignis": "NOTABSCHALTUNG", "kontowert": wert})
                wert = self.kontowert(c)
            if self.tag_sperre != tage[t] and wert <= z["tagesstart"] * (1 - self.lim.tagesverlust):
                self.tag_sperre = tage[t]
                self.ereignisse.append({"kerze": t, "ereignis": "TAGESVERLUST_SPERRE", "kontowert": wert})
            z["spitze"] = max(z["spitze"], wert)
            z["verlauf"].append((str(df.index[t]), wert, self.risiko_offen() / wert if wert > 0 else 0.0,
                                 sum(p.seite * p.nominal(c) for p in self.pos) / wert if wert > 0 else 0.0,
                                 sum(p.risiko_bis_stopp_markt(c, self.k) for p in self.pos) / wert if wert > 0 else 0.0))
            if not self.gesperrt and self.datenausfall is not None and self.datenausfall(t):
                self.ereignisse.append({"kerze": t, "ereignis": "DATENAUSFALL_KEINE_NEUEN_ORDERS", "kontowert": wert})
            elif not self.gesperrt:
                kontext = {"t": t, "kerzen": df.iloc[: t + 1], "kontowert": wert,
                           "positionen": [replace(p) for p in self.pos], "gesperrt": self.gesperrt}
                z["wartend"] = list(strategie(kontext) or [])
            z["letzte_ts"] = str(df.index[t])
        return self.ergebnis()

    def ergebnis(self) -> Ergebnis:
        v = self._z["verlauf"]
        idx = pd.DatetimeIndex([pd.Timestamp(x[0]) for x in v])
        return Ergebnis(pd.Series([x[1] for x in v], index=idx, name="konto"), self.trades, self.ablehnungen,
                        self.ereignisse, len(self.pos), self.gebuehren, self.funding,
                        pd.Series([x[2] for x in v], index=idx), pd.Series([x[3] for x in v], index=idx),
                        pd.Series([x[4] if len(x) > 4 else np.nan for x in v], index=idx))

    # ---------- Zustand speichern und laden (Wiederanlauf nach Absturz) ----------
    def zustand(self) -> dict:
        z = self._z
        return {"version": 1, "kosten": asdict(self.k), "limits": asdict(self.lim), "bar": self.bar,
                "pos": [asdict(p) for p in self.pos], "gesehen": sorted(self.gesehen), "trades": self.trades,
                "ablehnungen": self.ablehnungen, "ereignisse": self.ereignisse, "gesperrt": self.gesperrt,
                "tag_sperre": None if self.tag_sperre is None else str(self.tag_sperre),
                "gebuehren": self.gebuehren, "funding": self.funding,
                "lauf": {**{k: v for k, v in z.items() if k != "wartend"},
                         "wartend": [{"typ": type(o).__name__, **asdict(o)} for o in z["wartend"]]}}

    @classmethod
    def aus_zustand(cls, d: dict, kosten: Kosten, limits: Limits, ausfall=None, datenausfall=None) -> "Simulator":
        """Lädt einen gespeicherten Zustand. Kosten und Limits müssen mit dem Zustand übereinstimmen."""
        if d.get("version") != 1:
            raise ValueError("unbekannte Zustandsversion")
        if d["kosten"] != asdict(kosten) or d["limits"] != asdict(limits):
            raise ValueError("Kosten oder Limits weichen vom gespeicherten Zustand ab")
        sim = cls(1.0, kosten, limits, ausfall, datenausfall)
        sim.bar = float(d["bar"])
        sim.pos = [Position(**p) for p in d["pos"]]
        sim.gesehen = set(d["gesehen"])
        sim.trades, sim.ablehnungen, sim.ereignisse = d["trades"], d["ablehnungen"], d["ereignisse"]
        sim.gesperrt = bool(d["gesperrt"])
        sim.tag_sperre = None if d["tag_sperre"] is None else pd.Timestamp(d["tag_sperre"]).date()
        sim.gebuehren, sim.funding = float(d["gebuehren"]), float(d["funding"])
        lauf = dict(d["lauf"])
        typen = {"Order": Order, "Schliessen": Schliessen}
        lauf["wartend"] = [typen[o["typ"]](**{k: v for k, v in o.items() if k != "typ"}) for o in lauf["wartend"]]
        lauf["verlauf"] = [tuple(x) for x in lauf["verlauf"]]
        sim._z = lauf
        return sim
