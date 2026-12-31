"""Layout (DEMO-PLAYBOOK §2): fester Kopf, Schnellstart oben in der Seitenleiste, aktives Preset hervorgehoben.

Diese Demo hat zwei Experimente mit je zwei Reglern. Eine Voreinstellung setzt nur die Regler ihres Experiments, und hervorgehoben ist sie, solange
diese beiden Regler zu ihr passen; die Regler des anderen Experiments ändern daran nichts."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import pte_constants as C
import pte_presets as P

APP = str(Path(__file__).resolve().parent.parent / "app.py")
REGLER_ARTEN = ("slider", "number_input", "select_slider", "selectbox", "radio", "toggle", "checkbox", "text_input")


def _app() -> AppTest:
    at = AppTest.from_file(APP, default_timeout=180)
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _typen(at) -> dict:
    """Button-Typ je Preset-Name (die Preset-Buttons der Seitenleiste)."""
    return {b.label: b.proto.type for b in at.sidebar.button if b.label in C.PRESETS}


def _primaer(at) -> set:
    return {n for n, typ in _typen(at).items() if typ == "primary"}


def _regler(at, key):
    for art in REGLER_ARTEN:
        try:
            return getattr(at.sidebar, art)(key=key)
        except KeyError:
            continue
    raise AssertionError(f"Regler {key} steht nicht in der Seitenleiste")


def _experiment(name) -> set:
    """Die Namen der Voreinstellungen im selben Experiment."""
    return next(set(namen) for _, namen in C.PRESET_GRUPPEN if name in namen)


def test_presets_stehen_in_der_seitenleiste_und_nicht_im_hauptbereich():
    at = _app()
    assert [b.label for b in at.sidebar.button][: len(C.PRESETS)] == list(C.PRESETS)  # die ersten Buttons der Seitenleiste
    assert not [b for b in at.main.button if b.label in C.PRESETS]


def test_titel_steht_im_festen_kopf():
    at = _app()
    assert "st-key-kopf" in " ".join(h.proto.body for h in at.get("html"))  # das Stylesheet setzt an der Klasse des Containers an
    assert at.title[0].value


def test_beim_start_ist_je_experiment_genau_ein_preset_hervorgehoben():
    assert _primaer(_app()) == {"Zwei halbe Preise", "Passender zweiter Preis"}


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_angeklicktes_preset_ist_hervorgehoben_und_bleibt_es_im_naechsten_lauf(name):
    at = _app()
    at.sidebar.button(key=f"preset_{name}").click().run()
    assert name in _primaer(at) and len(_primaer(at) & _experiment(name)) == 1
    at.run()
    assert name in _primaer(at)


def test_jeder_regler_der_seitenleiste_steht_in_setting_specs():
    at = _app()
    schluessel = {w.key for art in REGLER_ARTEN for w in getattr(at.sidebar, art) if w.key}
    assert schluessel == set(P.SETTING_SPECS)


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_ein_preset_setzt_die_regler_seines_experiments_und_laesst_die_anderen(name):
    at = _app()
    for state_key, spec in P.SETTING_SPECS.items():
        regler = _regler(at, state_key)
        regler.set_value(spec.hi if regler.value != spec.hi else spec.lo)
    at.run()
    vorher = {k: _regler(at, k).value for k in P.SETTING_SPECS}
    at.sidebar.button(key=f"preset_{name}").click().run()
    assert not at.exception
    gesetzt = {P.PRESET_KEYS[k]: w for k, w in C.PRESETS[name].items()}
    for state_key in P.SETTING_SPECS:
        assert _regler(at, state_key).value == gesetzt.get(state_key, vorher[state_key]), (name, state_key)
    assert name in _primaer(at)


@pytest.mark.parametrize("state_key", list(P.SETTING_SPECS))
def test_jede_aenderung_eines_reglers_hebt_die_hervorhebung_in_seinem_experiment_auf(state_key):
    at = _app()
    spec = P.SETTING_SPECS[state_key]
    betroffen = [n for n in ("Zwei halbe Preise", "Passender zweiter Preis") if any(P.PRESET_KEYS[k] == state_key for k in C.PRESETS[n])][0]
    other = ({"Zwei halbe Preise", "Passender zweiter Preis"} - {betroffen}).pop()
    regler = _regler(at, state_key)
    regler.set_value(spec.hi if regler.value != spec.hi else spec.lo).run()
    assert not at.exception
    assert betroffen not in _primaer(at) and other in _primaer(at)
    at.sidebar.button(key=f"preset_{betroffen}").click().run()
    assert betroffen in _primaer(at)
