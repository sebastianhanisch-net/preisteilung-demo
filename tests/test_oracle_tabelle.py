"""Die vorgerechneten Gütestufen gegen einen unabhängigen Rechenweg: alle sechs Reihenfolgen in numpy, ohne die App-Funktionen.

Die Schranken stehen fest in dieser Datei (je 100 der Preissumme), nicht in der geprüften Datei. Dazu Vergleichswerte aus dem Löser mit einem Preis
(Demo „Wie scharf soll die Jury urteilen?“) und aus einem getrennt geschriebenen Verfahren, eine Negativkontrolle und die Eigenschaften an jedem Punkt."""

import itertools
import json

import numpy as np
import pytest

import pte_constants as C
import pte_evaluation as ev
import pte_kern as K
import pte_tabelle as T

SCHRANKE_GEWINN = 0.001          # größter Gewinn durch Abweichen, je 100
SCHRANKE_ERTRAG = -0.001         # Ertrag je Kopf darf höchstens so weit unter null liegen, je 100
S_ALPHA = C.ALPHA_JURY


def chancen(eigen, a, p, s):
    """(P Platz 1, P Platz 2) eines Bewerbers (Index 0) gegen zwei aus (a, p): Summe über die Reihenfolgen, in denen er vorne oder Zweiter ist."""
    w = a**s
    gegner = np.outer(p, p).ravel()
    t = np.atleast_1d(eigen)[:, None] ** s
    gewichte = [t, np.repeat(w, a.size)[None, :], np.tile(w, a.size)[None, :]]
    summe = gewichte[0] + gewichte[1] + gewichte[2]
    plaetze = [np.zeros(t.shape[0]), np.zeros(t.shape[0])]
    for erster, zweiter, dritter in itertools.permutations(range(3)):
        if dritter == 0:
            continue
        nenner = gewichte[zweiter] + gewichte[dritter]                          # > 0: mindestens ein Gegner steht noch zur Wahl
        chance = gewichte[erster] / summe * gewichte[zweiter] / nenner
        plaetze[0 if erster == 0 else 1] += np.broadcast_to(chance, summe.shape) @ gegner
    return plaetze[0], plaetze[1]


def nachrechnen(r, zweit, a, p):
    """(Güte aller, Sieger, Ertrag je Kopf, größter Gewinn durch Abweichen) je 100."""
    s, z = r / S_ALPHA, zweit / 100
    c1, c2 = chancen(a, a, p, s)
    ertraege = 100 * ((1 - z) * c1 + z * c2 - a)
    mittel = float(p @ ertraege)
    gitter = np.concatenate([np.logspace(np.log10(a.min()) - 2, 0, 1500), a])
    beste = 0.0                       # Güte null: Ertrag null, weil die Gegner nie null liefern
    for stueck in np.array_split(gitter, 20):
        e1, e2 = chancen(stueck, a, p, s)
        beste = max(beste, float((100 * ((1 - z) * e1 + z * e2 - stueck)).max()))
    g = 100 * a ** (1 / S_ALPHA)
    return 3 * float(p @ g), 3 * float((p * g) @ c1), mittel, beste - mittel


def test_the_oracle_on_a_single_stage():
    """Drei gleiche Gewichte: jeder ein Drittel Platz 1 und Platz 2."""
    c1, c2 = chancen(np.array([0.25]), np.array([0.25]), np.array([1.0]), 2.0)
    assert c1[0] == pytest.approx(1 / 3) and c2[0] == pytest.approx(1 / 3)


def test_the_file_says_where_it_comes_from_and_is_valid():
    daten = json.loads(T.DATEI.read_text(encoding="utf-8"))
    assert daten["programm"].startswith("vorrechnen")
    assert len(daten["punkte"]) == 65
    for r, z, a, p in T.punkte():
        assert r in (3.6, 4.0, 4.4, 4.8, 5.0, 6.0)
        assert any(abs(z - w) < 1e-9 for w in C.ZWEIT_JURY)
        assert len(a) == len(p) and 2 <= len(a) <= 23
        assert p.sum() == pytest.approx(1.0, abs=1e-9) and (p > 0).all()
        assert (np.diff(a) < 0).all() and a[0] < 1 and a[-1] > 0


