"""Ein Preis oder mehrere? - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Ein Auslober vergibt einen Auftrag mit festem Entgelt. Drei Bewerber arbeiten je ein Konzept aus, die Jury bewertet, gewertet wird nur das Konzept des Siegers; der Aufwand
ist auch bei den Verlierern weg. Soll der Auslober seine Preissumme ganz an den Ersten geben oder einen Teil davon als zweiten Preis? Gezeigt wird das symmetrische
Gleichgewicht. Die App ist reines Python; die Gütestufen für das Würfeln bei unscharfer Jury sind vorgerechnet (messung/gemischt.json, Programm in vorrechnen/).

Lauffähig mit: streamlit run app.py
"""

# ruff: noqa: E402  (die Hilfsimporte stehen absichtlich hinter dem ersten Aufruf von modul_frisch)
import os

os.environ.setdefault("OMP_NUM_THREADS", "1")       # ein BLAS-Thread vor dem ersten numpy-Import: gleiche Rundung auf jedem Rechner
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import modul_frisch

modul_frisch.aktualisieren(__file__)      # vor den Hilfsimporten: nach einem Update neu laden, bevor einzelne Namen importiert werden

import streamlit as st

import pte_constants as C
import pte_evaluation as ev
import pte_kern as K
from pte_layout import dunkles_design, kopf_css
from pte_pdf_export import bericht
from pte_presets import (
    init_session_state_defaults,
    load_permalink_settings,
    sidebar_presets,
    sync_query_params,
)
from pte_visualization import figur_zweiter_preis

modul_frisch.aktualisieren(__file__)      # zweiter Aufruf: Stand der eben erst geladenen Hilfsmodule merken

st.set_page_config(page_title="Ein Preis oder mehrere? – Sebastian Hanisch", layout="wide")

zahl = ev.zahl

ALPHA_NAMEN = {
    1.0: "1 (doppelte Güte kostet das Doppelte)",
    1.5: "1,5 (das 2,8-Fache)",
    2.0: "2 (das Vierfache)",
    2.5: "2,5 (das 5,7-Fache)",
    3.0: "3 (das Achtfache)",
    3.5: "3,5 (das 11,3-Fache)",
    4.0: "4 (das 16-Fache)",
}


@st.cache_data(show_spinner=False)
def _stand_beste(alpha, zweit):
    return ev.stand_beste(alpha, zweit)


@st.cache_data(show_spinner=False)
def _stand_jury(r, zweit):
    return ev.stand_jury(r, zweit)


@st.cache_data(show_spinner=False)
def _gewinn(r, zweit):
    return ev.abweichungsgewinn(ev.stand_jury(r, zweit))


@st.cache_data(show_spinner=False)
def _kurve_beste(alpha):
    return ev.kurve_beste(alpha)


@st.cache_data(show_spinner=False)
def _kurve_jury(r):
    return ev.kurve_jury(r)


@st.cache_data(show_spinner=False)
def _kernfrage():
    return ev.kernfrage_zeilen()


def delta_text(wert, einpreis):
    """Abstand zum Fall mit einem Preis (angezeigte Nachkommastelle); None, wenn gleich."""
    d = round(wert, 1) - round(einpreis, 1)
    return f"{d:+.1f} gegen einen Preis".replace(".", ",") if abs(d) > 0.05 else None


def kennzahlen_reihe(k, ein):
    m1, m2 = st.columns(2)
    m1.metric("Güte aller Konzepte zusammen", zahl(k.guete_alle), delta=delta_text(k.guete_alle, ein.guete_alle), delta_color="normal",
              help="Die erwarteten Güten der drei Konzepte zusammengezählt.")
    m2.metric("Konzept des Siegers", zahl(k.sieger), delta=delta_text(k.sieger, ein.sieger), delta_color="normal",
              help="Die erwartete Güte des Konzepts auf Platz 1. Nur dieses wird verwendet.")


