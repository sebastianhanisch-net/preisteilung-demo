"""Presets: Vollständigkeit, gültige Werte, Gruppen je Experiment, Standard-Presets = Standardeinstellungen."""

import pte_constants as C
import pte_presets as P


def test_every_preset_has_help_and_belongs_to_one_group():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    gruppiert = [n for _, namen in C.PRESET_GRUPPEN for n in namen]
    assert gruppiert == list(C.PRESETS)
    for name in C.PRESETS:
        assert C.PRESET_HELP[name]


def test_each_preset_sets_exactly_the_two_sliders_of_its_experiment():
    experimente = [{"alpha", "zweit"}, {"r", "zweit_jury"}]
    for _, namen in C.PRESET_GRUPPEN:
        schluessel = {frozenset(C.PRESETS[n]) for n in namen}
        assert len(schluessel) == 1 and set(next(iter(schluessel))) in experimente


def test_preset_values_are_slider_positions():
    for preset in C.PRESETS.values():
        for key, wert in preset.items():
            assert wert in P.SETTING_SPECS[P.PRESET_KEYS[key]].stufen, (key, wert)


def test_defaults_are_the_two_start_presets():
    defaults = {k: P.SETTING_SPECS[s].default for k, s in P.PRESET_KEYS.items()}
    for name in ("Zwei halbe Preise", "Passender zweiter Preis"):
        assert all(defaults[k] == w for k, w in C.PRESETS[name].items()), name


def test_setting_specs_cover_every_preset_key():
    assert set(P.PRESET_KEYS.values()) == set(P.SETTING_SPECS)
