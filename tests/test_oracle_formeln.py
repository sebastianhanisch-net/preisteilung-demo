"""Die Formeln gegen andere Rechenwege: alle sechs Reihenfolgen als exakte Brüche, Stichproben mit SplitMix64, eigene Abweichungsprüfung.

Die Preisanteile der App werden hier nicht aus ihrer Formel (erst Platz 1, dann Platz 2) übernommen, sondern über die Wahrscheinlichkeit jeder
der sechs Reihenfolgen gezählt."""

import itertools
import math
from fractions import Fraction

import numpy as np
import pytest

import pte_constants as C
import pte_evaluation as ev
import pte_kern as K
from pte_rng import SplitMix64


def reihenfolge_wahrscheinlichkeit(gewichte, ordnung):
    """P(diese Reihenfolge) = Produkt: der Nächste wird aus den Übrigen nach Gewicht gezogen (Fraction oder float)."""
    rest = sum(gewichte)
    p = 1
    for i in ordnung:
        p = p * gewichte[i] / rest
        rest -= gewichte[i]
        if rest == 0:
            break
    return p


def preisanteile_aufzaehlung(gewichte, z):
    """Erwarteter Preis (Anteil) je Bewerber über alle sechs Reihenfolgen."""
    anteil = [0, 0, 0]
    for ordnung in itertools.permutations(range(3)):
        p = reihenfolge_wahrscheinlichkeit(gewichte, ordnung)
        anteil[ordnung[0]] += p * (1 - z)
        anteil[ordnung[1]] += p * z
    return anteil


def test_the_oracle_itself_adds_up():
    a = preisanteile_aufzaehlung([Fraction(1), Fraction(2), Fraction(4)], Fraction(1, 3))
    assert sum(a) == 1
    assert a[2] > a[1] > a[0]


@pytest.mark.parametrize("s,z", [(1, Fraction(0)), (2, Fraction(1, 3)), (3, Fraction(1, 2)), (2, Fraction(1, 5))])
def test_prize_formula_against_exact_fractions(s, z):
    gegner = [Fraction(1, 10), Fraction(1, 3), Fraction(3, 5)]
    for y in (Fraction(1, 20), Fraction(1, 3), Fraction(7, 10)):
        for g1, g2 in itertools.combinations_with_replacement(gegner, 2):
            # ein Gegnerpaar: beide Gegner ziehen g1 oder g2 mit je 1/2, das Mittel über die vier Kombinationen
            erwartet = sum(Fraction(1, 4) * preisanteile_aufzaehlung([y**s, h1**s, h2**s], z)[0] for h1 in (g1, g2) for h2 in (g1, g2))
            wert = K.preisanteil([float(y)], [float(g1), float(g2)], [0.5, 0.5], s, float(z))[0]
            assert wert == pytest.approx(float(erwartet), abs=1e-12)


def test_prize_formula_against_floats_for_non_integer_s():
    rng = SplitMix64(19)
    for _ in range(200):
        s = 0.5 + 2.5 * rng.random()
        z = 0.5 * rng.random()
        y, g1, g2 = (0.02 + rng.random() for _ in range(3))
        paare = [preisanteile_aufzaehlung([y**s, h1**s, h2**s], z)[0] for h1 in (g1, g2) for h2 in (g1, g2)]
        assert K.preisanteil([y], [g1, g2], [0.5, 0.5], s, z)[0] == pytest.approx(sum(paare) / 4, abs=1e-12)
        einzeln = preisanteile_aufzaehlung([y**s, g1**s, g1**s], z)[0]
        assert K.preisanteil([y], [g1], [1.0], s, z)[0] == pytest.approx(einzeln, abs=1e-12)


# --- Der Beste gewinnt --------------------------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("alpha", C.ALPHAS)
def test_closed_forms_with_one_prize(alpha):
    k = K.kennzahlen_beste(alpha, 0.0)
    assert k.guete_alle == pytest.approx(300 * alpha / (alpha + 2), rel=1e-9)
    assert k.sieger == pytest.approx(300 * alpha / (3 * alpha + 2), rel=1e-9)


@pytest.mark.parametrize("alpha,z", [(1.0, 0.5), (2.0, 0.25), (2.0, 0.5), (4.0, 0.1)])
def test_quadrature_against_a_sample(alpha, z):
    """Ziehen statt integrieren: drei Ränge gleichverteilt, der höchste gewinnt."""
    rng = SplitMix64(2024)
    u = np.array([rng.random() for _ in range(3 * 100_000)]).reshape(-1, 3)
    y = (1 - 3 * z) * u**2 + 2 * z * u
    g = 100 * y ** (1 / alpha)
    ordnung = np.argsort(u, axis=1)
    sieger = np.take_along_axis(g, ordnung[:, 2:3], axis=1).mean()
    zweiter = np.take_along_axis(g, ordnung[:, 1:2], axis=1).mean()
    k = K.kennzahlen_beste(alpha, z)
    assert k.guete_alle == pytest.approx(g.sum(axis=1).mean(), abs=0.5)
    assert k.sieger == pytest.approx(sieger, abs=0.3)
    assert k.zweiter == pytest.approx(zweiter, abs=0.3)


