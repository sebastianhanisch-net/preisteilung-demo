"""Konstanten: Reglerwerte, feste Annahmen, Farben, Voreinstellungen und der gemeinsame Text der Voraussetzungen."""

import math

SUMME = 100.0                     # Preissumme (das Entgelt des Auftrags); ein Konzept der Güte 100 kostet genau 100
BEWERBER = 3                      # drei gleiche Bewerber
UNENDLICH = math.inf              # r = unendlich: „der Beste gewinnt“
ALPHA_JURY = 2.0                  # im Experiment mit unscharfer Jury fest: Kosten = 100 (g/100)^2

ALPHAS = (1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0)          # Experiment „Der Beste gewinnt“
ZWEIT_BESTE = tuple(range(0, 51))                     # zweiter Preis je 100 der Preissumme, Experiment „Der Beste gewinnt“
R_STUFEN = (2.0, 3.0, 3.6, 4.0, 4.4, 4.8, 5.0, 6.0, UNENDLICH)          # Stellungen des Reglers Jury-Schärfe
# zweiter Preis je 100 im Experiment mit unscharfer Jury; 22,2 = 200/9, 33,3 = 100/3, 42,4 = 1400/33 sind die passenden Größen bei r = 3,6; 4; 4,4
ZWEIT_JURY = (0.0, 5.0, 10.0, 15.0, 20.0, 200.0 / 9.0, 25.0, 30.0, 100.0 / 3.0, 35.0, 40.0, 1400.0 / 33.0, 45.0, 50.0)

STANDARD_ALPHA, STANDARD_ZWEIT = 2.0, 50               # Start „Zwei halbe Preise“
STANDARD_R, STANDARD_ZWEIT_JURY = 4.0, 100.0 / 3.0     # Start „Passender zweiter Preis“

FARBE_GUETE = "#2563eb"           # Güte aller Konzepte zusammen
FARBE_SIEGER = "#d97706"          # Konzept des Siegers
FARBE_EINZEL = "rgba(128,128,128,0.95)"

# Jede Voreinstellung setzt nur die zwei Regler ihres Experiments.
PRESETS = {
    "Ein Preis": {"alpha": 2.0, "zweit": 0},
    "Zwei halbe Preise": {"alpha": 2.0, "zweit": 50},
    "Jeder Punkt gleich teuer": {"alpha": 1.0, "zweit": 50},
    "Passender zweiter Preis": {"r": 4.0, "zweit_jury": 100.0 / 3.0},
    "Zu großer zweiter Preis": {"r": 3.6, "zweit_jury": 50.0},
    "Kein zweiter Preis": {"r": 4.0, "zweit_jury": 0.0},
}
PRESET_HELP = {
    "Ein Preis": "Der Beste gewinnt, doppelte Güte kostet das Vierfache, alles an den Ersten: Güte aller 150,0, Konzept des Siegers 75,0.",
    "Zwei halbe Preise": "Dieselbe Lage mit zwei gleichen Preisen: Güte aller 166,6, Konzept des Siegers 66,8.",
    "Jeder Punkt gleich teuer": "Der Beste gewinnt, doppelte Güte kostet das Doppelte, zwei halbe Preise: Güte aller 100,0 wie mit einem Preis, Konzept des Siegers 45,0 statt 60,0.",
    "Passender zweiter Preis": "Unscharfe Jury (r = 4), zweiter Preis 33,3: Güte aller 173,2 statt 158,9, Konzept des Siegers 57,7 statt 65,3.",
    "Zu großer zweiter Preis": "Jury-Schärfe 3,6, zwei halbe Preise: Güte aller 150,0 statt 161,9, Konzept des Siegers 50,0 statt 63,1.",
    "Kein zweiter Preis": "Jury-Schärfe 4, alles an den Ersten: Güte aller 158,9, Konzept des Siegers 65,3.",
}
PRESET_GRUPPEN = (("Der Beste gewinnt:", ("Ein Preis", "Zwei halbe Preise", "Jeder Punkt gleich teuer")),
                  ("Unscharfe Jury:", ("Passender zweiter Preis", "Zu großer zweiter Preis", "Kein zweiter Preis")))

# Dieselbe Liste steht in App, PDF und README (tests/test_claims.py vergleicht sie).
VORAUSSETZUNGEN = """* Drei gleiche Bewerber, die weder Risiko scheuen noch suchen.
* Eine feste Preissumme 100: Der Erste bekommt 100 minus den zweiten Preis, der Zweite den zweiten Preis, der Dritte nichts. Die Preissumme ist der Wert für den Gewinner; Kosten der Ausführung sind nicht gesondert gerechnet.
* Die Jury vergibt den ersten Platz mit der Chance Güte hoch r geteilt durch die Summe aller Güte hoch r, den zweiten unter den beiden übrigen nach derselben Regel.
* Verwendet wird nur das Konzept des Erstplatzierten; der zweite Preis ist Geld, keine Teilung des Auftrags.
* Der Aufwand ist auch bei den Verlierern weg; ein Konzept der Güte g kostet 100 · (g/100)^α.
* Alle kennen Preise, Kosten und Regel und entscheiden gleichzeitig, jeder genau einmal.
* Bei gleicher Güte entscheidet das Los. Wer nichts aufwendet, während beide anderen etwas tun, gewinnt nichts.
* Gezeigt wird ein symmetrisches Gleichgewicht: Alle Bewerber verhalten sich gleich (bei den gewürfelten Werten ist nicht bewiesen, dass es das einzige ist)."""