def bild_reihe(zeilen, zweit, k, ein, obergrenze, punkte, schluessel):
    links, rechts = st.columns(2)
    links.plotly_chart(figur_zweiter_preis(zeilen, "guete_alle", zweit, k.guete_alle, ein.guete_alle, obergrenze, punkte),
                       width="stretch", key=f"bild_guete_{schluessel}")
    rechts.plotly_chart(figur_zweiter_preis(zeilen, "sieger", zweit, k.sieger, ein.sieger, None, punkte),
                        width="stretch", key=f"bild_sieger_{schluessel}")


def pdf_block(schluessel, stand, titel, zeilen, verdikte, datei):
    """PDF erst auf Klick; nach einer Änderung der Einstellung muss neu erzeugt werden."""
    if st.button("📄 PDF erstellen", key=f"pdf_knopf_{schluessel}"):
        st.session_state[f"pdf_{schluessel}"] = (bericht(titel, zeilen, verdikte, C.VORAUSSETZUNGEN), stand)
    if st.session_state.get(f"pdf_{schluessel}", (None, None))[1] == stand:
        st.download_button("📥 PDF herunterladen", st.session_state[f"pdf_{schluessel}"][0], file_name=datei, mime="application/pdf",
                           key=f"pdf_laden_{schluessel}")


# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in pte_layout.py).
st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("🥈 Ein Preis oder mehrere?")
st.markdown(
    """
Ein **Auslober**, hier ein Verlader, vergibt einen Auftrag mit festem Entgelt. Drei Speditionen, die **Bewerber**, arbeiten je ein **Konzept** aus, die **Jury** bewertet, und
**gewertet wird nur das Konzept des Siegers**. Der Aufwand ist auch bei den Verlierern weg. Das ist **kein Preiswettbewerb**: Alle bekommen dasselbe Entgelt geboten.
Die **Preissumme** (100) kann der Auslober ganz dem Ersten geben oder einen Teil davon als **zweiten Preis**, in Geld, an den Zweiten.
**Soll er das tun?**

Weiter unten: die Experimente **Der Beste gewinnt** und **Jury mit einstellbarer Schärfe**, die **Kernfrage**, **Wo die Annahmen enden** und die **Mathematische Formulierung**.
"""
)

with st.expander("So funktioniert der Wettbewerb", expanded=True):
    st.markdown(
        """
1. **Mehr Güte kostet mehr Aufwand.** Je besser das Konzept, desto mehr Arbeit steckt darin. Ein Konzept der Güte 100 kostet genau 100, so viel wie die ganze Preissumme.
2. **Die Preise werden nacheinander vergeben.** Erst wird der erste Platz bestimmt, dann der zweite unter den beiden übrigen nach derselben Regel. Der Dritte bekommt nichts.
3. **Die Jury-Schärfe** r sagt, wie sicher die bessere Güte gewinnt: bei kleinem r fast wie ein Los, bei „der Beste gewinnt“ sicher.
4. **Jeder Bewerber wägt ab:** Mehr Güte bringt mehr Chance auf einen Preis, kostet aber auch dann, wenn er leer ausgeht. Gerechnet wird, was passiert, wenn sich alle drei gleich
   verhalten und keiner durch eine andere Güte mehr erwarten kann (ein **Gleichgewicht**).
5. **Zwei Maße:** die **Güte aller Konzepte zusammen** (so viel Konzeptarbeit entsteht insgesamt) und das **Konzept des Siegers** (das wird verwendet).
"""
    )
    st.markdown("**Was dabei vorausgesetzt ist:**\n\n" + C.VORAUSSETZUNGEN)

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()  # Schnellstart oben, das aktive Preset je Experiment ist hervorgehoben
    st.header("⚙️ Der Beste gewinnt")
    alpha = st.select_slider("Wie viel teurer wird gute Arbeit? (α)", options=list(C.ALPHAS), format_func=lambda x: ALPHA_NAMEN[x], key="alpha_wahl",
                             help="Ein Konzept der Güte g kostet 100 · (g/100) hoch α. Die Klammer sagt, was doppelte Güte kostet.")
    zweit = st.slider("Zweiter Preis (je 100 der Preissumme)", C.ZWEIT_BESTE[0], C.ZWEIT_BESTE[-1], step=1, key="zweit_wahl",
                      help="Geld aus derselben Preissumme: 0 heißt alles an den Ersten, 50 heißt zwei gleiche Preise.")
    st.header("⚙️ Jury mit einstellbarer Schärfe")
    r = st.select_slider("Wie scharf urteilt die Jury? (r)", options=list(C.R_STUFEN), format_func=ev.r_text, key="r_wahl",
                         help="Die Gewinnchance ist Güte hoch r geteilt durch die Summe aller Güte hoch r. Größeres r: die bessere Güte gewinnt sicherer.")
    zweit_jury = st.select_slider("Zweiter Preis (je 100), zweites Experiment", options=list(C.ZWEIT_JURY), format_func=ev.preis_text, key="zweit_jury_wahl",
                                  help="Die gebrochenen Werte 22,2; 33,3 und 42,4 sind die passenden Größen bei r = 3,6; 4 und 4,4.")

