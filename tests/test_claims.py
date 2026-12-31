"""Jede Zahl aus README, App-Texten, Hilfetexten und Preset-Fazits wird hier nachgerechnet."""

import math
import re
from pathlib import Path

import numpy as np
import pytest

import pte_constants as C
import pte_evaluation as ev
import pte_kern as K
import pte_presets as P
import pte_tabelle as T

WURZEL = Path(__file__).resolve().parent.parent
README = (WURZEL / "README.md").read_text(encoding="utf-8")
APP = (WURZEL / "app.py").read_text(encoding="utf-8")
INF = C.UNENDLICH


def z(x, stellen=1):
    return ev.zahl(x, stellen)


def paar(k):
    return f"{z(k.guete_alle)} / {z(k.sieger)}"


def beste(alpha, zweit):
    return ev.stand_beste(alpha, zweit).kennzahlen


def jury(r, zweit):
    return ev.stand_jury(r, zweit).kennzahlen


def zeile(text, anfang):
    treffer = [zl for zl in text.splitlines() if zl.startswith(anfang)]
    assert treffer, anfang
    return treffer


# --- Voraussetzungen und feste Sätze --------------------------------------------------------------------------------------------------------------

def test_assumptions_are_the_same_in_readme_and_app():
    assert C.VORAUSSETZUNGEN in README
    assert "C.VORAUSSETZUNGEN" in APP


def test_quality_is_not_money():
    assert K.kosten(50.0, 2.0) == pytest.approx(25.0)
    assert "bei α = 2 kostet Güte 50 nur 25" in README
    assert ev.satz_guete_und_geld(2.0).endswith("Güte 50 nur 25,0, Güte 100 kostet 100.")


def test_cost_form_names():
    namen = {1.0: "das Doppelte", 1.5: "2,8", 2.0: "Vierfache", 2.5: "5,7", 3.0: "Achtfache", 3.5: "11,3", 4.0: "16"}
    for alpha, wort in namen.items():
        assert wort in APP.split("ALPHA_NAMEN = {")[1].split("}")[0]
    assert [round(2**a, 1) for a in (1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0)] == [2.0, 2.8, 4.0, 5.7, 8.0, 11.3, 16.0]


def test_slider_ranges_named_in_readme():
    assert C.ALPHAS == (1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0)
    assert (C.ZWEIT_BESTE[0], C.ZWEIT_BESTE[-1], len(C.ZWEIT_BESTE)) == (0, 50, 51)
    assert [ev.r_text(r) for r in C.R_STUFEN] == ["2", "3", "3,6", "4", "4,4", "4,8", "5", "6", "der Beste gewinnt"]
    assert len(C.ZWEIT_JURY) == 14 and "14 Größen" in README and "14 gerechneten Größen" in APP
    assert [ev.preis_text(C.ZWEIT_JURY[i]) for i in (5, 8, 11)] == ["22,2", "33,3", "42,4"]
    assert len(C.PRESETS) == 6 and "Sechs Beispiele" in README
    assert "`?alpha=2&zweit=50&r=4&zweit2=33.3`" in README
    assert "&".join(f"{s.url_param}={P.adresswert(s.default)}" for s in P.SETTING_SPECS.values()) == "alpha=2&zweit=50&r=4&zweit2=33.3"


def test_fitting_sizes_at_the_named_sharpness():
    for r, text in ((3.6, "22,2"), (4.0, "33,3"), (4.4, "42,4")):
        assert ev.preis_text(K.passender_zweiter_preis(r)) == text
        assert K.passender_zweiter_preis(r) == pytest.approx(100 * (4 / 3 - 4 / r), abs=1e-9)
    assert [ev.preis_text(K.passender_zweiter_preis(r)) for r in (2.0, 3.0, 4.8, 5.0, 6.0, INF)] == ["0", "0", "50", "50", "50", "50"]


# --- Tabellen der README ---------------------------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("alpha", [1.0, 1.5, 2.0, 4.0])
def test_readme_table_winner_takes_all(alpha):
    name = z(alpha, 1).replace(",0", "")
    teile = [paar(beste(alpha, zw)) for zw in (0, 25, 50)]
    assert f"| {name} | " + " | ".join(teile) + " |" in README


@pytest.mark.parametrize("r", [2.0, 3.0, 3.6, 4.0, 4.4, 4.8, 5.0, 6.0, INF])
def test_readme_table_blurred_jury(r):
    passend = K.passender_zweiter_preis(r)
    eins, halbe = jury(r, 0.0), jury(r, 50.0)
    mit = jury(r, passend)
    name = "der Beste" if math.isinf(r) else ev.r_text(r)
    wort = "keiner" if passend == 0 else ev.preis_text(passend)
    letzte = "wie passend" if passend == 50 else paar(halbe)
    mitte = "wie ein Preis" if passend == 0 else paar(mit)
    assert f"| {name} | {paar(eins)} | {wort} | {mitte} | {letzte} |" in README


