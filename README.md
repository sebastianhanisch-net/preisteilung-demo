# Ein Preis oder mehrere? – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-preisteilung-demo.streamlit.app/)**

Ein **Auslober** (ein Verlader) vergibt einen Auftrag mit festem Entgelt. Drei Speditionen, die **Bewerber**, arbeiten je ein **Konzept** aus, die **Jury** bewertet, und gewertet wird nur
das Konzept des Siegers. Der Aufwand ist auch bei den Verlierern weg. Das ist kein Preiswettbewerb: Alle bekommen dasselbe Entgelt geboten. Die **Preissumme** (100) kann der Auslober ganz
dem Ersten geben oder einen Teil davon als **zweiten Preis**, in Geld, an den Zweiten. Die Demo gehört zur Reihe „Preise ausloben“ in den Konzepte-Demos für die Website
„Sebastian Hanisch – Operations Research und Machine Learning“; die weiteren Demos der Reihe ändern je eine andere Annahme (siehe „Verwandte Demos“).

## Kernfrage

**Soll der Auslober seine Preissumme an einen Sieger geben oder einen Teil davon als zweiten Preis?**

Gemessen werden zwei Größen: die **Güte aller Konzepte zusammen** und das **Konzept des Siegers** (die erwartete Güte des Konzepts auf Platz 1, nur dieses wird verwendet).

Unter den Voraussetzungen unten, mit drei Bewerbern, Kosten α = 2 (doppelte Güte kostet das Vierfache) und an den gerechneten Stufen: Urteilt die Jury scharf (Jury-Schärfe 3,6 oder mehr), bringt ein
**passend bemessener** zweiter Preis mehr Güte aller, aber ein schwächeres Konzept des Siegers. Bis zur Jury-Schärfe 3 ist ein einziger Preis die beste Wahl. Ein zu großer zweiter Preis kann die
Güte aller auch senken.

## Voraussetzungen

* Drei gleiche Bewerber, die weder Risiko scheuen noch suchen.
* Eine feste Preissumme 100: Der Erste bekommt 100 minus den zweiten Preis, der Zweite den zweiten Preis, der Dritte nichts. Die Preissumme ist der Wert für den Gewinner; Kosten der Ausführung sind nicht gesondert gerechnet.
* Die Jury vergibt den ersten Platz mit der Chance Güte hoch r geteilt durch die Summe aller Güte hoch r, den zweiten unter den beiden übrigen nach derselben Regel.
* Verwendet wird nur das Konzept des Erstplatzierten; der zweite Preis ist Geld, keine Teilung des Auftrags.
* Der Aufwand ist auch bei den Verlierern weg; ein Konzept der Güte g kostet 100 · (g/100)^α.
* Alle kennen Preise, Kosten und Regel und entscheiden gleichzeitig, jeder genau einmal.
* Bei gleicher Güte entscheidet das Los. Wer nichts aufwendet, während beide anderen etwas tun, gewinnt nichts.
* Gezeigt wird ein symmetrisches Gleichgewicht: Alle Bewerber verhalten sich gleich (bei den gewürfelten Werten ist nicht bewiesen, dass es das einzige ist).

Ein Konzept der Güte 100 kostet damit genau 100. Alle Zahlen sind „je 100“. Bei α > 1 ist die Güte nicht das ausgegebene Geld: bei α = 2 kostet Güte 50 nur 25.

## Modell

Gerechnet wird in Kostenanteilen y = (g/100)^α an der Preissumme. Die Gewinnregel (in der Literatur Tullock-Wettbewerb) hängt dann nur von s = r/α ab.

* **Ohne Würfeln** (s ≤ 1,5, oder 1,5 < s ≤ 2,4 ab dem passenden zweiten Preis) liefert jeder sicher y = s/3 · (2/3 − σ/2), mit σ = zweiter Preis als Anteil.
* **„Der Beste gewinnt“** (in der Literatur All-pay-Auktion): jeder würfelt; der Kostenanteil zum Rang u ist y(u) = (1 − 3σ) u² + 2σ u, die Güte 100 · y(u)^(1/α).
* **Dazwischen** gibt es keine geschlossene Formel. Die App zeigt endlich viele Gütestufen mit Wahrscheinlichkeiten.