def test_every_mixed_slider_position_is_in_the_file_and_no_pure_one():
    vorhanden = {(r, round(z, 6)) for r, z, _, _ in T.punkte()}
    for r in C.R_STUFEN:
        if r == C.UNENDLICH:
            continue
        for zweit in C.ZWEIT_JURY:
            rein = K.ist_rein(r / S_ALPHA, zweit / 100)
            assert ((r, round(zweit, 6)) in vorhanden) is (not rein), (r, zweit)
    with pytest.raises(KeyError):
        T.stufen(3.6, 50.0)


@pytest.mark.parametrize("index", range(len(T.punkte())))
def test_every_table_point_holds_the_fixed_bounds(index):
    r, z, a, p = T.punkte()[index]
    guete, sieger, ertrag, gewinn = nachrechnen(r, z, a, p)
    assert gewinn <= SCHRANKE_GEWINN, (r, z, gewinn)
    assert ertrag >= SCHRANKE_ERTRAG, (r, z, ertrag)
    k = ev.stand_jury(r, z).kennzahlen
    assert k.guete_alle == pytest.approx(guete, rel=1e-6)
    assert k.sieger == pytest.approx(sieger, rel=1e-6)
    assert k.ertrag_je == pytest.approx(ertrag, abs=1e-6)


def test_a_shifted_stage_breaks_the_fixed_bound():
    """Negativkontrolle: dieselbe Prüfung schlägt an, wenn eine Stufe verschoben ist."""
    a, p = T.stufen(4.0, 0.0)
    falsch = a.copy()
    falsch[0] *= 0.8
    assert nachrechnen(4.0, 0.0, falsch, p)[3] > 10 * SCHRANKE_GEWINN


# (r, zweiter Preis, Güte aller, Sieger) aus anderen Rechnungen: ein Preis aus der Demo zur Jury-Schärfe, die übrigen aus einem getrennt
# geschriebenen Python-Verfahren (Gegenlesen)
VERGLEICH = [
    (4.0, 0.0, 158.9, 65.3),
    (5.0, 0.0, 155.2, 68.7),
    (3.6, 0.0, 161.9, 63.1),
    (4.4, 0.0, 157.1, 66.9),
    (6.0, 50.0, 170.1, 59.7),
]


@pytest.mark.parametrize("r,z,guete,sieger", VERGLEICH)
def test_values_agree_with_the_other_calculations(r, z, guete, sieger):
    a, p = T.stufen(r, z)
    g, s, _, _ = nachrechnen(r, z, a, p)
    assert g == pytest.approx(guete, abs=0.1)
    assert s == pytest.approx(sieger, abs=0.1)


def test_app_deviation_gain_matches_the_independent_one():
    for r, z, a, p in T.punkte()[::16]:
        app = K.abweichungsgewinn(a, p, r / S_ALPHA, z / 100)[0]
        assert app == pytest.approx(nachrechnen(r, z, a, p)[3], abs=2e-4), (r, z)
        assert app < SCHRANKE_GEWINN


def test_properties_at_every_slider_position():
    grenze = K.obergrenze(S_ALPHA)
    for r in C.R_STUFEN:
        for zweit in C.ZWEIT_JURY:
            k = ev.stand_jury(r, zweit).kennzahlen
            assert k.guete_alle <= grenze + 1e-6, (r, zweit)
            assert k.sieger <= k.maximum + 1e-9
            assert k.maximum <= k.guete_alle
            assert k.kosten_alle + 3 * k.ertrag_je == pytest.approx(100.0)