def test_passing_size_is_the_best_of_the_computed_ones():
    grenze = K.obergrenze(2.0)
    assert z(grenze) == "173,2"
    for r in C.R_STUFEN:
        werte = [jury(r, zw).guete_alle for zw in C.ZWEIT_JURY]
        passend = K.passender_zweiter_preis(r)
        assert jury(r, passend).guete_alle >= max(werte) - 1e-9, r
        if 3.6 <= r <= 4.8:
            assert jury(r, passend).guete_alle == pytest.approx(grenze, abs=1e-6)
        elif not math.isinf(r) and r > 4.8 or math.isinf(r):
            assert jury(r, passend).guete_alle < grenze - 0.5


def test_total_quality_rises_to_the_fitting_size_then_falls_and_winner_always_falls():
    for r in (3.6, 4.0, 4.4, 4.8, 5.0, 6.0, INF):
        passend = K.passender_zweiter_preis(r)
        werte = [jury(r, zw) for zw in C.ZWEIT_JURY]
        guete = [k.guete_alle for k in werte]
        sieger = [k.sieger for k in werte]
        assert all(b < a - 1e-9 for a, b in zip(sieger, sieger[1:])), r
        k = C.ZWEIT_JURY.index(passend)
        assert all(b > a - 1e-9 for a, b in zip(guete[:k], guete[1 : k + 1])), r
        assert all(b < a + 1e-9 for a, b in zip(guete[k:], guete[k + 1 :])), r


def test_up_to_three_every_second_prize_lowers_both():
    for r in (2.0, 3.0):
        werte = [jury(r, zw) for zw in C.ZWEIT_JURY]
        assert all(b.guete_alle < a.guete_alle and b.sieger < a.sieger for a, b in zip(werte, werte[1:])), r


def test_from_sharpness_three_point_six_the_fitting_prize_trades():
    for r in (3.6, 4.0, 4.4, 4.8, 5.0, 6.0, INF):
        eins, mit = jury(r, 0.0), jury(r, K.passender_zweiter_preis(r))
        assert mit.guete_alle > eins.guete_alle + 1 and mit.sieger < eins.sieger - 1, r


@pytest.mark.parametrize("r,schwelle", [(3.6, 36), (4.0, 49)])
def test_too_large_second_prize(r, schwelle):
    eins = jury(r, 0.0).guete_alle
    s = r / 2

    def rein(zweit):
        a = np.array([K.reine_stufe(s, zweit / 100)])
        return K.kennzahlen_stufen(a, np.array([1.0]), s, 2.0).guete_alle

    unten, oben = K.passender_zweiter_preis(r), 50.0
    assert rein(oben) < eins < rein(unten)
    for _ in range(50):
        mitte = 0.5 * (unten + oben)
        unten, oben = (mitte, oben) if rein(mitte) > eins else (unten, mitte)
    assert round(oben) == schwelle
    assert f"rund {schwelle}" in README
    halbe = jury(r, 50.0).guete_alle
    assert f"nur {z(halbe)} statt {z(eins)}" in README


def test_highest_concept_is_at_most_that_far_above_the_winner():
    abstand = []
    for r in C.R_STUFEN:
        for zw in C.ZWEIT_JURY:
            k = jury(r, zw)
            abstand.append(k.maximum - k.sieger)
    assert 0.35 < max(abstand) <= 0.36
    assert "um höchstens 0,36" in README and "um höchstens 0,36" in APP
    for alpha in C.ALPHAS:
        for zw in (0, 25, 50):
            k = beste(alpha, zw)
            assert k.maximum == k.sieger


def test_deviation_gain_of_all_precomputed_points():
    assert len(T.punkte()) == 65 and "65" in README and "An allen 65" in README
    gewinne = [K.abweichungsgewinn(a, p, r / 2, zw / 100)[0] for r, zw, a, p in T.punkte()]
    assert max(gewinne) < 0.001 and "weniger als 0,001" in README
    stufen = [len(a) for _, _, a, _ in T.punkte()]
    assert (min(stufen), max(stufen)) == (2, 23) and "2 bis 23 Stufen" in README and "2 bis 23 Stufen" in APP


def test_both_concepts_used():
    k = beste(2.0, 50)
    assert z(0.5 * (k.sieger + k.zweiter)) == "62,5" and z(beste(2.0, 0).sieger) == "75,0"
    assert "62,5 statt 75,0" in README and "62,5 statt 75,0" in APP


