"""Ablage der Optimierung: Spielstand (atomar), Protokolle (nur anhängen), Datenprüfsumme, Budget, Schutz der Live-Dateien.

Grundsätze:
- Der Spielstand wird erst in eine Temporärdatei geschrieben und dann umbenannt: nach einem Abbruch ist er entweder
  der alte oder der neue, nie halb geschrieben.
- Protokolle (iterations.jsonl, champions.jsonl, ereignisse.jsonl) werden nur ergänzt. Beim Fortsetzen werden Zeilen,
  die NACH dem letzten gespeicherten Spielstand geschrieben wurden, verworfen: so passt das Protokoll exakt zum Stand.
- Die Optimierung darf nie in Live-/Paper-Dateien schreiben (system_params.json, paper/, paper-state).
"""

import datetime as dt
import hashlib
import json
import os
import shutil

import numpy as np

SCHEMA = 2
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROTECTED_NAMES = ("system_params.json", "state.json")
PROTECTED_DIRS = ("paper", "paper-state")


class UnsafeOutput(RuntimeError):
    pass


def assert_safe_out(out):
    """Ausgabeordner prüfen: nie das Projektverzeichnis selbst, nie ein Paper-Ordner, nie eine Live-Datei."""
    real = os.path.realpath(out)
    if real == os.path.realpath(REPO_ROOT):
        raise UnsafeOutput("Ausgabe direkt ins Projektverzeichnis ist verboten (dort liegen Live-Parameter)")
    parts = set(os.path.relpath(real, REPO_ROOT).split(os.sep)) if real.startswith(os.path.realpath(REPO_ROOT)) else set()
    for p in PROTECTED_DIRS:
        if p in parts:
            raise UnsafeOutput(f"Ausgabe in den Paper-Ordner '{p}' ist verboten")
    if os.path.basename(real) in PROTECTED_NAMES:
        raise UnsafeOutput("Ausgabe auf eine geschützte Datei ist verboten")
    return real


def _safe_path(out, name):
    if name in PROTECTED_NAMES or os.path.basename(name) in PROTECTED_NAMES:
        raise UnsafeOutput(f"'{name}' darf die Optimierung nicht schreiben")
    return os.path.join(out, name)


def atomic_json(out, name, obj):
    path = _safe_path(out, name)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1, ensure_ascii=False, default=_default)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def atomic_text(out, name, text):
    path = _safe_path(out, name)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def _default(o):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    return str(o)


def append_jsonl(out, name, rec):
    path = _safe_path(out, name)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False, default=_default) + "\n")
        f.flush()
        os.fsync(f.fileno())


def read_jsonl(out, name):
    path = os.path.join(out, name)
    if not os.path.exists(path):
        return []
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:          # halb geschriebene letzte Zeile nach Abbruch
                break
    return rows


def truncate_jsonl(out, name, keep):
    """Behält nur Zeilen, für die keep(row) wahr ist (Abgleich mit dem gespeicherten Spielstand)."""
    rows = read_jsonl(out, name)
    kept = [r for r in rows if keep(r)]
    path = os.path.join(out, name)
    if os.path.exists(path) and len(kept) != sum(1 for _ in open(path, encoding="utf-8") if _.strip()):
        atomic_text(out, name, "".join(json.dumps(r, ensure_ascii=False, default=_default) + "\n" for r in kept))
        return len(rows) - len(kept)
    return 0


def data_fingerprint(df):
    """Kurze Prüfsumme über Zeitstempel und Kurse: gleiche Daten -> gleiche Prüfsumme."""
    h = hashlib.sha256()
    h.update(np.asarray(df.index.asi8, dtype=np.int64).tobytes())
    h.update(np.round(df[["open", "high", "low", "close", "volume"]].to_numpy(dtype=float), 8).tobytes())
    return h.hexdigest()[:16]


def load_state(out):
    path = os.path.join(out, "opt_state.json")
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def archive_old_run(out, label="archiv/lauf1"):
    """Alten Stand (Schema 1) vollständig in einen Unterordner verschieben. Nichts wird gelöscht."""
    st = load_state(out)
    if st is None or st.get("schema") == SCHEMA:
        return False
    dest = os.path.join(out, label)
    os.makedirs(dest, exist_ok=True)
    for name in os.listdir(out):
        if name in ("archiv", ".git") or name.startswith("."):
            continue
        shutil.move(os.path.join(out, name), os.path.join(dest, name))
    return True


# ---------------- Budget ----------------

def budget_check(runs, now, max_runs_per_week=1, force=False):
    """runs: Liste von Laufbeginnen (ISO). Gibt (erlaubt, Begründung)."""
    week_ago = now - dt.timedelta(days=7)
    recent = [r for r in runs if dt.datetime.fromisoformat(r["start"]) > week_ago and r.get("zaehlt", True)]
    if len(recent) < max_runs_per_week:
        return True, f"{len(recent)} von {max_runs_per_week} Läufen in den letzten 7 Tagen"
    if force:
        return True, f"Budget erreicht ({len(recent)} Läufe in 7 Tagen), von Hand erzwungen"
    return False, f"Budget erreicht: {len(recent)} Läufe in den letzten 7 Tagen (höchstens {max_runs_per_week})"
