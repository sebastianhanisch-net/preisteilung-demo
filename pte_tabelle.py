"""Die vorgerechneten gemischten Gleichgewichte bei unscharfer Jury (messung/gemischt.json, geschrieben von vorrechnen/)."""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np

DATEI = Path(__file__).resolve().parent / "messung" / "gemischt.json"
TOLERANZ = 1e-6


@lru_cache(maxsize=1)
def laden() -> dict:
    """Die Datei als Wörterbuch {programm, einheit, punkte: [{r, z, a, p}]}; z ist der zweite Preis je 100."""
    return json.loads(DATEI.read_text(encoding="utf-8"))


def punkte() -> list[tuple[float, float, np.ndarray, np.ndarray]]:
    return [(float(z["r"]), float(z["z"]), np.array(z["a"]), np.array(z["p"])) for z in laden()["punkte"]]


def stufen(r: float, zweit: float) -> tuple[np.ndarray, np.ndarray]:
    """Stufen (Kostenanteile) und Wahrscheinlichkeiten für die Jury-Schärfe r und den zweiten Preis `zweit` (je 100)."""
    for pr, z, a, p in punkte():
        if abs(pr - r) < TOLERANZ and abs(z - zweit) < TOLERANZ:
            return a, p
    raise KeyError(f"kein vorgerechneter Punkt für r = {r}, zweiter Preis = {zweit}")
