//! The De Facto, Big Mark's club, and the gear at Guitar Center (the user, 2026-12-28).
//!
//! A plucked string is a string, not a recording: a Karplus-Strong loop, started from the shape
//! of the string where the pick pulled it, so it begins as a pluck and not as noise. The acoustic
//! has a wooden body under it; the electric goes through an amp. The club's beat is our own,
//! made here, never anybody's song.

use std::f32::consts::TAU;

use medbox_core::dsp::Biquad;

use crate::material::drive;
use crate::music::piano;
use crate::synth::{contact, mix, samples, set_peak, Rng};
use crate::SR;

fn hz(midi: f32) -> f32 {
    440.0 * 2f32.powf((midi - 69.0) / 12.0)
}

/// One string, plucked at `pick` of the way along, ringing for `long` seconds.
pub fn pluck(midi: f32, long: f32, pick: f32, ring: f32, rng: &mut Rng) -> Vec<f32> {
    let f = hz(midi) * rng.range(0.998, 1.002);
    let period = SR / f - 0.5; // the averaging adds half a sample
    let n = period.floor() as usize;
    let frac = period - n as f32;
    // The string pulled into a triangle at the pick, a little different every time.
    let at = (pick * rng.range(0.9, 1.1)).clamp(0.05, 0.5);
    let mut line: Vec<f32> = (0..=n)
        .map(|i| {
            let u = i as f32 / n as f32;
            if u < at { u / at } else { (1.0 - u) / (1.0 - at) }
        })
        .collect();
    let mean = line.iter().sum::<f32>() / line.len() as f32;
    line.iter_mut().for_each(|s| *s -= mean);
    // How much each trip along the string keeps: low strings ring longer.
    let keep = (0.001f32).powf(1.0 / (ring * f)).min(0.9995);
    let total = samples(long + 0.05);
    let mut out = Vec::with_capacity(total);
    let (mut w, mut last) = (0usize, 0.0f32);
    let size = line.len();
    for _ in 0..total {
        let a = line[w];
        let b = line[(w + 1) % size];
        let s = a + (1.0 - frac) * (b - a); // read so the loop is `period` long
        let next = keep * 0.5 * (s + last);
        last = s;
        out.push(s);
        line[w] = next;
        w = (w + 1) % size;
    }
    let fade = samples(0.05).min(out.len());
    let len = out.len();
    for (i, s) in out[len - fade..].iter_mut().enumerate() {
        *s *= 1.0 - (i + 1) as f32 / fade as f32;
    }
    out
}

/// The acoustic on the wall: a string, and the wood box it's in.
fn acoustic(midi: f32, rng: &mut Rng) -> Vec<f32> {
    let string = pluck(midi, 2.2, 0.2, 3.5, rng);
    let mut out = string.clone();
    for (f, q, g) in [(98.0, 4.0, 0.9), (205.0, 5.0, 0.6), (420.0, 3.0, 0.3)] {
        let mut body = Biquad::new_bandpass(SR as f64, f, q);
        for (o, s) in out.iter_mut().zip(&string) {
            *o += g * body.process(*s);
        }
    }
    set_peak(&mut out, 0.6);
    out
}

/// The amp: turned up, so it bites, and the speaker cabinet takes the fizz off the top.
fn amp(x: &mut [f32], gain: f32) {
    let mut low = Biquad::new_highpass(SR as f64, 90.0, 0.7);
    let mut cab = Biquad::new_lowpass(SR as f64, 4200.0, 0.9);
    let mut cab2 = Biquad::new_lowpass(SR as f64, 5600.0, 0.6);
    let mut thump = Biquad::new_bandpass(SR as f64, 120.0, 1.2);
    for s in x.iter_mut() {
        let v = (low.process(*s) * gain).tanh();
        let v = cab2.process(cab.process(v));
        *s = v + 0.35 * thump.process(v);
    }
}

/// The electric, through an amp.
fn electric(midi: f32, rng: &mut Rng) -> Vec<f32> {
    let mut out = pluck(midi, 1.8, 0.13, 4.0, rng);
    set_peak(&mut out, 1.0);
    amp(&mut out, 4.0);
    set_peak(&mut out, 0.55);
    out
}

/// A power chord, on the electric: the note and the fifth over it.
fn power(midi: f32, rng: &mut Rng) -> Vec<f32> {
    let mut out = Vec::new();
    for (k, up) in [0.0, 7.0, 12.0].iter().enumerate() {
        mix(&mut out, &pluck(midi + up, 1.4, 0.13, 3.0, rng), 0.007 * k as f32, 1.0);
    }
    set_peak(&mut out, 1.0);
    amp(&mut out, 6.0);
    set_peak(&mut out, 0.6);
    out
}

// ----------------------------------------------------------------------------- the beat

/// Beats a minute in the De Facto.
pub const TEMPO: f32 = 124.0;
/// Bars in one go round of the beat.
pub const BARS: usize = 8;

fn kick() -> Vec<f32> {
    let n = samples(0.45);
    let mut turn = 0.0;
    (0..n)
        .map(|i| {
            let t = i as f32 / SR;
            turn += TAU * (46.0 + 95.0 * (-t / 0.035).exp()) / SR;
            turn.sin() * (-t / 0.16).exp() * (t / 0.001).min(1.0) * (1.0 - i as f32 / n as f32)
        })
        .collect()
}

/// Hands: three or four claps that are nearly at once. Hands are moving air, so it's noise.
fn clap(rng: &mut Rng) -> Vec<f32> {
    let mut band = Biquad::new_bandpass(SR as f64, 1250.0, 1.4);
    let n = samples(0.18);
    let starts = [0.0, 0.009, 0.017, 0.028];
    let mut out: Vec<f32> = (0..n)
        .map(|i| {
            let t = i as f32 / SR;
            let env: f32 = starts.iter().map(|&s| if t >= s { (-(t - s) / if s == 0.028 { 0.05 } else { 0.006 }).exp() } else { 0.0 }).sum();
            band.process(rng.noise()) * env
        })
        .collect();
    set_peak(&mut out, 0.5);
    out
}

/// A hi-hat: two plates of metal, closed or let ring.
fn hat(open: bool, rng: &mut Rng) -> Vec<f32> {
    let mut tip = Vec::new();
    contact(&mut tip, 0.0, 0.0002, 1.0);
    let ring = if open { 0.09 } else { 0.02 };
    let metal: Vec<_> = [3150.0, 4410.0, 5870.0, 7120.0, 8630.0, 10200.0].iter().map(|f| (f * rng.range(0.99, 1.01), ring, 1.0)).collect();
    let mut out = drive(&metal, &tip, if open { 0.3 } else { 0.08 });
    set_peak(&mut out, if open { 0.16 } else { 0.11 });
    out
}

/// A fat synthesizer bass: two saws a little apart, with a filter that shuts as the note goes.
fn synth_bass(midi: f32, long: f32) -> Vec<f32> {
    let f = hz(midi);
    let n = samples(long);
    let mut lp = Biquad::new_lowpass(SR as f64, 600.0, 1.1);
    let (mut a, mut b) = (0.0f32, 0.37f32);
    (0..n)
        .map(|i| {
            let t = i as f32 / SR;
            a = (a + f / SR).fract();
            b = (b + f * 1.006 / SR).fract();
            let saw = (2.0 * a - 1.0) + (2.0 * b - 1.0);
            lp.lowpass(SR as f64, (180.0 + 900.0 * (-t / 0.06).exp()) as f64, 1.1);
            let env = (t / 0.004).min(1.0) * (1.0 - i as f32 / n as f32).min(1.0) * ((n - i) as f32 / samples(0.01) as f32).min(1.0);
            lp.process(saw) * env
        })
        .collect()
}

/// A chord stab: a handful of saws, short, with the filter open at the start.
fn stab(notes: &[f32], long: f32) -> Vec<f32> {
    let n = samples(long);
    let mut lp = Biquad::new_lowpass(SR as f64, 2500.0, 0.8);
    let mut phases: Vec<f32> = notes.iter().map(|_| 0.0).collect();
    let mut out: Vec<f32> = (0..n)
        .map(|i| {
            let t = i as f32 / SR;
            let mut v = 0.0;
            for (p, m) in phases.iter_mut().zip(notes) {
                *p = (*p + hz(*m) / SR).fract();
                v += 2.0 * *p - 1.0;
            }
            lp.lowpass(SR as f64, (500.0 + 3000.0 * (-t / 0.05).exp()) as f64, 0.8);
            lp.process(v) * (t / 0.003).min(1.0) * ((n - i) as f32 / samples(0.02) as f32).min(1.0)
        })
        .collect();
    set_peak(&mut out, 0.3);
    out
}

/// The De Facto's beat, round and round: four on the floor, our own chords and our own bass.
/// `outside` is how it sounds from the street, through the wall: the bass and the kick.
pub fn beat(outside: bool, rng: &mut Rng) -> Vec<f32> {
    let step = 15.0 / TEMPO; // a sixteenth
    let bar = 16.0 * step;
    let length = samples(BARS as f32 * bar);
    let low = kick();
    // A minor, F, C, G: the roots, and the chords over them.
    let roots = [33.0, 29.0, 36.0, 31.0];
    let chords = [[57.0, 60.0, 64.0], [57.0, 60.0, 65.0], [55.0, 60.0, 64.0], [55.0, 59.0, 62.0]];
    let mut out = Vec::new();
    for b in 0..BARS {
        let start = b as f32 * bar;
        let r = roots[b % 4];
        for i in 0..16 {
            let at = start + i as f32 * step;
            if i % 4 == 0 {
                mix(&mut out, &low, at, 0.95);
            }
            if i % 8 == 4 {
                mix(&mut out, &clap(rng), at, 0.8);
            }
            if i % 4 == 2 {
                mix(&mut out, &hat(true, rng), at, 1.0);
            } else if i % 2 == 1 {
                mix(&mut out, &hat(false, rng), at, rng.range(0.5, 0.9));
            }
            // The bass sits between the kicks, and jumps up an octave at the end of the bar.
            if i % 4 == 2 || i == 15 {
                let up = if i == 15 { 12.0 } else { 0.0 };
                mix(&mut out, &synth_bass(r + 12.0 + up, step * 1.6), at, 0.4);
            }
        }
        // The stabs, in a pattern that moves on the second half.
        let hits: &[f32] = if b < 4 { &[3.0, 6.0, 11.0] } else { &[0.0, 3.0, 6.0, 10.0, 14.0] };
        for &h in hits {
            mix(&mut out, &stab(&chords[b % 4], step * 1.4), start + h * step, 1.0);
        }
        // A piano, high, on the last four bars: a little tune of our own.
        if b >= 4 {
            let tune: [(f32, i32); 4] = match b % 4 {
                0 => [(0.0, 76), (3.0, 79), (6.0, 81), (10.0, 79)],
                1 => [(0.0, 77), (3.0, 76), (6.0, 72), (10.0, 74)],
                2 => [(0.0, 76), (3.0, 79), (6.0, 84), (10.0, 83)],
                _ => [(0.0, 79), (3.0, 77), (6.0, 74), (12.0, 71)],
            };
            for (h, m) in tune {
                mix(&mut out, &piano(m, 0.5, step * 2.5, rng), start + h * step, 0.22);
            }
        }
    }
    // Whatever's still ringing at the end rings over the start.
    let tail = out.split_off(length.min(out.len()));
    out.resize(length, 0.0);
    for (i, s) in tail.iter().enumerate() {
        out[i % length] += s;
    }
    if outside {
        // Through a wall: only the low end gets out. Run it round twice so it starts settled.
        let mut wall = Biquad::new_lowpass(SR as f64, 220.0, 0.7);
        let mut wall2 = Biquad::new_lowpass(SR as f64, 300.0, 0.6);
        for s in out.iter() {
            wall2.process(wall.process(*s));
        }
        out.iter_mut().for_each(|s| *s = wall2.process(wall.process(*s)));
    }
    set_peak(&mut out, if outside { 0.7 } else { 0.8 });
    out
}

/// "gtr<midi>" the acoustic, "egtr<midi>" the electric, "pwr<midi>" a power chord.
pub fn fx(name: &str, rng: &mut Rng) -> Option<Vec<f32>> {
    let note = |prefix: &str| name.strip_prefix(prefix).and_then(|n| n.parse::<i32>().ok()).filter(|n| (28..=88).contains(n)).map(|n| n as f32);
    if let Some(m) = note("egtr") {
        return Some(electric(m, rng));
    }
    if let Some(m) = note("gtr") {
        return Some(acoustic(m, rng));
    }
    if let Some(m) = note("pwr") {
        return Some(power(m, rng));
    }
    None
}

/// The loops, which go round and so aren't trimmed.
pub fn looped(name: &str, rng: &mut Rng) -> Option<Vec<f32>> {
    match name {
        "defacto" => Some(beat(false, rng)),
        "defacto_out" => Some(beat(true, rng)),
        _ => None,
    }
}

/// (name, what it is), for the sound bench.
pub const FX: [(&str, &str); 5] = [
    ("gtr52", "An acoustic guitar"),
    ("egtr52", "An electric guitar, through an amp"),
    ("pwr40", "A power chord"),
    ("defacto", "The De Facto's beat"),
    ("defacto_out", "The De Facto's beat, from the street"),
];