Der passende zweite Preis bei 1,5 α < r ≤ 2,4 α ist z* = 100 · (4/3 − 2α/r): Dann bleibt jedem nichts übrig, und die Güte aller erreicht ihr Maximum 300 · (1/3)^(1/α). Mehr kann keine Aufteilung der
Preissumme und kein Gleichgewicht liefern (α ≥ 1), weil niemand einen negativen Ertrag erwartet. Die Herleitungen stehen im Expander „Mathematische Formulierung“ der App.

## Bedienung

Zwei Experimente mit je zwei Reglern: „Der Beste gewinnt“ (Kostenform α 1 bis 4 in Schritten von 0,5; zweiter Preis 0 bis 50) und „Jury mit einstellbarer Schärfe“ (α = 2 fest; Jury-Schärfe 2, 3, 3,6,
4, 4,4, 4,8, 5, 6 oder „der Beste gewinnt“; zweiter Preis in 14 Größen, darunter die passenden 22,2, 33,3 und 42,4). Sechs Beispiele im Schnellstart, je Experiment das Bild beider Maße über alle
Größen des zweiten Preises und ein PDF mit den Werten der Einstellung, dazu die Kernfrage und die Grenzen. Die Adresszeile speichert die Einstellung (`?alpha=2&zweit=50&r=4&zweit2=33.3`, „der Beste gewinnt“ als `r=inf`).

## Befunde

**Der Beste gewinnt** (Güte aller Konzepte zusammen / Konzept des Siegers, je 100; aus der Formel):

| α | ein Preis | zweiter Preis 25 | zwei halbe Preise (50) |
|---|---|---|---|
| 1 | 100,0 / 60,0 | 100,0 / 52,5 | 100,0 / 45,0 |
| 1,5 | 128,6 / 69,2 | 135,8 / 64,3 | 139,7 / 58,5 |
| 2 | 150,0 / 75,0 | 161,0 / 71,4 | 166,6 / 66,8 |
| 4 | 200,0 / 85,7 | 214,3 / 84,1 | 220,5 / 81,7 |

An jedem der 51 Schritte des Reglers zweiter Preis und jeder α-Stellung: Das Siegerkonzept fällt mit dem zweiten Preis; die Güte aller steigt bei α > 1 und bleibt bei α = 1 gleich 100. Für das Siegerkonzept ist das
ein Beweis (α ≥ 1), für die Güte aller nur gerechnet.

**Jury mit einstellbarer Schärfe** (α = 2; Güte aller / Konzept des Siegers; „passend“ = die größte Güte aller):

| Jury-Schärfe r | ein Preis | passender zweiter Preis | mit passendem | zwei halbe Preise |
|---|---|---|---|---|
| 2 | 141,4 / 47,1 | keiner | wie ein Preis | 111,8 / 37,3 |
| 3 | 173,2 / 57,7 | keiner | wie ein Preis | 136,9 / 45,6 |
| 3,6 | 161,9 / 63,1 | 22,2 | 173,2 / 57,7 | 150,0 / 50,0 |
| 4 | 158,9 / 65,3 | 33,3 | 173,2 / 57,7 | 158,1 / 52,7 |
| 4,4 | 157,1 / 66,9 | 42,4 | 173,2 / 57,7 | 165,8 / 55,3 |
| 4,8 | 155,7 / 68,2 | 50 | 173,2 / 57,7 | wie passend |
| 5 | 155,2 / 68,7 | 50 | 172,3 / 58,1 | wie passend |
| 6 | 153,5 / 70,5 | 50 | 170,1 / 59,7 | wie passend |
| der Beste | 150,0 / 75,0 | 50 | 166,6 / 66,8 | wie passend |

Von r = 3,6 bis 4,8 erreicht der passende zweite Preis die höchste mögliche Güte aller (173,2, bewiesen); darüber ist 50 die beste der 14 gerechneten Größen.