sync_query_params({"alpha_wahl": alpha, "zweit_wahl": int(zweit), "r_wahl": r, "zweit_jury_wahl": zweit_jury})

beste = _stand_beste(float(alpha), float(zweit))
beste_ein = _stand_beste(float(alpha), 0.0)
jury = _stand_jury(r, zweit_jury)
jury_ein = _stand_jury(r, 0.0)

st.markdown("## 🎯 Ergebnis")

# --- Experiment 1 ---------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Der Beste gewinnt")
st.markdown(
    f"Die Jury nimmt sicher das bessere Konzept: Platz 1 bekommt das beste, Platz 2 das zweitbeste. Kosten: **α = {ALPHA_NAMEN[alpha]}**; zweiter Preis "
    f"**{zweit} je 100**. Jeder Bewerber wählt seine Güte hier zufällig (ein sicheres Verhalten, bei dem alle drei dasselbe tun, gibt es nicht); "
    "die Zahlen folgen aus einer Formel."
)
k1, k1_ein = beste.kennzahlen, beste_ein.kennzahlen
kennzahlen_reihe(k1, k1_ein)
grenze_beste = K.obergrenze(2.0) if alpha == 2.0 else None
bild_reihe(_kurve_beste(float(alpha)), float(zweit), k1, k1_ein, grenze_beste, False, "beste")
st.caption("Linie: alle Größen des zweiten Preises von 0 bis 50. Gestrichelt: derselbe Wert mit einem Preis. Raute: Ihre Einstellung."
           + (" Gepunktet: die höchste mögliche Güte aller." if grenze_beste is not None else ""))
st.markdown(ev.satz_guete_und_geld(float(alpha)))
art1, text1 = ev.verdict_preis(k1.guete_alle, k1.sieger, k1_ein.guete_alle, k1_ein.sieger, zweit)
pdf_block("beste", (alpha, zweit), "Ein Preis oder mehrere? - Der Beste gewinnt",
          [("Kostenform alpha", ALPHA_NAMEN[alpha]), ("Zweiter Preis je 100", str(zweit)), ("Güte aller Konzepte zusammen", zahl(k1.guete_alle)),
           ("Konzept des Siegers", zahl(k1.sieger)), ("Güte aller mit einem Preis", zahl(k1_ein.guete_alle)),
           ("Konzept des Siegers mit einem Preis", zahl(k1_ein.sieger))], [text1], "preisteilung-der-beste-gewinnt.pdf")
getattr(st, art1)(text1)

st.markdown("---")

