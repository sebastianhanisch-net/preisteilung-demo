"""Der Stand je Einstellung, die Kurven über den zweiten Preis und die Verdikte. Jedes Verdikt ist eine reine Funktion (Art, Text)."""

import math
from dataclasses import dataclass

import numpy as np

import pte_constants as C
import pte_kern as K
import pte_tabelle as T


def zahl(x: float, stellen: int = 1) -> str:
    """Zahl mit Dezimalkomma; nie „-0“."""
    wert = round(float(x), stellen) + 0.0
    return f"{wert:.{stellen}f}".replace(".", ",")


def r_text(r: float) -> str:
    """Name einer Reglerstellung der Jury-Schärfe: „3“, „3,6“ oder „der Beste gewinnt“."""
    if math.isinf(r):
        return "der Beste gewinnt"
    return f"{r:g}".replace(".", ",")


def preis_text(zweit: float) -> str:
    """Name einer Größe des zweiten Preises: „0“, „5“, „22,2“."""
    return f"{round(float(zweit), 1):g}".replace(".", ",")


@dataclass(frozen=True)
class Stand:
    """Das symmetrische Gleichgewicht einer Einstellung."""

    art: str                    # "rein", "gemischt" oder "beste" (der Beste gewinnt)
    alpha: float
    r: float
    zweit: float                # zweiter Preis je 100
    kennzahlen: K.Kennzahlen
    a: np.ndarray | None = None
    p: np.ndarray | None = None


def stand_beste(alpha: float, zweit: float) -> Stand:
    """„Der Beste gewinnt“ (Formel und Quadratur, nichts Vorgerechnetes)."""
    return Stand("beste", alpha, C.UNENDLICH, float(zweit), K.kennzahlen_beste(alpha, zweit / 100.0))


def stand_jury(r: float, zweit: float) -> Stand:
    """Unscharfe Jury mit alpha = 2: Formel, wo nicht gewürfelt wird, sonst die vorgerechneten Stufen."""
    alpha = C.ALPHA_JURY
    if math.isinf(r):
        return stand_beste(alpha, zweit)
    s, z = r / alpha, zweit / 100.0
    if K.ist_rein(s, z):
        a, p, art = np.array([K.reine_stufe(s, z)]), np.array([1.0]), "rein"
    else:
        a, p = T.stufen(r, zweit)
        art = "gemischt"
    return Stand(art, alpha, r, float(zweit), K.kennzahlen_stufen(a, p, s, alpha), a, p)


def abweichungsgewinn(stand: Stand) -> float | None:
    """Größter Gewinn durch einseitiges Abweichen je 100; None, wenn jeder gegen eine stetige Verteilung spielt (Formel)."""
    if stand.a is None:
        return None
    return K.abweichungsgewinn(stand.a, stand.p, stand.r / stand.alpha, stand.zweit / 100.0)[0]


def kurve_beste(alpha: float) -> list[dict]:
    """Die beiden Maße über alle Größen des zweiten Preises 0 bis 50, „der Beste gewinnt“."""
    zeilen = []
    for zweit in C.ZWEIT_BESTE:
        k = K.kennzahlen_beste(alpha, zweit / 100.0)
        zeilen.append({"zweit": float(zweit), "guete_alle": k.guete_alle, "sieger": k.sieger})
    return zeilen


def kurve_jury(r: float) -> list[dict]:
    """Die beiden Maße an den 14 Größen des Reglers bei der Jury-Schärfe r."""
    zeilen = []
    for zweit in C.ZWEIT_JURY:
        k = stand_jury(r, zweit).kennzahlen
        zeilen.append({"zweit": zweit, "guete_alle": k.guete_alle, "sieger": k.sieger})
    return zeilen


def kernfrage_zeilen() -> list[dict]:
    """Je Jury-Schärfe: der passende zweite Preis, beide Maße mit einem Preis und mit dem passenden."""
    zeilen = []
    for r in C.R_STUFEN:
        passend = K.passender_zweiter_preis(r)
        eins, mit = stand_jury(r, 0.0).kennzahlen, stand_jury(r, passend).kennzahlen
        zeilen.append({"r": r, "passend": passend, "guete_ein": eins.guete_alle, "guete": mit.guete_alle,
                       "sieger_ein": eins.sieger, "sieger": mit.sieger})
    return zeilen


# --- Verdikte -----------------------------------------------------------------------------------------------------------------------------

def _richtung(wert: float, vergleich: float) -> int:
    """+1 mehr, -1 weniger, 0 gleich, verglichen wird auf eine Nachkommastelle (die angezeigten Zahlen)."""
    d = round(wert, 1) - round(vergleich, 1)
    return 1 if d > 0.05 else (-1 if d < -0.05 else 0)


