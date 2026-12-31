"""Ränder: keine Teilung, zwei gleiche Preise, Grenzen der Bänder, Nullen, Einrasten, fehlende Punkte."""

import math

import numpy as np
import pytest

import pte_constants as C
import pte_evaluation as ev
import pte_kern as K
import pte_presets as P
import pte_tabelle as T
from pte_visualization import PLOT_HOEHE_PX, figur_zweiter_preis


def test_band_boundaries_are_inclusive():
    assert K.ist_rein(1.5, 0.0) and K.ist_rein(1.5, 0.5)
    assert not K.ist_rein(1.5 + 1e-6, 0.0)
    for s in (1.8, 2.0, 2.2):
        assert K.ist_rein(s, K.z_stern(s)) and not K.ist_rein(s, K.z_stern(s) - 1e-4)
    assert K.ist_rein(2.4, 0.5) and not K.ist_rein(2.4, 0.49)
    assert not K.ist_rein(2.5, 0.5)


def test_z_stern_at_the_band_ends():
    assert K.z_stern(1.5) == pytest.approx(0.0, abs=1e-12)
    assert K.z_stern(2.4) == pytest.approx(0.5)


def test_grid_points_exactly_at_z_star_are_pure():
    for r, zweit in ((3.6, 200 / 9), (4.0, 100 / 3), (4.4, 1400 / 33), (4.8, 50.0)):
        assert ev.stand_jury(r, zweit).art == "rein", r


def test_the_three_kinds():
    assert ev.stand_jury(2.0, 25.0).art == "rein"
    assert ev.stand_jury(6.0, 0.0).art == "gemischt"
    assert ev.stand_jury(C.UNENDLICH, 25.0).art == "beste"
    assert ev.stand_jury(C.UNENDLICH, 25.0).a is None and ev.abweichungsgewinn(ev.stand_jury(C.UNENDLICH, 25.0)) is None
    assert ev.abweichungsgewinn(ev.stand_jury(2.0, 0.0)) == pytest.approx(0.0, abs=1e-6)


def test_no_effort_no_prize_against_two_positive():
    assert K.preisanteil([0.0], [0.3, 0.01], [0.5, 0.5], 1.8, 0.5)[0] == 0.0


def test_tiny_stages_do_not_underflow():
    anteil = K.preisanteil([1e-17], [1e-17], [1.0], 3.0, 0.3)[0]
    assert anteil == pytest.approx(1 / 3)


def test_two_equal_prizes_and_one_prize_at_every_alpha():
    for alpha in C.ALPHAS:
        for z in (0.0, 0.5):
            k = K.kennzahlen_beste(alpha, z)
            assert np.isfinite([k.guete_alle, k.sieger, k.zweiter]).all()
            assert 0 < k.zweiter <= k.sieger <= k.guete_alle <= K.obergrenze(alpha) + 1e-9
            assert k.kosten_alle == pytest.approx(100.0, abs=1e-6)


def test_quadrature_is_stable():
    for alpha in (1.0, 1.5, 2.5, 4.0):
        for z in (0.0, 0.01, 0.25, 0.5):
            a, b = K.kennzahlen_beste(alpha, z, 200), K.kennzahlen_beste(alpha, z, 600)
            assert a.guete_alle == pytest.approx(b.guete_alle, abs=1e-6) and a.sieger == pytest.approx(b.sieger, abs=1e-6), (alpha, z)


def test_passing_size_always_is_a_slider_position():
    for r in list(np.linspace(1.0, 8.0, 71)) + [C.UNENDLICH]:
        assert K.passender_zweiter_preis(float(r)) in C.ZWEIT_JURY


def test_missing_point_is_an_error():
    with pytest.raises(KeyError):
        T.stufen(3.6, 25.0)


def test_snapping_of_permalink_values():
    spec = P.SETTING_SPECS["zweit_jury_wahl"]
    assert P.einrasten(33.3, spec) == pytest.approx(100 / 3) and P.einrasten(22.2, spec) == pytest.approx(200 / 9)
    assert P.einrasten(1000, spec) == 50.0 and P.einrasten(-5, spec) == 0.0 and P.einrasten(2.5, spec) == 0.0       # Gleichstand: kleiner
    r = P.SETTING_SPECS["r_wahl"]
    assert P.einrasten(math.inf, r) == C.UNENDLICH and P.einrasten(-math.inf, r) == 2.0 and P.einrasten(100, r) == 6.0
    assert P.einrasten(math.inf, P.SETTING_SPECS["alpha_wahl"]) == 4.0


def test_address_values():
    assert P.adresswert(C.UNENDLICH) == "inf" and P.adresswert(100 / 3) == "33.3" and P.adresswert(2.0) == "2" and P.adresswert(1400 / 33) == "42.4"


def test_labels_of_the_charts_stay_clear_of_lines_and_curve():
    """An jeder Reglerstellung: Linienbeschriftungen über der Zeichenfläche, die Zahl an der Raute auf keiner waagrechten Linie."""
    faelle = [(ev.kurve_beste(alpha), float(z), K.obergrenze(2.0) if alpha == 2.0 else None) for alpha in C.ALPHAS for z in C.ZWEIT_BESTE]
    faelle += [(ev.kurve_jury(r), z, K.obergrenze(C.ALPHA_JURY)) for r in C.R_STUFEN for z in C.ZWEIT_JURY]
    for zeilen, zweit, grenze in faelle:
        zeile = next(z for z in zeilen if z["zweit"] == zweit)
        for mass in ("guete_alle", "sieger"):
            obergrenze = grenze if mass == "guete_alle" else None
            fig = figur_zweiter_preis(zeilen, mass, zweit, zeile[mass], zeilen[0][mass], obergrenze)
            assert all(a.yref == "paper" and a.y >= 1 for a in fig.layout.annotations)
            lage = fig.data[1].textposition
            unten, oben = fig.layout.yaxis.range
            for linie in [zeilen[0][mass]] + ([] if obergrenze is None else [obergrenze]):
                abstand = (linie - zeile[mass]) * PLOT_HOEHE_PX / (oben - unten)
                if lage.startswith("top"):
                    assert not 3.0 < abstand < 30.0, (mass, zweit, lage)
                if lage.startswith("bottom"):
                    assert not 3.0 < -abstand < 30.0, (mass, zweit, lage)