# --- Experiment 2 ---------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Jury mit einstellbarer Schärfe")
sicher = "Hier gewinnt die bessere Güte sicher (Grenzfall der scharfen Jury)." if r == C.UNENDLICH else "Hier gewinnt die bessere Güte nicht sicher."
st.markdown(
    f"{sicher} Die Kosten sind fest: **α = 2** (doppelte Güte kostet das Vierfache). Jury-Schärfe: **{ev.r_text(r)}**, "
    f"zweiter Preis **{ev.preis_text(zweit_jury)} je 100**."
)
k2, k2_ein = jury.kennzahlen, jury_ein.kennzahlen
kennzahlen_reihe(k2, k2_ein)
bild_reihe(_kurve_jury(r), zweit_jury, k2, k2_ein, K.obergrenze(C.ALPHA_JURY), True, "jury")
st.caption("Punkte: die 14 gerechneten Größen des zweiten Preises, dazwischen gerade verbunden. Gestrichelt: derselbe Wert mit einem Preis. "
           "Gepunktet: die höchste mögliche Güte aller. Raute: Ihre Einstellung.")
if jury.art == "rein":
    g = float(K.guete(jury.a[0], C.ALPHA_JURY))
    st.markdown(f"Hier würfelt niemand: Jeder Bewerber liefert sicher Güte **{zahl(g)}**, und jedem bleiben im Schnitt {zahl(k2.ertrag_je)} von 100.")
elif jury.art == "gemischt":
    gewinn = _gewinn(r, zweit_jury)
    gewinn_text = "unter 0,001" if gewinn < 0.001 else zahl(gewinn, 3)
    st.markdown(
        "Hier würfeln die Bewerber: Jeder wählt seine Güte zufällig aus mehreren Stufen. Diese Stufen sind **vorgerechnet** (Programm im Ordner vorrechnen/). "
        f"Größter Gewinn, den ein einzelner Bewerber durch eine andere Güte erreichen könnte: {gewinn_text} von 100. "
        f"Das höchste der drei Konzepte hat im Mittel Güte {zahl(k2.maximum, 2)}, das Konzept auf Platz 1 Güte {zahl(k2.sieger, 2)}."
    )
else:
    st.markdown("Der Beste gewinnt: Jeder würfelt seine Güte aus einer stetigen Verteilung; die Zahlen folgen aus der Formel wie im ersten Experiment.")
passend = K.passender_zweiter_preis(r)
guete_passend = _stand_jury(r, passend).kennzahlen.guete_alle
art2, text2 = ev.verdict_preis(k2.guete_alle, k2.sieger, k2_ein.guete_alle, k2_ein.sieger, zweit_jury)
art3, text3 = ev.verdict_passend(r, zweit_jury, passend, k2.guete_alle, k2_ein.guete_alle, guete_passend)
pdf_block("jury", (r, zweit_jury), "Ein Preis oder mehrere? - Jury mit einstellbarer Schärfe",
          [("Kostenform alpha", "2 (fest)"), ("Jury-Schärfe r", ev.r_text(r)), ("Zweiter Preis je 100", ev.preis_text(zweit_jury)), ("Güte aller Konzepte zusammen", zahl(k2.guete_alle)),
           ("Konzept des Siegers", zahl(k2.sieger)), ("Güte aller mit einem Preis", zahl(k2_ein.guete_alle)),
           ("Konzept des Siegers mit einem Preis", zahl(k2_ein.sieger)), ("Passender zweiter Preis", ev.preis_text(passend))],
          [text2, text3], "preisteilung-jury-schaerfe.pdf")
getattr(st, art2)(text2)
getattr(st, art3)(text3)

# --- Kernfrage -----------------------------------------------------------------------------------------------------------------------------