| Frage | Befund |
|---|---|
| Schadet ein zu großer zweiter Preis? | Bei r = 3,6 bringen zwei halbe Preise nur 150,0 statt 161,9 (ab einem zweiten Preis von rund 36 weniger als mit einem Preis), bei r = 4 nur 158,1 statt 158,9 (ab rund 49). Bis r = 3 senkt jeder zweite Preis beide Maße. |
| Was passiert zwischen keinem und dem passenden Preis? | In den Stufen r = 3,6 bis 4,4 steigt die Güte aller bis zum passenden zweiten Preis und fällt danach; ab r = 4,8 steigt sie bis 50. Das Konzept des Siegers fällt mit dem zweiten Preis an jeder gerechneten Stelle. |
| Ist das höchste Konzept das des Siegers? | Ohne Würfeln und bei „der Beste gewinnt“ ja. Sonst liegt die erwartete höchste Güte etwas höher, an den gerechneten Stellen um höchstens 0,36. |
| Wie gut sind die vorgerechneten Stufen? | An allen 65 gewürfelten Stellen gewinnt ein einzelner Bewerber durch Abweichen weniger als 0,001 von 100. |
| Was, wenn man beide Konzepte nutzt? | Gewichtet nach den Preisanteilen: bei „der Beste gewinnt“, α = 2 und zwei halben Preisen 62,5 statt 75,0 mit einem Preis. |

**Zweites Gleichgewicht** „zwei treten an, einer bleibt weg“ (bei α = 2, mit einem Preis, ab Jury-Schärfe rund 2,7): bei r = 4 Güte aller 141,4 und Siegerkonzept 70,7, bei „der Beste gewinnt“ 133,3 und 80,0. Auch dagegen
ist mit passendem zweitem Preis die Güte aller höher und das Siegerkonzept schwächer.

## Methodik

Kennzahlen aus den Gütestufen: Aufzählung aller Kombinationen der beiden Gegner (numpy). „Der Beste gewinnt“: Gauß-Legendre-Quadratur über die Ränge. Wo nicht gewürfelt wird, eine Formel. Für den Rest
rechnet ein Newton-Verfahren die Stufen und Wahrscheinlichkeiten so, dass jede Stufe gleich viel bringt und lokal am besten ist. **Es hat keine Konvergenzgarantie**, und dass das gerechnete Gleichgewicht
das einzige symmetrische ist, ist nicht bewiesen. Diese 65 Fälle sind **vorgerechnet** und liegen in `messung/gemischt.json` (2 bis 23 Stufen je Fall); die App rechnet daraus Kennzahlen und den größten
Gewinn durch Abweichen selbst. Neu rechnen (Rust, keine fremden Pakete) aus dem Ordner `vorrechnen/`:

```bash
cargo run --release --offline
```

Das schreibt `messung/gemischt.json` neu; die Tests prüfen die Datei dann erneut.

## Ehrliche Grenzen

* Nur drei Bewerber und zwei Preise; gleiche Werte und Kosten, alles bekannt. Bei privaten Fähigkeiten ist es eine andere Rechnung (siehe Quellen).
* Nur symmetrische Gleichgewichte; „zwei von drei“ und weitere sind möglich.
* Kosten g^α; die Beweise gelten für α ≥ 1.
* Die vorgerechneten Werte (r von 3,6 bis 6) sind numerisch und ohne Konvergenzgarantie.
* Der zweite Preis ist Geld, keine Teilung des Auftrags; keine Teilnahmekosten, Risiko unbeachtet.
* Keine Vorhersage für Menschen.

## Bekanntes und Quellen

Dass ein zweiter Preis bei konvexen Kosten mehr Aufwand bringen kann, ist bekannt; die Demo rechnet es für drei Bewerber mit bekannten Werten nach und zeigt beide Maße nebeneinander.

* B. Moldovanu, A. Sela, „The Optimal Allocation of Prizes in Contests“, Fassung vom 5. Juni 2000: bei privaten Fähigkeiten, linearen Kosten und wenn der Beste sicher gewinnt ist ein einziger erster Preis
  optimal für die Summe der Aufwände (Prop. 3.2); bei konvexen Kosten eine Bedingung, wann zwei Preise besser sind (Prop. 4.3); zu zweit zählt nur der Unterschied der Preise (Fußn. 28).
* S. Chawla, J. Hartline, B. Sivan, „Optimal Crowdsourcing Contests“, arXiv 1111.2893: bei unabhängig gleich verteilten, privaten Fähigkeiten, linearen Kosten und wenn der Beste gewinnt ist für den **besten**
  Beitrag „alles an den Ersten“ unter allen festen Aufteilungen optimal. Die Lage der Demo (bekannte, gleiche Werte) ist eine andere.
