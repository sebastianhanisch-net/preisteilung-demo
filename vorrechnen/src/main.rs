//! Rechnet die gemischten Gleichgewichte der Experimente mit unscharfer Jury vor und schreibt `../messung/gemischt.json`.
//!
//! Drei gleiche Bewerber, Kosten x^2 (alpha = 2), Preissumme 1, Preise (1 - z, z, 0). Gerechnet wird für jede Jury-Schärfe r und jede Größe z des
//! zweiten Preises, bei der es kein Gleichgewicht ohne Würfeln gibt (dort gilt eine Formel, dafür wird nichts gerechnet). In Kosteneinheiten
//! y = x^alpha hängt die Rechnung nur von s = r / alpha ab.
//!
//! Ein Verfahren ohne Konvergenzgarantie: jedes Ergebnis wird mit dem größten Gewinn durch Abweichen geprüft, und die App und die Tests rechnen
//! diesen Gewinn selbst nach.

#[allow(dead_code)]
mod atome;

use atome::*;
use std::fmt::Write as _;
use std::time::Instant;

const VERSION: &str = "vorrechnen 0.1.0";
const ALPHA: f64 = 2.0;
/// Jury-Schärfen mit gewürfelten Güten (bis r = 3 gibt es ein Gleichgewicht ohne Würfeln, „der Beste gewinnt“ rechnet die App selbst).
const R_WERTE: [f64; 6] = [3.6, 4.0, 4.4, 4.8, 5.0, 6.0];
/// Größen des zweiten Preises je 100 der Preissumme (dieselben wie im Regler der App).
const GITTER: [f64; 14] = [0.0, 5.0, 10.0, 15.0, 20.0, 200.0 / 9.0, 25.0, 30.0, 100.0 / 3.0, 35.0, 40.0, 1400.0 / 33.0, 45.0, 50.0];
/// Stufen werden angefügt, bis der Gewinn durch Abweichen (Preis 1) darunter liegt.
const ZIEL: f64 = 1e-6;
/// Darüber werden alle Startwege versucht; darüber gilt ein Ergebnis als nicht gelöst.
const SCHRANKE: f64 = 1e-5;
const STUFEN: usize = 24;

fn zahlen(werte: &[f64]) -> String {
    werte.iter().map(|x| format!("{x:.17e}")).collect::<Vec<_>>().join(", ")
}

fn main() {
    let start = Instant::now();
    let mut zeilen = Vec::new();
    let mut fehler = 0usize;
    for &r in &R_WERTE {
        let s = r / ALPHA;
        let z_stern = 4.0 / 3.0 - 2.0 / s;
        let mut vorher: Option<(Loesung, f64)> = None;
        for &je100 in &GITTER {
            let z = je100 / 100.0;
            if s <= 2.4 + 1e-12 && z >= z_stern - 1e-9 {
                continue; // Gleichgewicht ohne Würfeln
            }
            // zuerst Fortsetzung vom vorigen Gitterpunkt, sonst die Wege von vorn
            let mut bestes: Option<(Loesung, f64)> = None;
            if let Some((l, z_alt)) = &vorher {
                if let Some(mut neu) = fortsetzen_preis(l, 3, s, *z_alt, z) {
                    let mut g = luecke(&neu, s, z);
                    while neu.a.len() < STUFEN && g >= ZIEL {
                        match anfuegen(&neu, 3, s, z) {
                            Some(x) => neu = x,
                            None => break,
                        }
                        g = luecke(&neu, s, z);
                    }
                    bestes = Some((neu, g));
                }
            }
            if bestes.as_ref().map_or(true, |b| b.1 >= SCHRANKE) {
                if let Some((l, g, _)) = gemischt(s, z, STUFEN, ZIEL) {
                    if bestes.as_ref().map_or(true, |b| g < b.1) {
                        bestes = Some((l, g));
                    }
                }
            }
            match bestes {
                Some((l, gewinn)) if gewinn < SCHRANKE => {
                    let k = kennzahlen(&l.a, &l.p, 3, s, ALPHA);
                    println!(
                        "r={r} z={je100:.2}: Güte aller {:.3} Sieger {:.3} | Gewinn durch Abweichen {:.1e} Stufen {}",
                        100.0 * k.gesamt,
                        100.0 * k.sieger,
                        100.0 * gewinn,
                        l.a.len()
                    );
                    let mut zeile = String::new();
                    write!(zeile, "    {{\"r\": {r:.17e}, \"z\": {je100:.17e}, \"a\": [{}], \"p\": [{}]}}", zahlen(&l.a), zahlen(&l.p)).unwrap();
                    zeilen.push(zeile);
                    vorher = Some((l, z));
                }
                _ => {
                    println!("r={r} z={je100:.2}: nicht gelöst");
                    fehler += 1;
                }
            }
        }
    }
    let text = format!(
        "{{\n  \"programm\": \"{VERSION}\",\n  \"einheit\": \"a = Kosten der Gütestufe als Anteil an der Preissumme, p = Wahrscheinlichkeit der Stufe, z = zweiter Preis je 100 der Preissumme\",\n  \"punkte\": [\n{}\n  ]\n}}\n",
        zeilen.join(",\n")
    );
    let ziel = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("../messung/gemischt.json");
    std::fs::write(&ziel, text).expect("Datei schreiben");
    println!("{} Punkte geschrieben, {fehler} nicht gelöst, {:.1} s", zeilen.len(), start.elapsed().as_secs_f64());
    if fehler > 0 {
        std::process::exit(1);
    }
}