st.markdown("---")
st.markdown("## ❓ Kernfrage: Ein Preis oder mehrere?")
st.markdown("Für jede Jury-Schärfe, bei Kosten α = 2: welcher zweite Preis passt, und was er gegenüber einem einzigen Preis ändert.")
zeilen = _kernfrage()
st.markdown(
    "| Jury-Schärfe r | Passender zweiter Preis (je 100) | Güte aller: ein Preis / passend | Konzept des Siegers: ein Preis / passend |\n|---|---|---|---|\n"
    + "\n".join(
        f"| {ev.r_text(z['r'])} | {ev.preis_text(z['passend']) if z['passend'] else 'keiner'} | {zahl(z['guete_ein'])} / {zahl(z['guete'])} | {zahl(z['sieger_ein'])} / {zahl(z['sieger'])} |"
        for z in zeilen
    )
)
st.caption("„Passend“ heißt: die größte Güte aller. Für r = 2 und 3 ist kein zweiter Preis am besten. Von r = 3,6 bis 4,8 erreicht der passende die höchste mögliche Güte aller "
           "(173,2); darüber ist 50 (zwei gleiche Preise) die beste der 14 gerechneten Größen.")
art, text = ev.verdict_kernfrage(zeilen)
getattr(st, art)(text)

st.markdown("---")

# --- Grenzen -------------------------------------------------------------------------------------------------------------------------------

st.subheader("🚧 Wo die Annahmen enden")
st.markdown(
    """
| Annahme | Was passiert, wenn sie nicht gilt | Dazu |
|---|---|---|
| **Alle verhalten sich gleich** | Bei Kosten α = 2 gibt es mit einem Preis ab Jury-Schärfe rund 2,7 auch „zwei treten an, der Dritte bleibt weg“. Bei r = 4 ist dann die Güte aller 141,4 und das Konzept des Siegers 70,7, bei „der Beste gewinnt“ 133,3 und 80,0. Auch dagegen gilt: Mit passendem zweitem Preis ist die Güte aller höher (173,2 bzw. 166,6) und das Konzept des Siegers schwächer (57,7 bzw. 66,8). Weitere Gleichgewichte sind möglich. | [Wie scharf soll die Jury urteilen?](https://sebastianhanisch-jury-schaerfe-demo.streamlit.app) |
| **Alle kennen Werte und Kosten** | Kennen die Bewerber die Fähigkeiten der anderen nicht, ist es eine andere Rechnung. Nach Moldovanu und Sela ist, wenn der Beste sicher gewinnt, bei linearen Kosten ein einziger erster Preis optimal für die Summe der Aufwände (höchstens zwei Preise, mindestens drei Bewerber), bei konvexen Kosten können zwei besser sein. Nach Chawla, Hartline und Sivan ist für den **besten** Beitrag „alles an den Ersten“ unter allen festen Aufteilungen optimal, bei unabhängig gleich verteilten Fähigkeiten, linearen Kosten und wenn der Beste gewinnt. | – |
| **Der zweite Preis ist Geld** | Nutzt der Auslober beide Konzepte, gewichtet mit den Preisanteilen, und ist der Auftragsanteil dem Zweiten genauso viel wert wie das Geld, ändert das am Verhalten nichts, nur am Ertrag für den Auslober: bei „der Beste gewinnt“, α = 2 und zwei halben Preisen wären es 62,5 statt 75,0 mit einem Preis. | – |
| **Drei Bewerber, zwei Preise** | Mehr Bewerber oder mehr Preise sind hier nicht gerechnet. Zu zweit zählt nur der Unterschied der beiden Preise. | [Lohnen mehr Bewerber?](https://sebastianhanisch-mehr-bewerber-demo.streamlit.app) |
| **Alle drei gleich** | Ist einer billiger oder besser, ist das Bild ein anderes. | [Dem Schwächeren helfen?](https://sebastianhanisch-bonus-oder-vorsprung-demo.streamlit.app) |
| **Jeder für sich** | Treten Bewerber gemeinsam an, wird daraus ein Wettbewerb zwischen Gruppen. | [Bietergemeinschaften: Wer teilt wie?](https://sebastianhanisch-bietergemeinschaft-demo.streamlit.app) |
| **Keine Teilnahmekosten, Risiko unbeachtet** | Beides kann ändern, ob sich ein zweiter Preis lohnt; hier nicht gerechnet. | – |
| **Menschen rechnen so** | Das Modell ist keine Vorhersage für das Verhalten von Menschen. | – |

**Verwandt:** [Einzelgut-Auktion](https://sebastianhanisch-einzelgut-auktion-demo.streamlit.app) hat einen Preis und private Werte; dort gibt es auch die Regel, bei der alle ihr Gebot zahlen.
In der [Positionsauktion](https://sebastianhanisch-positionsauktion-demo.streamlit.app) gibt es Rangplätze, aber nur die Gewinner zahlen.
"""
)

