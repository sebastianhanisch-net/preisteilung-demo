"""Das Modell in numpy: Preisanteile bei zwei Preisen, die Formeln an den Rändern, Kennzahlen und der größte Gewinn durch Abweichen.

Gerechnet wird in Kostenanteilen an der Preissumme: y = (g / 100)^alpha. Mit s = r / alpha hat die Jury die Gewichte y^s, und die Kosten sind y.
z ist der zweite Preis als Anteil an der Preissumme (0 bis 0,5), der erste Preis ist 1 - z. Güte g = 100 · y^(1/alpha), alle Ergebnisse „je 100“."""

import math
from dataclasses import dataclass
from functools import lru_cache

import numpy as np

import pte_constants as C

P = C.SUMME
N = C.BEWERBER


def guete(y, alpha: float):
    """Güte (je 100) zum Kostenanteil y."""
    return P * np.asarray(y, dtype=float) ** (1.0 / alpha)


def kosten(g, alpha: float):
    """Kosten eines Konzepts der Güte g."""
    return P * (np.asarray(g, dtype=float) / P) ** alpha


def obergrenze(alpha: float) -> float:
    """Größte mögliche Güte aller bei alpha >= 1: 300 · (1/3)^(1/alpha), erreicht, wenn jeder sicher dieselbe Güte liefert und nichts übrig bleibt."""
    return P * N * (1.0 / N) ** (1.0 / alpha)


def reine_stufe(s: float, z: float) -> float:
    """Kostenanteil im symmetrischen Gleichgewicht ohne Würfeln: y = s/3 · (2/3 - z/2) (aus der Bedingung erster Ordnung)."""
    return s / 3.0 * (2.0 / 3.0 - z / 2.0)


def z_stern(s: float) -> float:
    """Der zweite Preis (Anteil), bei dem jedem nach Abzug der Kosten nichts bleibt: 4/3 - 2/s."""
    return 4.0 / 3.0 - 2.0 / s


def ist_rein(s: float, z: float) -> bool:
    """Gibt es das symmetrische Gleichgewicht ohne Würfeln? Für s <= 1,5 bei jedem z, für 1,5 < s <= 2,4 ab z_stern, darüber nie (z <= 0,5)."""
    if s <= 1.5 + 1e-12:
        return True
    return s <= 2.4 + 1e-12 and z >= z_stern(s) - 1e-9


def passender_zweiter_preis(r: float, alpha: float = C.ALPHA_JURY) -> float:
    """Der passende zweite Preis je 100 (eine Reglerstellung aus ZWEIT_JURY): 0 bis s = 1,5, darüber z_stern, höchstens 50."""
    if math.isinf(r):
        return 50.0
    s = r / alpha
    roh = 0.0 if s <= 1.5 + 1e-12 else min(50.0, 100.0 * z_stern(s))
    return min(C.ZWEIT_JURY, key=lambda w: abs(w - roh))


# --- Verteilungen aus Gütestufen ---------------------------------------------------------------------------------------------------------------

def _gegner(a: np.ndarray, p: np.ndarray, s: float, amax: float):
    """Alle Paare der beiden Gegner: (Wahrscheinlichkeit, Gewicht des ersten, Gewicht des zweiten), Gewicht = (y / amax)^s."""
    w = (a / amax) ** s
    m = a.size
    return np.outer(p, p).ravel(), np.repeat(w, m), np.tile(w, m)


def _plaetze(t: np.ndarray, wk: np.ndarray, wl: np.ndarray):
    """(Chance auf Platz 1, Chance auf Platz 2) eines Bewerbers mit Gewicht t gegen die Gewichte wk, wl (beide > 0)."""
    t = t[:, None]
    summe = t + wk[None, :] + wl[None, :]
    erster = t / summe
    zweiter = (wk[None, :] / summe) * (t / (t + wl[None, :])) + (wl[None, :] / summe) * (t / (t + wk[None, :]))
    return erster, zweiter


def preisanteil(y, a, p, s: float, z: float, block: int = 256) -> np.ndarray:
    """Erwarteter Preis (Anteil an der Preissumme) eines Bewerbers mit Kostenanteil y gegen zwei, die die Verteilung (a, p) spielen."""
    a = np.asarray(a, dtype=float)
    p = np.asarray(p, dtype=float)
    y = np.atleast_1d(np.asarray(y, dtype=float))
    amax = float(a.max())
    pw, wk, wl = _gegner(a, p, s, amax)
    aus = np.empty(y.size)
    for start in range(0, y.size, block):
        t = (y[start : start + block] / amax) ** s
        erster, zweiter = _plaetze(t, wk, wl)
        aus[start : start + block] = ((1.0 - z) * erster + z * zweiter) @ pw
    return aus


def ertrag(y, a, p, s: float, z: float) -> np.ndarray:
    """Erwarteter Preis minus Kosten (Anteil an der Preissumme)."""
    return preisanteil(y, a, p, s, z) - np.atleast_1d(np.asarray(y, dtype=float))