def test_readme_names_the_sharpness_names_in_text():
    assert "Jury-Schärfe 3,6 oder mehr" in README and "Bis zur Jury-Schärfe 3 ist ein einziger Preis" in README
    assert "Von r = 3,6 bis 4,8" in README and "(173,2)" in APP


# --- Zwei treten an ------------------------------------------------------------------------------------------------------------------------------

def bester_dritter(y_zu_zweit_stuetzen, s):
    """Bester Ertrag eines Dritten gegen zwei mit sicherer Güte y (ein Preis), Raster, eigene Rechnung."""
    y = np.linspace(1e-6, 1.0, 20001)
    w = y_zu_zweit_stuetzen**s
    return float(np.max(y**s / (y**s + 2 * w) - y))


def test_two_of_three_from_sharpness_two_point_seven():
    for s, gewinnt in ((1.34, True), (1.35, True), (1.36, False), (2.0, False)):
        assert (bester_dritter(s / 4, s) > 1e-7) is gewinnt, s
    assert round(2 * 1.3505, 1) == 2.7
    assert "bei α = 2, mit einem Preis, ab Jury-Schärfe rund 2,7" in README and "Bei Kosten α = 2 gibt es mit einem Preis ab Jury-Schärfe rund 2,7" in APP


def test_two_of_three_values():
    # zu zweit ohne Würfeln y = s/4 (r = 4: s = 2), beim Besten würfeln die beiden gleichverteilt in y
    y = 0.5
    guete = 2 * 100 * math.sqrt(y)
    sieger = 100 * math.sqrt(y)
    assert (z(guete), z(sieger)) == ("141,4", "70,7")
    assert bester_dritter(y, 2.0) <= 0.0
    u = (np.arange(200000) + 0.5) / 200000
    g = 100 * np.sqrt(u)
    assert z(2 * g.mean()) == "133,3" and z(np.mean(g * 2 * u)) == "80,0"
    assert np.all(u**2 - u <= 0)                        # Dritter: Gewinnchance u², Kosten u
    for text in (README, APP):
        for zahl_ in ("141,4", "70,7", "133,3", "80,0"):
            assert zahl_ in text
    for r, ga, sg in ((4.0, guete, sieger), (INF, 2 * g.mean(), np.mean(g * 2 * u))):
        mit = jury(r, K.passender_zweiter_preis(r))
        assert mit.guete_alle > ga and mit.sieger < sg
    assert "(173,2 bzw. 166,6)" in APP and "(57,7 bzw. 66,8)" in APP
    assert z(jury(INF, 50).guete_alle) == "166,6" and z(jury(4.0, 100 / 3).sieger) == "57,7"


# --- Voreinstellungen und Hilfetexte -----------------------------------------------------------------------------------------------------------

def preset_kennzahlen(name):
    preset = C.PRESETS[name]
    if "alpha" in preset:
        return beste(preset["alpha"], preset["zweit"]), beste(preset["alpha"], 0)
    return jury(preset["r"], preset["zweit_jury"]), jury(preset["r"], 0.0)


ERWARTET = {
    "Ein Preis": ("150,0", "75,0", "150,0", "75,0"),
    "Zwei halbe Preise": ("166,6", "66,8", "150,0", "75,0"),
    "Jeder Punkt gleich teuer": ("100,0", "45,0", "100,0", "60,0"),
    "Passender zweiter Preis": ("173,2", "57,7", "158,9", "65,3"),
    "Zu großer zweiter Preis": ("150,0", "50,0", "161,9", "63,1"),
    "Kein zweiter Preis": ("158,9", "65,3", "158,9", "65,3"),
}


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_preset_values_and_help_texts(name):
    k, ein = preset_kennzahlen(name)
    assert (z(k.guete_alle), z(k.sieger), z(ein.guete_alle), z(ein.sieger)) == ERWARTET[name]
    hilfe = C.PRESET_HELP[name]
    zahlen = re.findall(r"\d+,\d", hilfe)
    erlaubt = set(ERWARTET[name]) | {"33,3", "3,6"}
    assert zahlen and set(zahlen) <= erlaubt, (name, zahlen)
    assert ERWARTET[name][0] in hilfe and ERWARTET[name][1] in hilfe


def test_preset_help_numbers_that_are_not_key_figures():
    assert C.PRESETS["Passender zweiter Preis"]["zweit_jury"] == pytest.approx(100 / 3)
    assert C.PRESETS["Zu großer zweiter Preis"]["r"] == 3.6


# --- Texte mit Literaturzahlen ------------------------------------------------------------------------------------------------------------------