@pytest.mark.parametrize("alpha,z", [(1.0, 0.0), (1.5, 0.2), (2.0, 0.5), (4.0, 0.45)])
def test_winner_takes_all_is_an_equilibrium(alpha, z):
    """Gegen zwei, deren Rang gleichverteilt ist, bringt jede Güte genau den Nutzen null, höhere weniger."""
    y = np.linspace(0, 1 - z, 2001)
    # Rang u zu Kosten y: Umkehrung von (1 - 3z) u² + 2 z u = y auf [0, 1]; für y über y(1) = 1 - z gilt u = 1
    raster = np.linspace(0, 1, 20001)
    u = np.interp(y, K.kosten_beste(raster, z), raster)
    preis = (1 - z) * u**2 + z * 2 * u * (1 - u)
    assert np.max(np.abs(preis - y)) < 1e-6
    assert K.kosten_beste(1.0, z) == pytest.approx(1 - z)
    assert np.all(np.diff(K.kosten_beste(raster, z)) >= -1e-12)


def test_every_alpha_and_size_second_prize_raises_total_only_above_one_and_always_lowers_the_winner():
    for alpha in C.ALPHAS:
        zeilen = ev.kurve_beste(alpha)
        assert len(zeilen) == 51
        guete = [z["guete_alle"] for z in zeilen]
        sieger = [z["sieger"] for z in zeilen]
        assert all(b < a - 1e-9 for a, b in zip(sieger, sieger[1:])), alpha
        if alpha == 1.0:
            assert max(guete) - min(guete) < 1e-9 and guete[0] == pytest.approx(100.0)
        else:
            assert all(b > a + 1e-9 for a, b in zip(guete, guete[1:])), alpha


def test_split_job_is_best_with_one_prize():
    """Nutzt man beide Konzepte, gewichtet mit den Preisanteilen, ist bei „der Beste gewinnt“ ein Preis am besten (alle Reglerstellungen)."""
    for alpha in C.ALPHAS:
        werte = []
        for zweit in C.ZWEIT_BESTE:
            z = zweit / 100
            k = K.kennzahlen_beste(alpha, z)
            werte.append((1 - z) * k.sieger + z * k.zweiter)
        assert int(np.argmax(werte)) == 0, alpha


# --- Ohne Würfeln -------------------------------------------------------------------------------------------------------------------------------

def nutzen_gegen_gleiche(y_eigen, y_gegner, s, z):
    """Eigene Formel: Anteil über alle sechs Reihenfolgen, numpy."""
    t = np.atleast_1d(y_eigen) ** s
    w = y_gegner**s
    erster = t / (t + 2 * w)
    zweiter = 2 * (w / (t + 2 * w)) * (t / (t + w))
    return (1 - z) * erster + z * zweiter - y_eigen


def reine_faelle():
    faelle = []
    for r in C.R_STUFEN:
        if math.isinf(r):
            continue
        for zweit in C.ZWEIT_JURY:
            if K.ist_rein(r / 2, zweit / 100):
                faelle.append((r, zweit))
    return faelle


def test_no_deviation_pays_at_any_pure_point_of_the_slider():
    assert len(reine_faelle()) == 47
    gitter = np.linspace(0, 1, 100_001)
    for r, zweit in reine_faelle():
        s, z = r / 2, zweit / 100
        y = K.reine_stufe(s, z)
        eigen = 1 / 3 - y
        assert nutzen_gegen_gleiche(gitter, y, s, z).max() <= eigen + 1e-9, (r, zweit)


def test_no_deviation_pays_on_a_finer_grid_of_pure_points():
    gitter = np.linspace(0, 1, 20_001)
    for r in np.arange(0.5, 4.81, 0.1):
        s = float(r) / 2
        start = max(0.0, K.z_stern(s)) if s > 1.5 else 0.0
        for z in np.linspace(start, 0.5, 11):
            y = K.reine_stufe(s, float(z))
            assert nutzen_gegen_gleiche(gitter, y, s, float(z)).max() <= 1 / 3 - y + 1e-9, (r, z)


def test_beyond_the_band_the_pure_point_breaks():
    """Negativkontrolle: unter z* lohnt Abweichen."""
    s = 2.0
    z = K.z_stern(s) - 0.1
    y = K.reine_stufe(s, z)
    gitter = np.linspace(0, 1, 100_001)
    assert nutzen_gegen_gleiche(gitter, y, s, z).max() > 1 / 3 - y + 1e-4


def test_inequality_of_the_proof_at_the_fitting_prize():
    """3 t^(1−p) ((1−σ) t + 1 + σ) <= (t+1)(t+2) mit p = 1/s und σ = z* = 4/3 − 2p, Gleichheit bei t = 1."""
    t = np.concatenate([[1e-9, 1e-4], np.linspace(0.001, 40, 40_000), [1e3, 1e6]])
    for s in np.linspace(1.5, 2.4, 91):
        p = 1 / s
        sigma = 4 / 3 - 2 * p
        links = 3 * t ** (1 - p) * ((1 - sigma) * t + 1 + sigma)
        assert np.all(links <= (t + 1) * (t + 2) * (1 + 1e-12)), s
        assert 3 * ((1 - sigma) + 1 + sigma) == pytest.approx(6.0)
    assert np.isclose(3 * ((1 - (4 / 3 - 1.0)) + 1 + (4 / 3 - 1.0)), 6.0)


def test_derivative_of_the_winner_at_no_second_prize():
    """dE1/dσ bei σ = 0 ist −300/((1+α)(2+3α)) (je 100), per Differenzenquotient."""
    for alpha in C.ALPHAS:
        h = 1e-6
        steigung = (K.kennzahlen_beste(alpha, h).sieger - K.kennzahlen_beste(alpha, 0.0).sieger) / h
        assert steigung == pytest.approx(-300 / ((1 + alpha) * (2 + 3 * alpha)), rel=1e-3), alpha


def test_winner_is_concave_in_the_second_prize():
    for alpha in C.ALPHAS:
        sieger = np.array([K.kennzahlen_beste(alpha, z / 100).sieger for z in range(51)])
        assert np.all(np.diff(sieger, 2) < 1e-9), alpha