def abweichungsgewinn(a, p, s: float, z: float, punkte: int = 3000) -> tuple[float, float]:
    """(größter Gewinn durch einseitiges Abweichen je 100, Kostenanteil dort). Null heißt: Kein Abweichen lohnt.

    Geprüft werden null, die Stufen selbst, ein feines logarithmisches Raster bis y = 1 (mehr als die Preissumme auszugeben lohnt nie)
    und eine Verfeinerung um die drei besten Rasterpunkte."""
    a = np.asarray(a, dtype=float)
    p = np.asarray(p, dtype=float)
    eigen = float(np.dot(p, ertrag(a, a, p, s, z)))
    unten = max(float(a.min()) * 1e-2, 1e-14)
    raster = np.concatenate([np.exp(np.linspace(np.log(unten), 0.0, punkte)), a])
    werte = ertrag(raster, a, p, s, z)
    schritt = -np.log(unten) / (punkte - 1)
    nah = [raster[i] for i in np.argsort(werte)[-3:]]
    fein = np.concatenate([np.exp(np.log(c) + np.linspace(-schritt, schritt, 41)) for c in nah])
    fein = fein[fein <= 1.0]
    alle = np.concatenate([raster, fein, [0.0]])
    w = np.concatenate([werte, ertrag(fein, a, p, s, z), ertrag([0.0], a, p, s, z)])
    i = int(np.argmax(w))
    return (float(w[i]) - eigen) * P, float(alle[i])


@dataclass(frozen=True)
class Kennzahlen:
    """Alle Werte je 100 (Preissumme 100)."""

    guete_alle: float        # erwartete Güte aller Konzepte zusammen
    sieger: float            # erwartete Güte des Konzepts auf Platz 1
    zweiter: float           # erwartete Güte des Konzepts auf Platz 2
    maximum: float           # erwartete höchste Güte (im Fachteil genannt)
    kosten_alle: float       # erwartete Kosten aller zusammen
    ertrag_je: float         # was jedem im Schnitt bleibt


def kennzahlen_stufen(a, p, s: float, alpha: float) -> Kennzahlen:
    """Kennzahlen aus der Verteilung (a, p), per Aufzählung aller Kombinationen. Wer welchen Platz bekommt, hängt nicht am zweiten Preis."""
    a = np.asarray(a, dtype=float)
    p = np.asarray(p, dtype=float)
    g = guete(a, alpha)
    amax = float(a.max())
    pw, wk, wl = _gegner(a, p, s, amax)
    erster, zweiter = _plaetze((a / amax) ** s, wk, wl)
    c1, c2 = erster @ pw, zweiter @ pw
    ordnung = np.argsort(a)
    f = np.concatenate([[0.0], np.cumsum(p[ordnung])])
    maximum = float(g[ordnung] @ np.diff(f**N))
    kosten_alle = N * float(p @ a) * P
    return Kennzahlen(
        guete_alle=N * float(p @ g),
        sieger=N * float((p * g) @ c1),
        zweiter=N * float((p * g) @ c2),
        maximum=maximum,
        kosten_alle=kosten_alle,
        ertrag_je=(P - kosten_alle) / N,
    )


# --- Der Beste gewinnt ------------------------------------------------------------------------------------------------------------------------

def kosten_beste(u, z: float):
    """Kostenanteil zum Rang u in [0, 1] (Anteil der Fälle mit kleinerer Güte): y = (1 - 3z) u^2 + 2 z u."""
    u = np.asarray(u, dtype=float)
    return (1.0 - 3.0 * z) * u**2 + 2.0 * z * u


@lru_cache(maxsize=4)
def _quadratur(punkte: int):
    """Gauß-Legendre-Knoten auf [0, 1] mit Gewichten (Summe 1)."""
    knoten, gewicht = np.polynomial.legendre.leggauss(punkte)
    return 0.5 * (knoten + 1.0), 0.5 * gewicht


def kennzahlen_beste(alpha: float, z: float, punkte: int = 200) -> Kennzahlen:
    """„Der Beste gewinnt“: Jeder würfelt; der Erwartungswert über die Ränge wird mit Gauß-Legendre-Quadratur gerechnet.

    Die Substitution u = t^m (m = 2 alpha) macht den Integranden auch bei z nahe null glatt."""
    t, gewicht = _quadratur(punkte)
    m = max(2, int(round(2 * alpha)))
    u = t**m
    du = gewicht * m * t ** (m - 1)
    g = guete(kosten_beste(u, z), alpha)
    mittel = float(g @ du)
    sieger = float(g @ (3.0 * u**2 * du))
    zweiter = float(g @ (6.0 * u * (1.0 - u) * du))
    kosten_alle = N * float(kosten_beste(u, z) @ du) * P
    return Kennzahlen(
        guete_alle=N * mittel,
        sieger=sieger,
        zweiter=zweiter,
        maximum=sieger,
        kosten_alle=kosten_alle,
        ertrag_je=(P - kosten_alle) / N,
    )
