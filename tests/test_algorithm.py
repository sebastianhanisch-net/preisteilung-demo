"""Kern gegen die Handrechnung: drei Bewerber, Güte x (1 = 100) kostet x² vom Preis (Preissumme 1), und Gegenproben an einfachen Fällen."""

import math

import numpy as np
import pytest

import pte_evaluation as ev
import pte_kern as K

# A) Der Beste gewinnt. Ein Preis: man gewinnt, wenn beide anderen darunter liegen, F(x)² = x², also x gleichverteilt.


def test_hand_a_one_prize():
    k = K.kennzahlen_beste(2.0, 0.0)
    assert k.guete_alle == pytest.approx(150.0, abs=1e-9)      # 3 · E[x] = 3 · 1/2
    assert k.sieger == pytest.approx(75.0, abs=1e-9)           # E[max von 3 gleichverteilten] = 3/4
    assert k.kosten_alle == pytest.approx(100.0, abs=1e-9)     # niemandem bleibt etwas


def test_hand_a_two_halves():
    """½ · (1 − (1 − F)²) = x², also F(x) = 1 − √(1 − 2x²). Zusammen 3·(π/4)/√2, Sieger 3/√2·(5π/16 − 2/3)."""
    k = K.kennzahlen_beste(2.0, 0.5)
    assert k.guete_alle == pytest.approx(100 * 3 * (math.pi / 4) / math.sqrt(2), abs=1e-6)
    assert k.sieger == pytest.approx(100 * 3 / math.sqrt(2) * (5 * math.pi / 16 - 2 / 3), abs=1e-6)
    assert round(k.guete_alle, 1) == 166.6 and round(k.sieger, 1) == 66.8


# B) r = 4 (Gewicht x⁴ = Kosten²). Die anderen zahlen je ⅓ der Preissumme, man selbst w-mal so viel.

A_HALB = [1.0 / 3.0]


@pytest.mark.parametrize("w", [0.2, 0.5, 1.0, 1.5, 2.0, 3.0])
def test_hand_b_two_prizes_two_thirds_and_one_third(w):
    nutzen = K.ertrag(w / 3.0, A_HALB, [1.0], 2.0, 1.0 / 3.0)[0]
    assert nutzen == pytest.approx(-w * (w - 1) ** 2 / (3 * (1 + w * w)), abs=1e-12)
    assert nutzen <= 1e-12                                       # niemand weicht ab
    assert K.reine_stufe(2.0, 1.0 / 3.0) == pytest.approx(1.0 / 3.0)


@pytest.mark.parametrize("w", [0.5, 1.0, 1.5, 2.0, 3.0])
def test_hand_b_one_prize(w):
    nutzen = K.ertrag(w / 3.0, A_HALB, [1.0], 2.0, 0.0)[0]
    # beim einen Preis hat jeder im Kandidaten-Gleichgewicht Nutzen 1/3 − 1/3 = 0
    assert nutzen == pytest.approx(-w * (w - 1) * (w - 2) / (3 * (w * w + 2)), abs=1e-12)


def test_hand_b_one_prize_deviation_pays():
    assert K.ertrag(0.5, A_HALB, [1.0], 2.0, 0.0)[0] == pytest.approx(1.0 / 34.0, abs=1e-12)    # w = 1,5


def test_hand_b_totals_of_the_app():
    """Güte je Kopf √(1/3) = 0,577, zusammen 173,2, Sieger 57,7."""
    k = ev.stand_jury(4.0, 100.0 / 3.0).kennzahlen
    assert k.guete_alle == pytest.approx(300 / math.sqrt(3), abs=1e-9)
    assert k.sieger == pytest.approx(100 / math.sqrt(3), abs=1e-9)
    assert k.ertrag_je == pytest.approx(0.0, abs=1e-9)


# Gegenproben an einfachen Fällen


def test_prize_shares_of_three_equal_bidders_add_up_to_one():
    for s, z in ((0.5, 0.0), (1.5, 0.3), (2.4, 0.5)):
        anteil = K.preisanteil([0.2], [0.2], [1.0], s, z)[0]
        assert anteil == pytest.approx(1.0 / 3.0)


def test_zero_effort_against_positive_opponents_wins_nothing():
    assert K.preisanteil([0.0], [0.2], [1.0], 2.0, 0.5)[0] == 0.0


def test_upper_bound_of_total_quality():
    assert K.obergrenze(1.0) == pytest.approx(100.0)
    assert K.obergrenze(2.0) == pytest.approx(300 / math.sqrt(3))


def test_reine_stufe_is_the_first_order_condition():
    """Numerische Ableitung des Nutzens am symmetrischen Punkt ist null."""
    for s, z in ((1.0, 0.0), (1.5, 0.2), (2.0, 0.4)):
        y = K.reine_stufe(s, z)
        h = 1e-6
        links, rechts = K.ertrag([y - h, y + h], [y], [1.0], s, z)
        assert (rechts - links) / (2 * h) == pytest.approx(0.0, abs=1e-6)


def test_z_stern_leaves_nothing():
    for s in (1.6, 1.8, 2.0, 2.2, 2.4):
        assert K.reine_stufe(s, K.z_stern(s)) == pytest.approx(1.0 / 3.0)


def test_kennzahlen_of_a_single_stage():
    k = K.kennzahlen_stufen(np.array([0.25]), np.array([1.0]), 2.0, 2.0)
    assert k.guete_alle == pytest.approx(150.0)
    assert k.sieger == k.zweiter == pytest.approx(50.0)
    assert k.maximum == pytest.approx(50.0)
    assert k.kosten_alle == pytest.approx(75.0) and k.ertrag_je == pytest.approx(25.0 / 3.0)
