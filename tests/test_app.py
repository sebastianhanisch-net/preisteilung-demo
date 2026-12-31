"""End-to-end-Tests mit Streamlits AppTest: Start, jedes Preset, jeder Regler an den Rändern, beide Experimente, Permalink, PDF."""

import os
import re
import zlib

import pytest
from streamlit.testing.v1 import AppTest

import pte_constants as C
import pte_presets as P

APP_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))


def _fresh_app(**query) -> AppTest:
    at = AppTest.from_file(APP_PATH)
    for key, wert in query.items():
        at.query_params[key] = wert
    at.run(timeout=TIMEOUT)
    assert not at.exception, [str(e) for e in at.exception]
    return at


def metriken(at) -> list:
    return [(m.label, m.value) for m in at.metric]


def texte(at) -> str:
    return " ".join(e.value for art in ("success", "info", "warning", "markdown", "caption") for e in getattr(at, art))


def test_app_loads_with_both_experiments():
    at = _fresh_app()
    assert metriken(at) == [("Güte aller Konzepte zusammen", "166,6"), ("Konzept des Siegers", "66,8"),
                            ("Güte aller Konzepte zusammen", "173,2"), ("Konzept des Siegers", "57,7")]
    assert [m.delta for m in at.metric] == ["+16,6 gegen einen Preis", "-8,2 gegen einen Preis", "+14,3 gegen einen Preis", "-7,6 gegen einen Preis"]
    assert len(at.get("plotly_chart")) == 4


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_every_preset_runs_and_shows_its_values(name):
    at = _fresh_app()
    at.sidebar.button(key=f"preset_{name}").click().run(timeout=TIMEOUT)
    assert not at.exception, [str(e) for e in at.exception]
    werte = [v for _, v in metriken(at)]
    preset = C.PRESETS[name]
    stelle = 0 if "alpha" in preset else 2
    erwartet = {"Ein Preis": ["150,0", "75,0"], "Zwei halbe Preise": ["166,6", "66,8"], "Jeder Punkt gleich teuer": ["100,0", "45,0"],
                "Passender zweiter Preis": ["173,2", "57,7"], "Zu großer zweiter Preis": ["150,0", "50,0"], "Kein zweiter Preis": ["158,9", "65,3"]}
    assert werte[stelle : stelle + 2] == erwartet[name]


def test_verdicts_of_the_presets():
    at = _fresh_app()
    at.sidebar.button(key="preset_Zu großer zweiter Preis").click().run(timeout=TIMEOUT)
    assert any("Zu groß" in w.value for w in at.warning)
    at.sidebar.button(key="preset_Kein zweiter Preis").click().run(timeout=TIMEOUT)
    assert any("hätte die Güte aller auf 173,2 gehoben" in i.value for i in at.info)
    at.sidebar.button(key="preset_Jeder Punkt gleich teuer").click().run(timeout=TIMEOUT)
    assert any("gleich viel Güte" in w.value for w in at.warning)


def test_every_slider_at_its_min_and_max_does_not_raise():
    for state_key, spec in P.SETTING_SPECS.items():
        for wert in (spec.lo, spec.hi):
            at = _fresh_app()
            regler = at.sidebar.slider(key=state_key) if state_key == "zweit_wahl" else at.sidebar.select_slider(key=state_key)
            regler.set_value(int(wert) if state_key == "zweit_wahl" else wert).run(timeout=TIMEOUT)
            assert not at.exception, (state_key, wert, [str(e) for e in at.exception])


@pytest.mark.parametrize("r", list(C.R_STUFEN))
def test_every_sharpness_stage_runs(r):
    at = _fresh_app()
    at.sidebar.select_slider(key="r_wahl").set_value(r).run(timeout=TIMEOUT)
    assert not at.exception, [str(e) for e in at.exception]
    at.sidebar.select_slider(key="zweit_jury_wahl").set_value(0.0).run(timeout=TIMEOUT)
    assert not at.exception


def test_mixed_case_says_precomputed_and_gap():
    at = _fresh_app(r="6", zweit2="0")
    text = texte(at)
    assert "vorgerechnet" in text and "unter 0,001 von 100" in text


def test_pure_case_says_nobody_gambles():
    at = _fresh_app(r="2", zweit2="25")
    assert "Hier würfelt niemand" in texte(at)


def test_the_intro_of_the_second_experiment_matches_the_jury():
    sicher = texte(_fresh_app(r="inf"))
    assert "Hier gewinnt die bessere Güte sicher (Grenzfall der scharfen Jury)." in sicher and "Güte nicht sicher" not in sicher
    assert "Hier gewinnt die bessere Güte nicht sicher." in texte(_fresh_app(r="4"))


def test_the_pdf_of_the_second_experiment_names_alpha():
    at = _fresh_app()
    at.main.button(key="pdf_knopf_jury").click().run(timeout=TIMEOUT)
    roh = at.session_state["pdf_jury"][0]
    inhalt = b"".join(zlib.decompress(s) for s in re.findall(rb"stream\r?\n(.*?)\r?\nendstream", roh, re.S))
    assert b"Kostenform alpha: 2 \\(fest\\)" in inhalt


def test_permalink_is_read_and_clamped():
    at = _fresh_app(alpha="3", zweit="10", r="inf", zweit2="42.4")
    assert at.session_state["alpha_wahl"] == 3.0 and at.session_state["zweit_wahl"] == 10
    assert at.session_state["r_wahl"] == C.UNENDLICH and at.session_state["zweit_jury_wahl"] == pytest.approx(1400 / 33)
    at = _fresh_app(alpha="99", zweit="-4", r="x", zweit2="nan")
    assert at.session_state["alpha_wahl"] == 4.0 and at.session_state["zweit_wahl"] == 0
    assert at.session_state["r_wahl"] == C.STANDARD_R and at.session_state["zweit_jury_wahl"] == C.STANDARD_ZWEIT_JURY


def test_address_line_mirrors_the_settings():
    at = _fresh_app()
    assert at.query_params["r"] in ("4", ["4"]) and at.query_params["zweit2"] in ("33.3", ["33.3"])


def test_pdf_is_made_on_click_and_offered():
    for schluessel in ("beste", "jury"):
        at = _fresh_app()
        at.main.button(key=f"pdf_knopf_{schluessel}").click().run(timeout=TIMEOUT)
        assert not at.exception, [str(e) for e in at.exception]
        assert at.session_state[f"pdf_{schluessel}"][0][:5] == b"%PDF-"


def test_kernfrage_table_and_footer():
    at = _fresh_app()
    text = texte(at)
    assert "| 3,6 | 22,2 | 161,9 / 173,2 | 63,1 / 57,7 |" in text
    assert "| 2 | keiner | 141,4 / 141,4 | 47,1 / 47,1 |" in text