def verdict_preis(guete: float, sieger: float, guete_ein: float, sieger_ein: float, zweit: float) -> tuple[str, str]:
    """Zweiter Preis gegen ein Preis. Die Richtung folgt den angezeigten Zahlen; ein Sieger, der nur in weiteren Stellen schwächer ist,
    heißt „kaum schwächer“ und nicht „gleich“."""
    if zweit == 0:
        return "info", (f"**Kein zweiter Preis:** Güte aller Konzepte zusammen {zahl(guete)}, Konzept des Siegers {zahl(sieger)}. "
                        "Das ist der Vergleichswert (im Bild gestrichelt).")
    g, s = _richtung(guete, guete_ein), _richtung(sieger, sieger_ein)
    wort_g = {1: "mehr", 0: "gleich viel", -1: "weniger"}[g]
    wort_s = {1: "stärker", 0: "gleich", -1: "schwächer"}[s]
    teil_g = f"{zahl(guete)} statt {zahl(guete_ein)}" if g else f"{zahl(guete)}, wie mit einem Preis"
    teil_s = f"{zahl(sieger)} statt {zahl(sieger_ein)}" if s else f"{zahl(sieger)}, wie mit einem Preis"
    if s == 0 and sieger < sieger_ein - 1e-9:
        s, wort_s, teil_s = -1, "kaum schwächer", f"gerundet gleich: {zahl(sieger)}"
    text = (f"**Mit diesem zweiten Preis: {wort_g} Güte zusammen ({teil_g}), das Konzept des Siegers ist {wort_s} ({teil_s}).**")
    if g > 0 and s < 0:
        return "info", text + " Der Auslober tauscht ein schwächeres Siegerkonzept gegen mehr Konzeptarbeit insgesamt."
    if g < 0 and s < 0:
        return "warning", text + " Hier schadet er beiden Maßen."
    if g == 0 and s < 0:
        return "warning", text + " Zu gewinnen ist nichts, nur das Siegerkonzept leidet."
    if g > 0:
        return "success", text
    return "info", text


def verdict_passend(r: float, zweit: float, passend: float, guete: float, guete_ein: float, guete_passend: float) -> tuple[str, str]:
    """Einordnung der Größe des zweiten Preises bei unscharfer Jury (alpha = 2)."""
    obergrenze = zahl(K.obergrenze(C.ALPHA_JURY))
    am_ziel = not math.isinf(r) and r <= 4.8
    if passend == 0:
        if zweit == 0:
            return "success", f"**Ein Preis ist hier richtig:** Bei Jury-Schärfe {r_text(r)} senkt jeder zweite Preis beide Maße."
        return "warning", (f"**Jeder zweite Preis schadet:** Bei Jury-Schärfe {r_text(r)} fallen Güte aller und Konzept des Siegers mit seiner Größe. "
                           f"Passend ist kein zweiter Preis (Güte aller {zahl(guete_passend)}).")
    if abs(zweit - passend) < 1e-6:
        if am_ziel:
            return "success", (f"**Das ist der passende zweite Preis ({preis_text(passend)} je 100):** Die Güte aller erreicht {zahl(guete)}, "
                               f"die höchste mögliche ({obergrenze}). Mehr kann keine Aufteilung der Preissumme und kein Gleichgewicht liefern.")
        return "info", (f"**Die beste gerechnete Größe des zweiten Preises ({preis_text(passend)} je 100):** Güte aller {zahl(guete)}. "
                        f"Die höchste mögliche ({obergrenze}) wird bei dieser Jury-Schärfe nicht erreicht.")
    if zweit > passend:
        if _richtung(guete, guete_ein) < 0:
            return "warning", (f"**Zu groß:** weniger Güte zusammen ({zahl(guete)}) als mit einem Preis ({zahl(guete_ein)}). "
                               f"Passend wäre ein zweiter Preis von {preis_text(passend)} je 100.")
        return "info", (f"**Größer als passend:** Güte aller {zahl(guete)}, mit {preis_text(passend)} je 100 wären es {zahl(guete_passend)}.")
    if zweit == 0:
        return "info", (f"**Ein passend bemessener zweiter Preis** ({preis_text(passend)} je 100) hätte die Güte aller auf {zahl(guete_passend)} gehoben.")
    return "info", (f"**Kleiner als passend:** Mit {preis_text(passend)} je 100 wäre die Güte aller noch höher ({zahl(guete_passend)} statt {zahl(guete)}).")


def verdict_kernfrage(zeilen: list[dict]) -> tuple[str, str]:
    """Fasst die Tabelle zusammen: wo ist ein Preis am besten, wo hebt der passende zweite die Güte aller und senkt den Sieger?"""
    ohne = [z for z in zeilen if z["passend"] == 0]
    mit = [z for z in zeilen if z["passend"] > 0]
    tausch = [z for z in mit if _richtung(z["guete"], z["guete_ein"]) > 0 and _richtung(z["sieger"], z["sieger_ein"]) < 0]
    bis = r_text(max(z["r"] for z in ohne)) if ohne else None
    teile = []
    if ohne:
        teile.append(f"**Bis zur Jury-Schärfe {bis} ist ein einziger Preis die beste Wahl.**")
    if mit and len(tausch) == len(mit):
        teile.append(f"Darüber (an allen {len(mit)} gerechneten schärferen Stufen) bringt ein **passend bemessener** zweiter Preis mehr Güte aller, "
                     "aber ein schwächeres Konzept des Siegers.")
    elif mit:
        teile.append(f"Darüber bringt der passende zweite Preis an {len(tausch)} von {len(mit)} Stufen mehr Güte aller bei schwächerem Siegerkonzept.")
    teile.append("Wer das beste Konzept will, gibt alles an den Ersten; wer viel Konzeptarbeit insgesamt will, teilt bei scharfer Jury, aber passend bemessen.")
    return "info", " ".join(teile)


def satz_guete_und_geld(alpha: float) -> str:
    """Ein Satz, ob Güte und ausgegebenes Geld dasselbe sind."""
    if alpha == 1.0:
        return "Hier kostet jeder Gütepunkt gleich viel: Güte und ausgegebenes Geld sind dasselbe."
    return f"**Güte ist nicht das ausgegebene Geld:** Bei dieser Einstellung kostet Güte 50 nur {zahl(K.kosten(50.0, alpha))}, Güte 100 kostet 100."
