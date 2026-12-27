//! Cars, from the video maker (the user found the game's own car and gear sounds wrong,
//! 2026-12-24, and liked these): the car you're in, a car's engine from outside, and a car
//! going by fast. Anything turning or firing is a train of pushes into something solid; noise
//! is only for rolling rubber and moving air.

use crate::material::drive;
use crate::synth::{contact, samples, set_peak, Rng};
use crate::SR;
use medbox_core::dsp::Biquad;

type Modes<'a> = &'a [(f32, f32, f32)];

fn lowpass(f: f32) -> Biquad {
    Biquad::new_lowpass(SR as f64, f as f64, 0.707)
}

fn bandpass(f: f32, q: f32) -> Biquad {
    Biquad::new_bandpass(SR as f64, f as f64, q as f64)
}

/// Fade in and out over `edge` seconds, so a scene's sound doesn't click on.
fn edges(x: &mut [f32], edge: f32) {
    let n = x.len();
    let e = samples(edge).max(1);
    for i in 0..n {
        let k = (i.min(n - 1 - i) as f32 / e as f32).min(1.0);
        x[i] *= k;
    }
}

/// Pushes at `hz(t)` a second for `seconds`, each `touch` long, rung through `modes`.
fn pulses(seconds: f32, touch: f32, modes: Modes, r: &mut Rng, hz: impl Fn(f32) -> f32, amp: impl Fn(f32, usize) -> f32) -> Vec<f32> {
    let mut force = Vec::new();
    let (mut t, mut k) = (0.0f32, 0usize);
    while t < seconds {
        contact(&mut force, t, touch, amp(t, k) * r.range(0.93, 1.0));
        t += 1.0 / hz(t).max(1.0) * r.range(0.985, 1.015);
        k += 1;
    }
    let mut x = drive(modes, &force, 0.3);
    x.truncate(samples(seconds));
    x.resize(samples(seconds), 0.0);
    x
}

/// Add `x` into `out` at a peak of `level`.
fn lay(out: &mut [f32], x: &[f32], level: f32) {
    let p = x.iter().fold(0.0f32, |m, s| m.max(s.abs())).max(1e-9);
    for (o, s) in out.iter_mut().zip(x) {
        *o += s * level / p;
    }
}

/// Filtered noise, shaped over time by `shape(t)`: air, or rubber on a road.
fn air(seconds: f32, filters: &mut [(Biquad, f32)], r: &mut Rng, shape: impl Fn(f32) -> f32) -> Vec<f32> {
    let n = samples(seconds);
    let mut x = Vec::with_capacity(n);
    for i in 0..n {
        let w = r.noise();
        let s: f32 = filters.iter_mut().map(|(f, g)| f.process(w) * *g).sum();
        x.push(s * shape(i as f32 / SR));
    }
    x
}

/// A slow wander between 0 and 1, changing its mind every `every` seconds.
fn wander(seconds: f32, every: f32, r: &mut Rng) -> Vec<f32> {
    let steps = (seconds / every) as usize + 3;
    (0..steps).map(|_| r.range(0.0, 1.0)).collect()
}

fn at(w: &[f32], every: f32, t: f32) -> f32 {
    let p = t / every;
    let i = p as usize;
    let u = p - i as f32;
    let u = u * u * (3.0 - 2.0 * u);
    let a = w[i.min(w.len() - 1)];
    let b = w[(i + 1).min(w.len() - 1)];
    a + (b - a) * u
}

const BODY: Modes = &[(48.0, 0.05, 1.0), (96.0, 0.04, 0.85), (150.0, 0.03, 0.6), (240.0, 0.02, 0.4), (420.0, 0.01, 0.2)];
const SUSPENSION: Modes = &[(13.0, 0.12, 1.0), (31.0, 0.08, 0.9), (68.0, 0.04, 0.6), (160.0, 0.02, 0.35)];
const RATTLE: Modes = &[(890.0, 0.012, 1.0), (1530.0, 0.01, 0.8), (2470.0, 0.007, 0.6)];
const EXHAUST: Modes = &[(78.0, 0.05, 1.0), (156.0, 0.035, 0.8), (305.0, 0.02, 0.55), (610.0, 0.01, 0.3), (1180.0, 0.005, 0.15)];