def test_letina_exponent():
    """r(3) = (n − 1)/(H_n − 1) = 2/(1/2 + 1/3) = 2,4."""
    assert 2 / (1 / 2 + 1 / 3) == pytest.approx(2.4)
    for text in (README, APP):
        assert "hoch 2,4" in text and "der passende zweite Preis 50" in text and "Gewinngewicht" not in text
    # bei r = 2,4 α sind die zwei gleichen Preise genau z*
    assert 100 * K.z_stern(2.4) == pytest.approx(50.0)


def test_no_claims_from_works_that_were_not_read():
    """Schweinzer/Segev kommt nicht vor; Barut/Kovenock nur so, wie die gelesene Übersicht (DKS 3.3) sie wiedergibt."""
    for text in (README, APP):
        assert "Schweinzer" not in text
        assert "geben Barut und Kovenock (1998) so wieder: Gewinnt sicher der höchste Aufwand, sind alle" in text
        assert "der Letzte nichts, dann gibt jede Aufteilung dieselbe erwartete" in text


def test_the_equal_sum_needs_that_the_highest_effort_wins():
    """Bei α = 1 ist die Aufwandssumme nur dann von der Aufteilung unabhängig: mit r = 1 ist sie es nicht."""
    def summe(z):
        a = np.array([K.reine_stufe(1.0, z)])
        return K.kennzahlen_stufen(a, np.array([1.0]), 1.0, 1.0).guete_alle

    assert (round(summe(0.0), 1), round(summe(0.5), 1)) == (66.7, 41.7)
    assert beste(1.0, 0).guete_alle == pytest.approx(beste(1.0, 50).guete_alle)


def test_literature_statements_carry_their_preconditions():
    for text in (README, APP):
        assert "wenn der Beste sicher gewinnt" in text                                # Moldovanu und Sela
        assert "linearen Kosten und wenn der Beste gewinnt" in text                   # Chawla, Hartline und Sivan
    assert "unabhängig gleich verteilten" in README and "unabhängig gleich verteilten" in APP


def test_cost_share_is_not_the_quality():
    """Rang 0,5 bei α = 2 ohne zweiten Preis: Kostenanteil 0,25, Güte 50."""
    y = float(K.kosten_beste(0.5, 0.0))
    assert y == pytest.approx(0.25) and float(K.guete(y, 2.0)) == pytest.approx(50.0)
    assert "der Kostenanteil zum Rang u ist" in README and "die Güte 100 · y(u)^(1/α)" in README
    assert "Der Kostenanteil zum Rang $u$ ist" in APP
    assert "Mehr Güte kostet mehr Aufwand" in APP and "Güte ist Aufwand" not in APP


def test_links_carry_the_titles_of_the_linked_demos():
    link = "[Bietergemeinschaften: Wer teilt wie?](https://sebastianhanisch-bietergemeinschaft-demo.streamlit.app)"
    assert link in README and link in APP
    assert "Schadet Größe" not in README + APP


def test_added_preconditions_are_stated():
    assert "Kosten der Ausführung sind nicht gesondert gerechnet" in C.VORAUSSETZUNGEN
    assert "nicht bewiesen, dass es das einzige ist" in C.VORAUSSETZUNGEN
    for text in (README, APP):
        assert "genauso viel wert wie das Geld" in text


def test_precomputed_range_and_pdf_wording():
    assert sorted({r for r, _, _, _ in T.punkte()}) == [3.6, 4.0, 4.4, 4.8, 5.0, 6.0]
    assert "Die vorgerechneten Werte (r von 3,6 bis 6)" in README
    assert "ein PDF mit den Werten der Einstellung" in README and "PDF-Export, die Kernfrage" not in README


def test_derived_formulas_named_in_readme():
    for alpha in (1.0, 2.0, 3.0):
        r = 2.0 * alpha
        assert 100 * K.z_stern(r / alpha) == pytest.approx(100 * (4 / 3 - 2 * alpha / r))
        assert K.obergrenze(alpha) == pytest.approx(300 * (1 / 3) ** (1 / alpha))
    assert "300 · (1/3)^(1/α)" in README and "100 · (4/3 − 2α/r)" in README


def test_the_number_of_tests_in_the_readme(request):
    """Gilt nur beim Lauf der ganzen Suite; bei einer Auswahl von Dateien wird übersprungen."""
    gesammelt = {item.path.name for item in request.session.items}
    if gesammelt != {p.name for p in (WURZEL / "tests").glob("test_*.py")}:
        pytest.skip("nur bei der ganzen Suite prüfbar")
    treffer = re.search(r"\n(\d+) Tests in `tests/`", README)
    assert treffer and int(treffer.group(1)) == len(request.session.items)
