"""Plotly-Abbildungen: ein Maß über alle Größen des zweiten Preises. Alle Achsen sind gesperrt (fixedrange), ohne Legende über den Daten."""

import plotly.graph_objects as go

import pte_constants as C
import pte_evaluation as ev

# Maß -> (Überschrift, Farbe, Linienart, Markerform)
MASSE = {
    "guete_alle": ("Güte aller Konzepte zusammen", C.FARBE_GUETE, "solid", "circle"),
    "sieger": ("Konzept des Siegers", C.FARBE_SIEGER, "dash", "square"),
}


def y_bereich(werte: list, mindestspanne: float = 20.0) -> list:
    """Achsenbereich um alle gezeigten Werte, mit Rand und einer Mindestspanne (sonst sieht eine flache Linie aus wie ein großer Unterschied)."""
    unten, oben = min(werte), max(werte)
    mitte, spanne = (unten + oben) / 2.0, max(oben - unten, mindestspanne)
    return [mitte - 0.75 * spanne, mitte + 0.75 * spanne]


PLOT_HOEHE_PX = 215          # ungefähre Höhe der Zeichenfläche, für die Lage der Rautenbeschriftung


def textlage(ys: list, i: int, linien: list, px_je_einheit: float) -> str:
    """Lage der Zahl an der Raute: auf der Seite, auf der die Kurve nicht läuft, und nicht auf einer waagrechten Linie."""
    wert = ys[i]
    links = ys[i - 1] if i > 0 else wert
    rechts = ys[i + 1] if i < len(ys) - 1 else wert

    def seite(richtung: int) -> str:
        """richtung +1: über der Raute, -1: darunter. Die freie Seite ist die, auf der die Kurve nicht in diese Richtung geht."""
        links_belegt, rechts_belegt = richtung * (links - wert) > 1e-9, richtung * (rechts - wert) > 1e-9
        if links_belegt == rechts_belegt:
            return "center"
        return "right" if links_belegt else "left"

    def frei(richtung: int) -> bool:
        return not any(3.0 < richtung * (linie - wert) * px_je_einheit < 30.0 for linie in linien)

    if frei(1):
        return f"top {seite(1)}"
    if frei(-1):
        return f"bottom {seite(-1)}"
    return "middle right" if links >= rechts else "middle left"


def figur_zweiter_preis(zeilen: list, mass: str, zweit: float, wert: float, ein_preis: float, obergrenze: float | None = None,
                        punkte: bool = False, hoehe: int = 340):
    """Die Linie über alle Größen; gestrichelt-grau der Wert mit einem Preis, die Raute am Regler, gepunktet die höchste mögliche Güte aller."""
    titel, farbe, strich, symbol = MASSE[mass]
    xs = [z["zweit"] for z in zeilen]
    ys = [z[mass] for z in zeilen]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines+markers" if punkte else "lines", name=titel,
                             line=dict(color=farbe, width=3, dash=strich), marker=dict(color=farbe, size=7, symbol=symbol)))
    alle = ys + [wert, ein_preis] + ([] if obergrenze is None else [obergrenze])
    bereich = y_bereich(alle)
    linien = [ein_preis] + ([] if obergrenze is None else [obergrenze])
    stelle = min(range(len(xs)), key=lambda k: abs(xs[k] - zweit))
    fig.add_trace(go.Scatter(x=[zweit], y=[wert], mode="markers+text", name="Ihre Einstellung", text=[ev.zahl(wert)],
                             textposition=textlage(ys, stelle, linien, PLOT_HOEHE_PX / (bereich[1] - bereich[0])), cliponaxis=False,
                             marker=dict(color=farbe, size=15, symbol="diamond", line=dict(color="white", width=2))))
    # Die Beschriftungen der waagrechten Linien stehen über der Zeichenfläche, damit weder Kurve noch Raute hindurchlaufen.
    fig.add_hline(y=ein_preis, line=dict(color=C.FARBE_EINZEL, width=2, dash="dash"))
    schluessel = [f"- - -  mit einem Preis: {ev.zahl(ein_preis)}"]
    if obergrenze is not None:
        fig.add_hline(y=obergrenze, line=dict(color=C.FARBE_EINZEL, width=2, dash="dot"))
        schluessel.append(f"· · ·  höchstens möglich: {ev.zahl(obergrenze)}")
    fig.add_annotation(xref="paper", yref="paper", x=0, y=1, xanchor="left", yanchor="bottom", align="left", showarrow=False,
                       font=dict(color=C.FARBE_EINZEL, size=12), text="<br>".join(schluessel))
    fig.update_layout(height=hoehe, margin=dict(l=10, r=10, t=72, b=10), plot_bgcolor="rgba(0,0,0,0)", hovermode=False, showlegend=False,
                      separators=",.", title=dict(text=titel, font=dict(color=farbe, size=15), x=0.01, xanchor="left",
                                                  y=1, yref="container", yanchor="top", pad=dict(t=8)))
    fig.update_xaxes(title_text="Zweiter Preis (je 100 der Preissumme)", range=[-6, 56], fixedrange=True, zeroline=False, dtick=10)
    fig.update_yaxes(range=bereich, fixedrange=True, zeroline=False)
    return fig