* I. Letina, S. Liu, N. Netzer, „Optimal Contest Design: Tuning the Heat“, CEPR DP14854 (April 2022), Prop. 2: bei gleichen Bewerbern, konvexen Kosten und dem Ziel „Aufwand minus Preise“ sind bei drei
  Bewerbern zwei gleiche Preise optimal, wobei sich die Gewinnchance nach den Kosten hoch 2,4 richtet. In dieser Demo ist bei r = 2,4 α der passende zweite Preis 50 (eigene Rechnung).
* E. Dechenaux, D. Kovenock, R. M. Sheremeta, Übersicht über Experimente zu Wettbewerben (MPRA 59714), Abschnitt 3.3, geben Barut und Kovenock (1998) so wieder: Gewinnt sicher der höchste Aufwand, sind alle
  gleich, kennen sich und bekommt der m-te den m-ten Preis, der Letzte nichts, dann gibt jede Aufteilung dieselbe erwartete Aufwandssumme. In dieser Demo entspricht das α = 1 bei „der Beste gewinnt“.

## Verwandte Demos

In derselben Reihe: [Wie scharf soll die Jury urteilen?](https://sebastianhanisch-jury-schaerfe-demo.streamlit.app),
[Lohnen mehr Bewerber?](https://sebastianhanisch-mehr-bewerber-demo.streamlit.app),
[Dem Schwächeren helfen?](https://sebastianhanisch-bonus-oder-vorsprung-demo.streamlit.app) und
[Bietergemeinschaften: Wer teilt wie?](https://sebastianhanisch-bietergemeinschaft-demo.streamlit.app).

[Einzelgut-Auktion](https://sebastianhanisch-einzelgut-auktion-demo.streamlit.app) hat einen Preis und private Werte.
[Positionsauktion](https://sebastianhanisch-positionsauktion-demo.streamlit.app) hat Rangplätze, aber nur die Gewinner zahlen.

## Tests

277 Tests in `tests/`: die Handrechnung mit zwei Preisen (`test_algorithm.py`), alle sechs Reihenfolgen als exakte Brüche, Stichproben und Formeln als Orakel (`test_oracle_formeln.py`), die
vorgerechnete Tabelle mit festen Schranken, Negativkontrolle und Vergleichswerten (`test_oracle_tabelle.py`), die Zahlen dieser README, der App-Texte, Hilfetexte und Beispiel-Texte (`test_claims.py`),
Verdikte, Randfälle, Presets, Layout, AppTest, Fußzeile, Laufzeit-Importe und das Neuladen der Hilfsmodule.

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

## Dateistruktur

| Datei | Zweck |
|---|---|
| `app.py` | Streamlit-App |
| `pte_kern.py` | Preisanteile, Formeln an den Rändern, Kennzahlen, größter Gewinn durch Abweichen |
| `pte_tabelle.py` | Liest die vorgerechneten Gütestufen |
| `pte_evaluation.py` | Gleichgewicht je Einstellung, Kurven und Verdikte |
| `pte_constants.py` | Regler-Werte, Farben, Presets, Text der Voraussetzungen |
| `pte_visualization.py` | Plotly-Abbildungen (Achsen fest) |
| `pte_pdf_export.py` | PDF-Bericht (fpdf2) |
| `pte_presets.py` | Permalink und Presets |
| `pte_layout.py` | Fester Kopf |
| `pte_rng.py` | Zufallsgenerator für die Ziehungen in den Tests |
| `modul_frisch.py` | Lädt geänderte Hilfsmodule neu |
| `messung/gemischt.json` | Vorgerechnete Gütestufen |
| `vorrechnen/` | Programm, das die Datei schreibt (Rust) |
| `tests/` | Tests (siehe oben) |
| `requirements.txt`, `requirements-dev.txt` | Laufzeit- und Test-Bibliotheken |
| `.github/workflows/tests.yml` | CI (Push, Pull Request, wöchentlich) |

## Bewusst nicht umgesetzt

Andere Bewerberzahlen, mehr als zwei Preise, ungleiche Bewerber und Gruppen sind die Themen der anderen Demos der Reihe oder nicht gerechnet. Ist der Auftragsanteil
dem Zweiten genauso viel wert wie das Geld, ändert die Teilung des Auftrags statt eines zweiten Geldpreises am Verhalten nichts, nur am Ertrag des Auslobers; die Demo rechnet ihn nur im genannten Fall.

## Lokal ausführen

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

Gebaut mit Streamlit, Plotly, NumPy und fpdf2.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html).