st.markdown("---")

with st.expander("📐 Mathematische Formulierung"):
    st.markdown(
        r"""
**Lesehilfe.** Gegeben sind die Preissumme und ihre Aufteilung, die Kosten eines Konzepts je Güte und die Jury-Schärfe. Gesucht ist, welche Güte jeder der drei gleichen Bewerber wählt, wenn alle
dasselbe tun und keiner durch eine andere Güte mehr erwarten kann.

| Symbol | Bedeutung |
|---|---|
| $g_i \ge 0$ | Güte des Konzepts von Bewerber $i$ (je 100: Güte 100 kostet 100) |
| $C(g) = 100\,(g/100)^{\alpha}$ | Kosten der Güte $g$ |
| $z$ | zweiter Preis je 100, $0 \le z \le 50$; der erste Preis ist $100 - z$, $\sigma = z/100$ |
| $r > 0$ | Jury-Schärfe |
| $y = (g/100)^{\alpha}$ | Kosten als Anteil an der Preissumme, $s = r/\alpha$ |
| $z^{*} = 100\,(4/3 - 2\alpha/r)$ | der passende zweite Preis bei $1{,}5\,\alpha < r \le 2{,}4\,\alpha$ |

**Gewinnregel** (in der Literatur Tullock-Wettbewerb). Platz 1 geht an $i$ mit Wahrscheinlichkeit $g_i^{\,r} / \sum_j g_j^{\,r}$, Platz 2 an einen der beiden übrigen nach derselben Regel:

$$P(\text{i Zweiter}) = \sum_{k \ne i} \frac{g_k^{\,r}}{\sum_j g_j^{\,r}} \cdot \frac{g_i^{\,r}}{\sum_{j \ne k} g_j^{\,r}}$$

Jeder erwartet $(100 - z)\,P(\text{i Erster}) + z\,P(\text{i Zweiter}) - C(g_i)$.

**Ohne Würfeln.** Aus der Bedingung erster Ordnung: $y = \tfrac{s}{3}\left(\tfrac23 - \tfrac{\sigma}{2}\right)$, Güte aller $300\,y^{1/\alpha}$, Konzept des Siegers $100\,y^{1/\alpha}$.
Das ist ein Gleichgewicht für $r \le 1{,}5\,\alpha$ bei jeder Größe (ein Preis ist dort für beide Maße am besten) und für $1{,}5\,\alpha < r \le 2{,}4\,\alpha$ ab $z^{*}$. Bewiesen ist das bei $z = z^{*}$ (unten), sonst an einem feinen Gitter geprüft.

**Die höchste mögliche Güte aller.** Jeder kann wegbleiben, also erwartet keiner weniger als null, und die erwarteten Kosten aller sind höchstens die Preissumme. Mit der Jensen-Ungleichung folgt für jede
Aufteilung, jedes Gleichgewicht und $\alpha \ge 1$:

$$\sum_i \mathbb{E}[g_i] \le 300 \cdot \left(\tfrac13\right)^{1/\alpha}$$

Bei $z = z^{*}$ ist $y = 1/3$: Die Schranke wird erreicht. **Beweis, dass dabei niemand abweicht:** Setzt ein Bewerber $t$-mal das Gewicht der anderen ($t = (y_{\text{eigen}}/y)^{s}$, $p = 1/s$), so ist zu zeigen

$$3\,t^{1-p}\,\big((1-\sigma)\,t + 1 + \sigma\big) \le (t+1)(t+2)$$

Der Logarithmus des Quotienten rechte durch linke Seite ist bei $t = 1$ null und hat dort sein einziges Minimum. Für $z > z^{*}$ ist das nur numerisch geprüft.

**„Der Beste gewinnt“** ($r = \infty$; in der Literatur All-pay-Auktion). Jeder wählt seinen Rang $u$ gleichverteilt auf $[0, 1]$ (Anteil der Fälle mit kleinerer Güte). Der Kostenanteil zum Rang $u$ ist
$y(u) = (1 - 3\sigma)\,u^2 + 2\sigma u$, die Güte also $100\,y(u)^{1/\alpha}$. Güte aller $= 300 \int_0^1 y(u)^{1/\alpha}\,du$, Konzept des Siegers $= 300 \int_0^1 u^2\, y(u)^{1/\alpha}\,du$.
Für $\sigma = 0$ sind das $300\,\alpha/(\alpha+2)$ und $300\,\alpha/(3\alpha+2)$. **Der Sieger fällt mit $z$** ($\alpha \ge 1$): Seine Ableitung bei $\sigma = 0$ ist
$-300/((1+\alpha)(2+3\alpha)) < 0$, und er ist konkav in $\sigma$. Dass die Güte aller bei $\alpha > 1$ mit $z$ steigt, ist an den Schritten des Reglers gerechnet, nicht bewiesen.

**Dazwischen** ($r > 1{,}5\,\alpha$ und $z < z^{*}$, sowie $r > 2{,}4\,\alpha$) gibt es keine geschlossene Formel. Gerechnet werden endlich viele Gütestufen mit Wahrscheinlichkeiten, so dass jede Stufe
gleich viel bringt und lokal am besten ist (Newton-Verfahren, ohne Konvergenzgarantie; 2 bis 23 Stufen). Die unterste Stufe steht für den abgeschnittenen Rest nahe null. Die App rechnet daraus
die Kennzahlen und den größten Gewinn durch Abweichen. Dass dies das einzige symmetrische Gleichgewicht ist, ist nicht bewiesen; gezeigt wird das gerechnete. Bei unscharfer Jury ist das Konzept auf
Platz 1 nicht immer das beste; in den gerechneten Fällen liegt das höchste im Mittel um höchstens 0,36 darüber.

**Literatur.** B. Moldovanu, A. Sela, *The Optimal Allocation of Prizes in Contests* (Fassung vom 5. Juni 2000): Proposition 3.2 (lineare Kosten, private Fähigkeit: ein erster Preis), Proposition 4.3 (konvexe
Kosten: wann zwei Preise besser sind), Fußnote 28 (zu zweit zählt nur der Unterschied). S. Chawla, J. Hartline, B. Sivan, *Optimal Crowdsourcing Contests*, arXiv 1111.2893. I. Letina, S. Liu, N. Netzer,
*Optimal Contest Design: Tuning the Heat*, CEPR DP14854 (April 2022): Proposition 2 (gleiche Bewerber, konvexe Kosten, Aufwand minus Preise: zwei gleiche Preise bei drei Bewerbern, die Gewinnchance richtet sich
nach den Kosten hoch 2,4; in dieser Demo ist bei $r = 2{,}4\,\alpha$ der passende zweite Preis 50, eigene Rechnung). E. Dechenaux, D. Kovenock, R. Sheremeta, Übersicht über Experimente zu Wettbewerben (MPRA 59714),
Abschnitt 3.3, geben Barut und Kovenock (1998) so wieder: Gewinnt sicher der höchste Aufwand, sind alle gleich, kennen sich und bekommt der m-te den m-ten Preis, der Letzte nichts, dann gibt jede Aufteilung dieselbe erwartete
Aufwandssumme (in dieser Demo: $\alpha = 1$ und „der Beste gewinnt“).
        """
    )

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html)."
)
