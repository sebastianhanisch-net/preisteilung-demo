"""Die Verdikte als reine Funktionen: Schwellen und jede Zahl im Text an handgesetzten Werten."""

import pytest

import pte_constants as C
import pte_evaluation as ev


def test_number_formats():
    assert ev.zahl(150.04) == "150,0" and ev.zahl(-0.01) == "0,0" and ev.zahl(1 / 3, 3) == "0,333"
    assert ev.r_text(3.6) == "3,6" and ev.r_text(3.0) == "3" and ev.r_text(C.UNENDLICH) == "der Beste gewinnt"
    assert ev.preis_text(200 / 9) == "22,2" and ev.preis_text(100 / 3) == "33,3" and ev.preis_text(0) == "0" and ev.preis_text(1400 / 33) == "42,4"


def test_no_second_prize_is_the_comparison():
    art, text = ev.verdict_preis(150.0, 75.0, 150.0, 75.0, 0)
    assert art == "info" and "150,0" in text and "75,0" in text and "Vergleichswert" in text


def test_more_total_weaker_winner():
    art, text = ev.verdict_preis(166.6, 66.8, 150.0, 75.0, 50)
    assert art == "info"
    for teil in ("mehr Güte zusammen", "166,6 statt 150,0", "schwächer", "66,8 statt 75,0"):
        assert teil in text


def test_both_worse():
    art, text = ev.verdict_preis(150.0, 50.0, 161.9, 63.1, 50)
    assert art == "warning" and "weniger Güte zusammen" in text and "beiden Maßen" in text


def test_equal_total_weaker_winner():
    art, text = ev.verdict_preis(100.0, 45.0, 100.0, 60.0, 50)
    assert art == "warning" and "gleich viel" in text and "wie mit einem Preis" in text and "45,0 statt 60,0" in text


def test_more_total_same_winner_is_success():
    art, text = ev.verdict_preis(151.0, 75.0, 150.0, 75.0, 5)
    assert art == "success" and "gleich" in text


@pytest.mark.parametrize("alpha,gezeigt", [(2.5, "78,9"), (4.0, "85,7")])
def test_winner_that_is_only_weaker_in_later_digits(alpha, gezeigt):
    """Zweiter Preis 1: Der Sieger ist schwächer, gerundet aber gleich. Das heißt „kaum schwächer“ und ist kein Erfolg."""
    k, ein = ev.stand_beste(alpha, 1.0).kennzahlen, ev.stand_beste(alpha, 0.0).kennzahlen
    assert k.sieger < ein.sieger and ev.zahl(k.sieger) == ev.zahl(ein.sieger) == gezeigt
    art, text = ev.verdict_preis(k.guete_alle, k.sieger, ein.guete_alle, ein.sieger, 1)
    assert art == "info" and f"kaum schwächer (gerundet gleich: {gezeigt})" in text and "Siegers ist gleich" not in text


def test_no_slider_position_calls_a_weaker_winner_equal():
    for alpha in C.ALPHAS:
        ein = ev.stand_beste(alpha, 0.0).kennzahlen
        for zweit in (1, 2, 3):
            k = ev.stand_beste(alpha, float(zweit)).kennzahlen
            assert "Siegers ist gleich" not in ev.verdict_preis(k.guete_alle, k.sieger, ein.guete_alle, ein.sieger, zweit)[1], (alpha, zweit)


@pytest.mark.parametrize("delta,wort", [(0.0, "gleich viel"), (0.04, "gleich viel"), (0.11, "mehr"), (-0.11, "weniger")])
def test_threshold_uses_the_shown_digit(delta, wort):
    text = ev.verdict_preis(100.0 + delta, 40.0, 100.0, 60.0, 10)[1]
    assert wort in text


def test_passing_is_none():
    art, text = ev.verdict_passend(3.0, 0.0, 0.0, 173.2, 173.2, 173.2)
    assert art == "success" and "Ein Preis ist hier richtig" in text and "3" in text
    art, text = ev.verdict_passend(2.0, 10.0, 0.0, 130.0, 141.4, 141.4)
    assert art == "warning" and "Jeder zweite Preis schadet" in text and "141,4" in text


def test_passing_hit_and_proven():
    art, text = ev.verdict_passend(4.0, 100 / 3, 100 / 3, 173.2, 158.9, 173.2)
    assert art == "success" and "33,3 je 100" in text and "173,2" in text and "höchste mögliche" in text
    art, text = ev.verdict_passend(6.0, 50.0, 50.0, 170.1, 153.5, 170.1)
    assert art == "info" and "nicht erreicht" in text and "170,1" in text
    assert "Die beste gerechnete Größe des zweiten Preises (50 je 100)" in text


def test_too_large():
    art, text = ev.verdict_passend(3.6, 50.0, 200 / 9, 150.0, 161.9, 173.2)
    assert art == "warning" and "Zu groß" in text and "150,0" in text and "161,9" in text and "22,2" in text
    art, text = ev.verdict_passend(4.0, 45.0, 100 / 3, 162.8, 158.9, 173.2)
    assert art == "info" and "Größer als passend" in text and "162,8" in text and "173,2" in text


def test_too_small_and_none():
    art, text = ev.verdict_passend(4.0, 0.0, 100 / 3, 158.9, 158.9, 173.2)
    assert art == "info" and "hätte die Güte aller auf 173,2 gehoben" in text
    art, text = ev.verdict_passend(4.0, 10.0, 100 / 3, 164.7, 158.9, 173.2)
    assert art == "info" and "Kleiner als passend" in text and "164,7" in text and "173,2" in text


def reihe(r, passend, ge, g, se, s):
    return {"r": r, "passend": passend, "guete_ein": ge, "guete": g, "sieger_ein": se, "sieger": s}


def test_key_question_verdict():
    art, text = ev.verdict_kernfrage([reihe(2.0, 0, 141.4, 141.4, 47.1, 47.1), reihe(3.0, 0, 173.2, 173.2, 57.7, 57.7),
                                      reihe(4.0, 33.3, 158.9, 173.2, 65.3, 57.7)])
    assert art == "info" and "Bis zur Jury-Schärfe 3" in text and "an allen 1" in text and "schwächeres Konzept" in text


def test_key_question_verdict_when_not_every_stage_trades():
    zeilen = [reihe(4.0, 33.3, 150.0, 160.0, 60.0, 55.0), reihe(5.0, 50.0, 160.0, 150.0, 60.0, 55.0)]
    assert "an 1 von 2 Stufen" in ev.verdict_kernfrage(zeilen)[1]


def test_the_real_table_gives_the_message():
    art, text = ev.verdict_kernfrage(ev.kernfrage_zeilen())
    assert "Bis zur Jury-Schärfe 3" in text and "an allen 7" in text
    assert "teilt bei scharfer Jury, aber passend bemessen." in text


def test_money_sentence():
    assert "dasselbe" in ev.satz_guete_und_geld(1.0)
    assert "nur 12,5" in ev.satz_guete_und_geld(3.0)
