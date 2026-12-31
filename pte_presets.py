"""Permalink (Begrenzen und Einrasten) und Presets. Jede Voreinstellung setzt nur die zwei Regler ihres Experiments."""

import math
from dataclasses import dataclass

import streamlit as st

import pte_constants as C


@dataclass(frozen=True)
class SettingSpec:
    url_param: str
    default: float
    stufen: tuple          # nur diese Werte sind erlaubt (Auswahlregler), aufsteigend

    @property
    def lo(self) -> float:
        return self.stufen[0]

    @property
    def hi(self) -> float:
        return self.stufen[-1]


SETTING_SPECS = {
    "alpha_wahl": SettingSpec("alpha", C.STANDARD_ALPHA, C.ALPHAS),
    "zweit_wahl": SettingSpec("zweit", C.STANDARD_ZWEIT, C.ZWEIT_BESTE),
    "r_wahl": SettingSpec("r", C.STANDARD_R, C.R_STUFEN),
    "zweit_jury_wahl": SettingSpec("zweit2", C.STANDARD_ZWEIT_JURY, C.ZWEIT_JURY),
}
PRESET_KEYS = {"alpha": "alpha_wahl", "zweit": "zweit_wahl", "r": "r_wahl", "zweit_jury": "zweit_jury_wahl"}


def init_session_state_defaults():
    for state_key, spec in SETTING_SPECS.items():
        if state_key not in st.session_state:
            st.session_state[state_key] = spec.default


def einrasten(value: float, spec: SettingSpec) -> float:
    """Auf die nächste erlaubte Stufe setzen (bei gleichem Abstand die kleinere). „inf“ meint die Stufe „der Beste gewinnt“,
    wenn der Regler sie hat, sonst die höchste Stufe."""
    if math.isinf(value):
        return spec.hi if value > 0 else spec.lo
    endlich = [s for s in spec.stufen if not math.isinf(s)]
    return min(endlich, key=lambda s: (abs(s - value), s))


def load_permalink_settings():
    """Einmal je Sitzung: Werte aus der Adresszeile übernehmen."""
    if "permalink_loaded" in st.session_state:
        return
    qp = st.query_params
    for state_key, spec in SETTING_SPECS.items():
        if spec.url_param in qp:
            try:
                value = float(qp[spec.url_param].replace(",", "."))
            except (ValueError, TypeError):
                continue
            if not math.isnan(value):
                st.session_state[state_key] = einrasten(value, spec)
    st.session_state["permalink_loaded"] = True


def adresswert(value: float) -> str:
    """So steht der Wert in der Adresszeile: „2“, „33.3“ oder „inf“."""
    if math.isinf(value):
        return "inf"
    return f"{round(float(value), 1):g}"


def sync_query_params(values):
    """`values`: {state_key: aktueller Wert}; die Adresszeile spiegelt die Konfiguration."""
    try:
        for state_key, value in values.items():
            st.query_params[SETTING_SPECS[state_key].url_param] = adresswert(value)
    except Exception:
        pass


def apply_preset(name):
    """Setzt die Regler des Experiments der Voreinstellung; die beiden anderen Regler bleiben stehen."""
    for key, wert in C.PRESETS[name].items():
        st.session_state[PRESET_KEYS[key]] = wert


def aktive_presets() -> set:
    """Die Voreinstellungen, deren Werte genau den Reglern ihres Experiments entsprechen (höchstens eine je Experiment)."""
    aktiv = set()
    for name, preset in C.PRESETS.items():
        if all(st.session_state.get(PRESET_KEYS[key], SETTING_SPECS[PRESET_KEYS[key]].default) == wert for key, wert in preset.items()):
            aktiv.add(name)
    return aktiv


def sidebar_presets():
    """Schnellstart oben in der Seitenleiste; je Experiment ist die aktive Voreinstellung hervorgehoben (`type="primary"`)."""
    st.header("🎯 Schnellstart")
    st.caption("Ein Beispielszenario laden. Jedes setzt nur die zwei Regler seines Experiments.")
    aktiv = aktive_presets()
    for titel, namen in C.PRESET_GRUPPEN:
        st.markdown(f"**{titel}**")
        for name in namen:
            st.button(
                name, width="stretch", on_click=apply_preset, args=(name,), help=C.PRESET_HELP.get(name, ""), key=f"preset_{name}",
                type="primary" if name in aktiv else "secondary",
            )