/// Inside an old car at highway speed: the engine through the body, the tyres on the road, the
/// wind on the glass, the thump of the road's seams under both axles, and something on the dash
/// that rattles when they hit. `effort` 0.5 is about sixty miles an hour, 1 is flat out.
pub fn inside(seconds: f32, effort: f32, edge: f32, r: &mut Rng) -> Vec<f32> {
    let e = effort.clamp(0.0, 1.2);
    let n = samples(seconds);
    let mut out = vec![0.0; n];
    let w = wander(seconds, 3.0, r);
    // Four cylinders: two firings a turn, at 1800 to 3400 rpm.
    let rpm = |t: f32| 1800.0 + 1400.0 * e + 180.0 * at(&w, 3.0, t);
    let engine = pulses(seconds, 0.002, BODY, r, |t| rpm(t) / 30.0, |_, k| if k % 2 == 0 { 1.0 } else { 0.8 });
    lay(&mut out, &engine, 0.5);
    let tyres = air(seconds, &mut [(lowpass(380.0), 1.0), (bandpass(850.0, 0.8), 0.35)], r, |t| 0.8 + 0.2 * at(&w, 3.0, t));
    lay(&mut out, &tyres, 0.55 + 0.25 * e);
    let wind = air(seconds, &mut [(bandpass(1500.0, 0.6), 1.0)], r, |t| 0.7 + 0.3 * at(&w, 3.0, t + 1.3));
    lay(&mut out, &wind, 0.12 + 0.12 * e);
    // The road's seams: front wheels, then back, and the rattle.
    let mut seams = Vec::new();
    let mut rattle = Vec::new();
    let mut t = r.range(0.4, 1.2);
    while t < seconds - 0.3 {
        contact(&mut seams, t, 0.006, 1.0);
        contact(&mut seams, t + 0.095, 0.006, 0.8);
        for k in 0..r.range(2.0, 5.0) as usize {
            contact(&mut rattle, t + 0.01 + 0.04 * k as f32, 0.0004, r.range(0.3, 1.0));
        }
        t += r.range(1.1, 2.6) / (0.6 + 0.8 * e);
    }
    let thumps = drive(SUSPENSION, &seams, 0.4);
    let mut thumps = thumps;
    thumps.resize(n, 0.0);
    lay(&mut out, &thumps, 0.45);
    let mut rattle = drive(RATTLE, &rattle, 0.1);
    rattle.resize(n, 0.0);
    lay(&mut out, &rattle, 0.06);
    edges(&mut out, edge);
    set_peak(&mut out, 0.7);
    out
}

/// A car's engine heard from outside, through its exhaust. `effort` 0 is idling; above that it
/// pulls away, revving up over the first two thirds and then holding.
pub fn engine(seconds: f32, effort: f32, r: &mut Rng) -> Vec<f32> {
    let e = effort.clamp(0.0, 1.0);
    let n = samples(seconds);
    let w = wander(seconds, 0.7, r);
    let rpm = |t: f32| {
        let k = (t / (seconds * 0.66).max(0.1)).min(1.0);
        750.0 + 40.0 * at(&w, 0.7, t) + e * 3600.0 * k.sqrt()
    };
    let mut out = pulses(seconds, 0.0015, EXHAUST, r, |t| rpm(t) / 30.0, |t, k| (if k % 4 == 3 { 0.85 } else { 1.0 }) * (0.7 + 0.3 * (rpm(t) / 4400.0)));
    // The rush of the exhaust gas itself, louder as it revs.
    let mut puff = bandpass(450.0, 0.9);
    for (i, o) in out.iter_mut().enumerate() {
        let t = i as f32 / SR;
        *o += 0.25 * puff.process(r.noise()) * (rpm(t) / 4400.0);
    }
    out.truncate(n);
    edges(&mut out, 0.15);
    set_peak(&mut out, 0.7);
    out
}

/// A car going by fast, outside: it comes up out of nothing, roars past at the middle, the
/// engine drops in pitch as it goes, and it's gone.
pub fn passby(seconds: f32, r: &mut Rng) -> Vec<f32> {
    let n = samples(seconds);
    let mid = seconds * 0.5;
    let speed = 30.0; // metres a second
    let near = 4.0;
    let gain = |t: f32| {
        let d = (near * near + (speed * (t - mid)).powi(2)).sqrt();
        near / d
    };
    let doppler = |t: f32| {
        let x = speed * (t - mid);
        let d = (near * near + x * x).sqrt();
        343.0 / (343.0 + speed * x / d)
    };
    let engine = pulses(seconds, 0.0015, EXHAUST, r, |t| 95.0 * doppler(t), |t, _| gain(t));
    let tyres = air(seconds, &mut [(lowpass(700.0), 1.0), (bandpass(1300.0, 0.8), 0.4)], r, |t| gain(t));
    let wind = air(seconds, &mut [(bandpass(2400.0, 0.7), 1.0)], r, |t| gain(t).powi(2));
    let mut out = vec![0.0; n];
    lay(&mut out, &engine, 0.6);
    lay(&mut out, &tyres, 0.7);
    lay(&mut out, &wind, 0.15);
    edges(&mut out, 0.2);
    set_peak(&mut out, 0.85);
    out
}
