"""Zustand des Papier-Bots sicher speichern und laden."""

import json
import math
import os
import tempfile

VERSION = 1


def _check(state):
    if state.get("version") != VERSION:
        raise ValueError("Unbekannte Version des gespeicherten Zustands")
    acc = state["account"]
    for key in ("cash", "btc"):
        v = acc[key]
        if not (isinstance(v, (int, float)) and math.isfinite(v) and v >= 0):
            raise ValueError(f"Ungültiger Wert im Zustand: {key}")
    return state


def load_state(path):
    """Gibt den Zustand zurück oder None, wenn noch keiner existiert.
    Eine beschädigte Datei führt zu einem Fehler (nicht zu stillem Neustart)."""
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        return _check(json.load(f))


def save_state(path, state):
    _check(state)
    folder = os.path.dirname(os.path.abspath(path))
    os.makedirs(folder, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=folder, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(state, f, indent=2, sort_keys=True)
        os.replace(tmp, path)               # atomar: nie halb geschrieben
    except BaseException:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise
