//! Massepunkt-Löser für n = 2 und n = 3 mit analytischer Ableitung, Preise (1 - z, z).
//!
//! Derselbe Löser wie in der Demo „Wie scharf soll die Jury urteilen?“, erweitert um den zweiten
//! Preis `z` (Anteil an der Preissumme 1), der in der Argumentliste jeweils am Ende steht. Mit z = 0
//! löst er das Spiel mit einem Preis. Ohne fremde Crates.
//!
//! Alles in Kosteneinheiten y = x^alpha: die Gewinnchance hängt an y^s mit s = r/alpha, die Kosten
//! sind y. Gleichungen für die Stufen a_1 > ... > a_m (ln a_i), Wahrscheinlichkeiten p_i und Rente u:
//! U(a_i) = u, a_i U'(a_i) = 0, Summe p = 1. Die letzte Stufe steht für den abgeschnittenen Rest
//! nahe null; der Fehler davon wird durch die unabhängige Abweichungsprüfung (`bestantwort`)
//! gemessen. Keine Konvergenzgarantie.

/// Größtes zulässiges (auf die Stufenhöhe bezogenes) Residuum.
pub const TOL: f64 = 1e-8;

#[derive(Clone)]
pub struct Loesung {
    pub a: Vec<f64>,
    pub p: Vec<f64>,
    pub u: f64,
    pub res: f64,
}

/// Erwarteter Preis bei Log-Gewichten (eigenes lo, Gegner lk und ll). Preise (1 - z, z, 0),
/// nacheinander gezogen. Gibt (P, dP/d(lo, lk, ll), d²P/(dlo d(lo, lk, ll))).
#[inline]
pub fn preis3(lo: f64, lk: f64, ll: f64, z: f64) -> (f64, [f64; 3], [f64; 3]) {
    let lm = lo.max(lk).max(ll);
    let (a, b, c) = ((lo - lm).exp(), (lk - lm).exp(), (ll - lm).exp());
    let inv = 1.0 / (a + b + c);
    let (q, qk, ql) = (a * inv, b * inv, c * inv);
    let mut p = 0.0;
    let mut g = [0.0; 3];
    let mut h = [0.0; 3];
    let mut dazu = |t: f64, d: [f64; 3], dd: [f64; 3]| {
        p += t;
        for m in 0..3 {
            g[m] += t * d[m];
            h[m] += t * (d[0] * d[m] + dd[m]);
        }
    };
    // Platz 1
    dazu((1.0 - z) * q, [1.0 - q, -qk, -ql], [-q * (1.0 - q), q * qk, q * ql]);
    if z != 0.0 {
        // Platz 2 hinter k: qk * e mit e = a / (a + c)
        let e = 1.0 / (1.0 + (ll - lo).exp());
        dazu(
            z * qk * e,
            [1.0 - q - e, 1.0 - qk, -ql - (1.0 - e)],
            [-q * (1.0 - q) - e * (1.0 - e), q * qk, q * ql + e * (1.0 - e)],
        );
        // Platz 2 hinter l: ql * f mit f = a / (a + b)
        let f = 1.0 / (1.0 + (lk - lo).exp());
        dazu(
            z * ql * f,
            [1.0 - q - f, -qk - (1.0 - f), 1.0 - ql],
            [-q * (1.0 - q) - f * (1.0 - f), q * qk + f * (1.0 - f), q * ql],
        );
    }
    (p, g, h)
}

/// Residuen und (wenn `jac`) analytische Jacobi-Matrix. Unbekannte v = [z_1..z_m, p_1..p_m, u].
fn system(v: &[f64], m: usize, n: usize, s: f64, z: f64, jac: bool) -> (Vec<f64>, Vec<f64>) {
    let dim = 2 * m + 1;
    let mut f = vec![0.0; dim];
    let mut j = vec![0.0; if jac { dim * dim } else { 0 }];
    let lw: Vec<f64> = v[..m].iter().map(|y| s * y).collect();
    let p = &v[m..2 * m];
    for i in 0..m {
        let y = v[i].exp();
        let (mut uval, mut vval) = (-y, -y);
        if n == 2 {
            for k in 0..m {
                let q = 1.0 / (1.0 + (lw[k] - lw[i]).exp());
                let qk = 1.0 - q;
                let preis = z + (1.0 - 2.0 * z) * q;
                let t = (1.0 - 2.0 * z) * s * q * qk;
                uval += p[k] * preis;
                vval += p[k] * t;
                if jac {
                    let dv = s * (1.0 - 2.0 * q);
                    j[i * dim + i] += p[k] * t;
                    j[i * dim + k] -= p[k] * t;
                    j[(m + i) * dim + i] += p[k] * dv * t;
                    j[(m + i) * dim + k] -= p[k] * dv * t;
                    j[i * dim + m + k] += preis;
                    j[(m + i) * dim + m + k] += t;
                }
            }
        } else {
            for k in 0..m {
                for l in k..m {
                    let (preis, g, h) = preis3(lw[i], lw[k], lw[l], z);
                    let mult = if k == l { 1.0 } else { 2.0 };
                    let gew = mult * p[k] * p[l];
                    let t = s * g[0];
                    uval += gew * preis;
                    vval += gew * t;
                    if jac {
                        j[i * dim + i] += gew * s * g[0];
                        j[i * dim + k] += gew * s * g[1];
                        j[i * dim + l] += gew * s * g[2];
                        j[(m + i) * dim + i] += gew * s * s * h[0];
                        j[(m + i) * dim + k] += gew * s * s * h[1];
                        j[(m + i) * dim + l] += gew * s * s * h[2];
                        j[i * dim + m + k] += mult * p[l] * preis;
                        j[i * dim + m + l] += mult * p[k] * preis;
                        j[(m + i) * dim + m + k] += mult * p[l] * t;
                        j[(m + i) * dim + m + l] += mult * p[k] * t;
                    }
                }
            }
        }
        // Zeilen durch y_i geteilt: auch die kleinsten Stufen müssen relativ genau stimmen.
        f[i] = (uval - v[2 * m]) / y;
        f[m + i] = vval / y;
        if jac {
            j[i * dim + i] -= y;
            j[(m + i) * dim + i] -= y;
            j[i * dim + 2 * m] = -1.0;
            for c in 0..dim {
                j[i * dim + c] /= y;
                j[(m + i) * dim + c] /= y;
            }
            j[i * dim + i] -= f[i];
            j[(m + i) * dim + i] -= f[m + i];
        }
    }
    f[2 * m] = p.iter().sum::<f64>() - 1.0;
    if jac {
        for k in 0..m {
            j[2 * m * dim + m + k] = 1.0;
        }
    }
    (f, j)
}

fn quad(f: &[f64]) -> f64 {
    f.iter().map(|x| x * x).sum()
}

pub fn norm(v: &[f64]) -> f64 {
    v.iter().fold(0.0f64, |a, b| a.max(b.abs()))
}

/// Gedämpftes Newton-Verfahren (Levenberg-Marquardt). Stufen müssen fallend bleiben.
pub fn loese(start: &Loesung, n: usize, s: f64, max_iter: usize, z: f64) -> Loesung {
    let m = start.a.len();
    let dim = 2 * m + 1;
    let mut v: Vec<f64> = start.a.iter().map(|a| a.ln()).collect();
    v.extend_from_slice(&start.p);
    v.push(start.u);
    let (mut f, mut j) = system(&v, m, n, s, z, true);
    let mut lambda = 1e-6;
    let zulaessig = |v: &[f64]| {
        v[m..2 * m].iter().all(|&p| p > 0.0 && p <= 1.0)
            && v[..m].iter().all(|&y| y < 0.0 && y > -60.0)
            && v[..m].windows(2).all(|w| w[1] < w[0] - 1e-3)
    };
    for _ in 0..max_iter {
        if norm(&f) < 1e-11 {
            break;
        }
        // Spaltenskalierung, dann (J^T J + lambda I) d = -J^T f
        let mut sk = vec![0.0; dim];
        for c in 0..dim {
            let mut s2 = 0.0;
            for r in 0..dim {
                s2 += j[r * dim + c] * j[r * dim + c];
            }
            sk[c] = if s2 > 0.0 { 1.0 / s2.sqrt() } else { 1.0 };
        }
        let mut gelungen = false;
        // zuerst der reine Newton-Schritt
        let mut js = j.clone();
        for r in 0..dim {
            for c in 0..dim {
                js[r * dim + c] *= sk[c];
            }
        }
        let neg: Vec<f64> = f.iter().map(|x| -x).collect();
        if let Some(mut d) = loese_linear(js.clone(), neg.clone()) {
            for c in 0..dim {
                d[c] *= sk[c];
            }
            let mut schritt = 1.0;
            for _ in 0..8 {
                let vn: Vec<f64> = v.iter().zip(&d).map(|(x, y)| x + schritt * y).collect();
                if zulaessig(&vn) {
                    let (fn_, _) = system(&vn, m, n, s, z, false);
                    if quad(&fn_) < quad(&f) * (1.0 - 0.25 * schritt) {
                        v = vn;
                        gelungen = true;
                        break;
                    }
                }
                schritt *= 0.5;
            }
        }
        if !gelungen {
            let mut jtj = vec![0.0; dim * dim];
            let mut jtf = vec![0.0; dim];
            for r in 0..dim {
                for c in 0..dim {
                    let x = js[r * dim + c];
                    jtf[c] -= x * f[r];
                    for c2 in 0..dim {
                        jtj[c * dim + c2] += x * js[r * dim + c2];
                    }
                }
            }
            for _ in 0..25 {
                let mut a = jtj.clone();
                for c in 0..dim {
                    a[c * dim + c] += lambda;
                }
                if let Some(mut d) = loese_linear(a, jtf.clone()) {
                    for c in 0..dim {
                        d[c] *= sk[c];
                    }
                    let vn: Vec<f64> = v.iter().zip(&d).map(|(x, y)| x + y).collect();
                    if zulaessig(&vn) {
                        let (fn_, _) = system(&vn, m, n, s, z, false);
                        if quad(&fn_) < quad(&f) {
                            v = vn;
                            lambda = (lambda * 0.2).max(1e-14);
                            gelungen = true;
                            break;
                        }
                    }
                }
                lambda = (lambda * 10.0).max(1e-10);
                if lambda > 1e10 {
                    break;
                }
            }
        }
        if !gelungen {
            break;
        }
        let neu = system(&v, m, n, s, z, true);
        f = neu.0;
        j = neu.1;
    }
    Loesung {
        a: v[..m].iter().map(|y| y.exp()).collect(),
        p: v[m..2 * m].to_vec(),
        u: v[2 * m],
        res: norm(&f),
    }
}

/// Start mit drei Stufen aus einer festen Liste von Versuchen.
pub fn start3(n: usize, s: f64, z: f64) -> Option<Loesung> {
    for &lam in &[0.35, 0.5, 0.2, 0.65, 0.1, 0.8] {
        for &a1 in &[0.6, 0.8, 0.45, 0.9, 0.35] {
            let roh: Vec<f64> = (0..3).map(|i| f64::powi(lam, i)).collect();
            let su: f64 = roh.iter().sum();
            let st = Loesung {
                a: (0..3).map(|i| a1 * f64::powi(lam, i)).collect(),
                p: roh.iter().map(|x| x / su).collect(),
                u: 0.0,
                res: 1.0,
            };
            let l = loese(&st, n, s, 120, z);
            if l.res < TOL {
                return Some(l);
            }
        }
    }
    None
}

/// Eine Stufe unten anfügen. None, wenn keiner der Versuche konvergiert.
pub fn anfuegen(l: &Loesung, n: usize, s: f64, z: f64) -> Option<Loesung> {
    let m = l.a.len();
    if m < 2 {
        return None;
    }
    let lam = (l.a[m - 1] / l.a[m - 2]).min(0.9);
    let rho = (l.p[m - 1] / l.p[m - 2]).min(0.9);
    for &(f, anteil) in &[
        (lam, rho / (1.0 + rho)),
        (lam, 0.3),
        (0.6, 0.4),
        (0.8, 0.45),
        (0.4, 0.3),
        (0.5, 0.5),
        (0.25, 0.2),
        (0.9, 0.5),
    ] {
        let mut st = l.clone();
        st.a.push(st.a[m - 1] * f);
        let q = st.p[m - 1] * anteil.clamp(0.05, 0.6);
        st.p[m - 1] -= q;
        st.p.push(q);
        let neu = loese(&st, n, s, 60, z);
        if neu.res < TOL {
            return Some(neu);
        }
    }
    None
}

/// Sekantenvorhersage für die Fortsetzung. None, wenn die Vorhersage unzulässig wäre.
fn vorhersage(alt: &Loesung, akt: &Loesung, faktor: f64) -> Option<Loesung> {
    let a: Vec<f64> = akt.a.iter().zip(&alt.a).map(|(x, y)| (x.ln() + faktor * (x.ln() - y.ln())).exp()).collect();
    let p: Vec<f64> = akt.p.iter().zip(&alt.p).map(|(x, y)| x + faktor * (x - y)).collect();
    if p.iter().any(|&q| q <= 0.0) || a.windows(2).any(|w| w[1] >= w[0]) || a[0] >= 1.0 {
        return None;
    }
    Some(Loesung { a, p, u: akt.u + faktor * (akt.u - alt.u), res: 1.0 })
}

/// Fortsetzung entlang eines Wegs (s, z)(t), t von 0 bis 1, bei fester Stufenzahl.
fn weg(l: &Loesung, n: usize, von: (f64, f64), nach: (f64, f64), h0: f64) -> Option<Loesung> {
    let ort = |t: f64| (von.0 + t * (nach.0 - von.0), von.1 + t * (nach.1 - von.1));
    let mut akt = l.clone();
    let mut alt: Option<(Loesung, f64)> = None;
    let mut t = 0.0f64;
    let mut h = h0.min(1.0);
    let mut versuche = 0;
    while t < 1.0 - 1e-12 {
        versuche += 1;
        if versuche > 400 {
            return None;
        }
        let ziel = if 1.0 - t <= h { 1.0 } else { t + h };
        let start = alt
            .as_ref()
            .and_then(|(a, t_alt)| vorhersage(a, &akt, (ziel - t) / (t - t_alt)))
            .unwrap_or_else(|| akt.clone());
        let (s, z) = ort(ziel);
        let neu = loese(&start, n, s, 30, z);
        if neu.res < TOL {
            alt = Some((akt, t));
            akt = neu;
            t = ziel;
            h *= 1.6;
        } else {
            h *= 0.5;
            if h < 1e-5 {
                return None;
            }
        }
    }
    Some(akt)
}

/// Fortsetzung in der Schärfe s bei festem zweitem Preis.
pub fn fortsetzen(l: &Loesung, n: usize, s_von: f64, s_nach: f64, z: f64) -> Option<Loesung> {
    if (s_nach - s_von).abs() < 1e-12 {
        return Some(l.clone());
    }
    weg(l, n, (s_von, z), (s_nach, z), 0.1 / (s_nach - s_von).abs())
}

/// Fortsetzung im zweiten Preis bei fester Schärfe.
pub fn fortsetzen_preis(l: &Loesung, n: usize, s: f64, z_von: f64, z_nach: f64) -> Option<Loesung> {
    if (z_nach - z_von).abs() < 1e-12 {
        return Some(l.clone());
    }
    weg(l, n, (s, z_von), (s, z_nach), 0.05 / (z_nach - z_von).abs())
}

/// Alle Kombinationen der n-1 Gegner über den Massepunkten: (Wahrscheinlichkeit, Aufwände in y).
pub fn gegnerkombis(a: &[f64], p: &[f64], n: usize) -> Vec<(f64, [f64; 2])> {
    let m = a.len();
    let mut aus = Vec::new();
    for k in 0..m {
        if n == 2 {
            aus.push((p[k], [a[k], 0.0]));
        } else {
            for l in k..m {
                let mult = if k == l { 1.0 } else { 2.0 };
                aus.push((mult * p[k] * p[l], [a[k], a[l]]));
            }
        }
    }
    aus
}

/// Nutzen U(y) - y gegen die Kombinationen (n = 3, Preise (1-z, z, 0)). Gegner-Aufwände > 0.
pub fn nutzen(y: f64, kombis: &[(f64, [f64; 2])], s: f64, z: f64) -> f64 {
    let lo = if y > 0.0 { s * y.ln() } else { f64::NEG_INFINITY };
    let mut u = 0.0;
    for (gew, g) in kombis {
        u += gew * preis3(lo, s * g[0].ln(), s * g[1].ln(), z).0;
    }
    u - y
}

/// Größter Nutzen über alle y in [0, 1]: feines logarithmisches Raster plus Goldener Schnitt
/// um jedes lokale Maximum. Gibt (max U, Stelle). Nur n = 3.
pub fn bestantwort(a: &[f64], kombis: &[(f64, [f64; 2])], s: f64, punkte: usize, z: f64) -> (f64, f64) {
    let u0 = nutzen(0.0, kombis, s, z);
    let amin = a.iter().cloned().fold(1.0, f64::min);
    let lo = (amin * 1e-2).max(1e-14).ln();
    let hi = 0.0f64;
    let f = |x: f64| nutzen(x.exp(), kombis, s, z);
    let mut werte = Vec::with_capacity(punkte + 1);
    for i in 0..=punkte {
        let x = lo + (hi - lo) * i as f64 / punkte as f64;
        werte.push((x, f(x)));
    }
    let mut best = (u0, 0.0);
    for i in 0..=punkte {
        let links = if i == 0 { f64::MIN } else { werte[i - 1].1 };
        let rechts = if i == punkte { f64::MIN } else { werte[i + 1].1 };
        if werte[i].1 >= links && werte[i].1 >= rechts {
            let mut l = werte[i.saturating_sub(1)].0;
            let mut r = werte[(i + 1).min(punkte)].0;
            for _ in 0..50 {
                let m1 = r - 0.618_033_988_749_895 * (r - l);
                let m2 = l + 0.618_033_988_749_895 * (r - l);
                if f(m1) < f(m2) {
                    l = m1;
                } else {
                    r = m2;
                }
            }
            let x = 0.5 * (l + r);
            let v = f(x);
            if v > best.0 {
                best = (v, x.exp());
            }
        }
    }
    best
}

/// Lineares Gleichungssystem (Gauß mit Spaltenpivot). None bei Singularität.
pub fn loese_linear(mut a: Vec<f64>, mut b: Vec<f64>) -> Option<Vec<f64>> {
    let n = b.len();
    for c in 0..n {
        let mut piv = c;
        for r in c + 1..n {
            if a[r * n + c].abs() > a[piv * n + c].abs() {
                piv = r;
            }
        }
        if a[piv * n + c].abs() < 1e-300 {
            return None;
        }
        if piv != c {
            for k in 0..n {
                a.swap(c * n + k, piv * n + k);
            }
            b.swap(c, piv);
        }
        for r in c + 1..n {
            let f = a[r * n + c] / a[c * n + c];
            if f != 0.0 {
                for k in c..n {
                    a[r * n + k] -= f * a[c * n + k];
                }
                b[r] -= f * b[c];
            }
        }
    }
    let mut x = vec![0.0; n];
    for r in (0..n).rev() {
        let mut s = b[r];
        for k in r + 1..n {
            s -= a[r * n + k] * x[k];
        }
        x[r] = s / a[r * n + r];
    }
    Some(x)
}

pub struct Kenn {
    /// Güte aller Konzepte zusammen
    pub gesamt: f64,
    /// Konzept des Siegers (Güte dessen, der den ersten Preis bekommt)
    pub sieger: f64,
    pub zweiter: f64,
    pub maximum: f64,
    /// erwartete Kosten aller
    pub kosten: f64,
}

/// Kennzahlen in Güte x = y^(1/alpha) für n = 2 oder 3 (unabhängig vom zweiten Preis: es zählt,
/// wer auf welchem Platz steht).
pub fn kennzahlen(a: &[f64], p: &[f64], n: usize, s: f64, alpha: f64) -> Kenn {
    let x = |y: f64| y.powf(1.0 / alpha);
    let nf = n as f64;
    let gesamt = nf * a.iter().zip(p).map(|(&y, &q)| q * x(y)).sum::<f64>();
    let kosten = nf * a.iter().zip(p).map(|(&y, &q)| q * y).sum::<f64>();
    let k = gegnerkombis(a, p, n);
    let (mut sieger, mut zweiter) = (0.0, 0.0);
    for (&y, &q) in a.iter().zip(p) {
        let lo = s * y.ln();
        let (mut c1, mut c2) = (0.0, 0.0);
        for (gew, g) in &k {
            if n == 2 {
                let w = 1.0 / (1.0 + (s * g[0].ln() - lo).exp());
                c1 += gew * w;
                c2 += gew * (1.0 - w);
            } else {
                let (lk, ll) = (s * g[0].ln(), s * g[1].ln());
                c1 += gew * preis3(lo, lk, ll, 0.0).0;
                c2 += gew * preis3(lo, lk, ll, 1.0).0;
            }
        }
        sieger += nf * q * x(y) * c1;
        zweiter += nf * q * x(y) * c2;
    }
    let mut ord: Vec<usize> = (0..a.len()).collect();
    ord.sort_by(|&i, &j| a[i].partial_cmp(&a[j]).unwrap());
    let mut f = 0.0;
    let mut maximum = 0.0;
    for &i in &ord {
        let g = f + p[i];
        maximum += x(a[i]) * (g.powi(n as i32) - f.powi(n as i32));
        f = g;
    }
    Kenn { gesamt, sieger, zweiter, maximum, kosten }
}

/// Größter Gewinn durch einseitiges Abweichen (Preissumme 1).
pub fn luecke(l: &Loesung, s: f64, z: f64) -> f64 {
    let k = gegnerkombis(&l.a, &l.p, 3);
    bestantwort(&l.a, &k, s, 400, z).0 - l.u
}

/// Stufen anfügen, bis die Lücke unter `ziel` ist, höchstens `stufen` Stufen.
fn wachsen(mut l: Loesung, s: f64, z: f64, stufen: usize, ziel: f64) -> (Loesung, f64) {
    let mut g = luecke(&l, s, z);
    while l.a.len() < stufen && g >= ziel {
        match anfuegen(&l, 3, s, z) {
            Some(x) => l = x,
            None => break,
        }
        g = luecke(&l, s, z);
    }
    (l, g)
}

/// Start mit zwei Stufen (eine große nahe 1/3, eine kleine): kurz unter der reinen Grenze s* hat
/// das Gleichgewicht nur wenige Stufen. Feste Liste von Versuchen.
pub fn start2(n: usize, s: f64, z: f64) -> Option<(Loesung, f64)> {
    let mut beste: Option<(Loesung, f64)> = None;
    for &a1 in &[0.34, 0.38, 0.3, 0.44] {
        for &a2 in &[1e-2, 3e-3, 4e-2] {
            for &p1 in &[0.95, 0.99, 0.85] {
                let st = Loesung { a: vec![a1, a2], p: vec![p1, 1.0 - p1], u: 0.0, res: 1.0 };
                let l = loese(&st, n, s, 120, z);
                if l.res < TOL {
                    let g = luecke(&l, s, z);
                    if beste.as_ref().map_or(true, |b| g < b.1) {
                        beste = Some((l, g));
                    }
                    if g < 1e-7 {
                        return beste;
                    }
                }
            }
        }
    }
    beste
}

/// Symmetrisches gemischtes Gleichgewicht für drei Bewerber. Wege:
/// 1 direkt bei (s, z); 2 ein Preis bei s aufbauen und im zweiten Preis fortsetzen;
/// 3 bei s = 2,2 bzw. 3 starten und in s fortsetzen; 4 zwei Stufen (`start2`).
/// Gibt (Lösung, Lücke, Weg) des ersten Wegs unter `ziel`, sonst den besten.
pub fn gemischt(s: f64, z: f64, stufen: usize, ziel: f64) -> Option<(Loesung, f64, u8)> {
    let mut beste: Option<(Loesung, f64, u8)> = None;
    let merke = |x: (Loesung, f64), weg: u8, beste: &mut Option<(Loesung, f64, u8)>| -> bool {
        let gut = x.1 < ziel;
        if beste.as_ref().map_or(true, |b| x.1 < b.1) {
            *beste = Some((x.0, x.1, weg));
        }
        gut
    };
    if z > 0.0 && s <= 2.4 {
        if let Some(x) = start2(3, s, z) {
            if merke(x, 4, &mut beste) {
                return beste;
            }
        }
    }
    if s <= 3.0 {
        if let Some(l) = start3(3, s, z) {
            if merke(wachsen(l, s, z, stufen, ziel), 1, &mut beste) {
                return beste;
            }
        }
    }
    // ein Preis bei s: direkt oder von s = 2,2 aus
    let eins = if s <= 2.5 { start3(3, s, 0.0).map(|l| wachsen(l, s, 0.0, 20, 1e-9).0) } else { None };
    let eins = eins.or_else(|| {
        let l = start3(3, 2.2, 0.0).map(|l| wachsen(l, 2.2, 0.0, 20, 1e-9).0)?;
        fortsetzen(&l, 3, 2.2, s, 0.0)
    });
    if let Some(l) = eins {
        if let Some(l2) = fortsetzen_preis(&l, 3, s, 0.0, z) {
            if merke(wachsen(l2, s, z, stufen, ziel), 2, &mut beste) {
                return beste;
            }
        }
    }
    for &s0 in &[2.2, 3.0] {
        if let Some((l0, _)) = start3(3, s0, z).map(|l| wachsen(l, s0, z, 16, 1e-9)) {
            if let Some(l) = fortsetzen(&l0, 3, s0, s, z) {
                if merke(wachsen(l, s, z, stufen, ziel), 3, &mut beste) {
                    return beste;
                }
            }
        }
    }
    beste
}
