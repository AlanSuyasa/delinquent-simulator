//! Dr. McMillan's room: an upright piano, a walking bass and a ride cymbal, all of them struck or
//! plucked and left to ring. And from the closet in the TVI's office, a reading machine's motor
//! and the pins of a machine that turned print into something you could feel.

use std::f32::consts::PI;

use crate::material::drive;
use crate::street::buzz_train;
use crate::synth::{contact, mix, samples, set_peak, Rng};

fn hz(midi: i32) -> f32 {
    440.0 * 2f32.powf((midi - 69) as f32 / 12.0)
}

/// Let go of a note: the damper comes down on it at `at` seconds.
fn damp(x: &mut Vec<f32>, at: f32) {
    let (from, over) = (samples(at), samples(0.09));
    x.truncate(from + over);
    for (i, s) in x.iter_mut().skip(from).enumerate() {
        *s *= (1.0 - i as f32 / over as f32).powi(2);
    }
}

/// One note on an old upright: a felt hammer, two strings that don't quite agree, and the knock
/// of the key against the wood.
pub fn piano(midi: i32, strength: f32, long: f32, rng: &mut Rng) -> Vec<f32> {
    let f0 = hz(midi);
    let up = (midi - 60) as f32;
    let stiff = 0.0004 * 2f32.powf(up / 14.0);
    let mut modes = Vec::new();
    for n in 1..=20 {
        let k = n as f32;
        let f = k * f0 * (1.0 + stiff * k * k).sqrt();
        if f > 9000.0 {
            break;
        }
        let ring = 1.5 * 2f32.powf(-up / 22.0) / (1.0 + 0.3 * (k - 1.0));
        let struck = (PI * k * 0.12).sin().abs() + 0.04;
        for cents in [-0.9, 1.1] {
            modes.push((f * 2f32.powf(cents / 1200.0), ring, struck * rng.range(0.85, 1.0)));
        }
    }
    let mut hammer = Vec::new();
    // Hit harder, the felt is stiffer and the note is brighter.
    contact(&mut hammer, 0.0, 0.0026 * 2f32.powf(-up / 30.0) * (1.35 - 0.6 * strength), 1.0);
    let mut out = drive(&modes, &hammer, long + 0.1);
    set_peak(&mut out, 0.35 + 0.35 * strength);
    let mut knock = drive(&[(98.0, 0.03, 1.0), (187.0, 0.02, 0.8), (352.0, 0.012, 0.5)], &hammer, 0.25);
    set_peak(&mut knock, 0.05 + 0.06 * strength);
    mix(&mut out, &knock, 0.0, 1.0);
    damp(&mut out, long);
    out
}

/// One note on an upright bass, pulled with the side of a finger.
fn bass(midi: i32, long: f32, rng: &mut Rng) -> Vec<f32> {
    let f0 = hz(midi) * rng.range(0.998, 1.002);
    let modes: Vec<_> = (1..=12)
        .map(|n| {
            let k = n as f32;
            (k * f0, 0.75 / (1.0 + 0.55 * (k - 1.0)), (PI * k * 0.23).sin().abs() / k.powf(0.7))
        })
        .collect();
    let mut finger = Vec::new();
    contact(&mut finger, 0.0, 0.005, 1.0);
    let mut out = drive(&modes, &finger, long + 0.1);
    set_peak(&mut out, 0.6 * rng.range(0.88, 1.0));
    damp(&mut out, long);
    out
}

/// The tip of a stick on a ride cymbal.
fn ride(loud: f32, rng: &mut Rng) -> Vec<f32> {
    let bronze: Vec<_> = [1130.0, 1720.0, 2390.0, 3060.0, 3510.0, 4280.0, 5190.0, 6240.0, 7420.0]
        .iter()
        .enumerate()
        .map(|(k, f)| (*f, 0.2 - 0.014 * k as f32, rng.range(0.6, 1.0)))
        .collect();
    let mut tip = Vec::new();
    contact(&mut tip, 0.0, 0.00022, 1.0);
    let mut out = drive(&bronze, &tip, 0.9);
    set_peak(&mut out, 0.16 * loud);
    out
}

/// Two cymbals shut by a foot.
fn hat(rng: &mut Rng) -> Vec<f32> {
    let mut shut = Vec::new();
    contact(&mut shut, 0.0, 0.0003, 1.0);
    contact(&mut shut, 0.004, 0.0004, 0.6);
    let pair: Vec<_> = [890.0, 2650.0, 4100.0, 5900.0, 7700.0].iter().map(|f| (f * rng.range(0.98, 1.02), 0.012, 1.0)).collect();
    let mut out = drive(&pair, &shut, 0.12);
    set_peak(&mut out, 0.15);
    out
}

/// Beats a minute of the combo.
const TEMPO: f32 = 138.0;
/// Twelve bars of blues in F: what the bass walks, and what the piano's left hand holds.
const BLUES: [([i32; 4], [i32; 3]); 12] = [
    ([41, 45, 48, 45], [51, 57, 62]),
    ([46, 50, 53, 47], [50, 56, 60]),
    ([48, 45, 43, 42], [51, 57, 62]),
    ([41, 51, 48, 47], [51, 57, 60]),
    ([46, 44, 41, 45], [50, 56, 60]),
    ([47, 50, 53, 47], [50, 56, 59]),
    ([48, 45, 41, 40], [51, 57, 62]),
    ([38, 42, 45, 44], [54, 60, 64]),
    ([43, 45, 46, 47], [53, 58, 62]),
    ([48, 46, 43, 40], [52, 58, 62]),
    ([41, 45, 38, 42], [51, 57, 62]),
    ([43, 46, 48, 40], [52, 58, 62]),
];

/// The band, twice through the blues and back round to its own beginning, to be looped.
pub fn combo(rng: &mut Rng) -> Vec<f32> {
    let beat = 60.0 / TEMPO;
    let length = samples(2.0 * 48.0 * beat);
    let mut out = Vec::new();
    for bar in 0..24 {
        let (walk, chord) = BLUES[bar % 12];
        let start = bar as f32 * 4.0 * beat;
        for (k, note) in walk.iter().enumerate() {
            let at = start + k as f32 * beat;
            mix(&mut out, &bass(*note, beat * 0.92, rng), at + rng.range(0.0, 0.008), 1.0);
            mix(&mut out, &ride(if k % 2 == 1 { 1.0 } else { 0.8 }, rng), at, 1.0);
            if k % 2 == 1 {
                mix(&mut out, &hat(rng), at, 1.0);
                mix(&mut out, &ride(0.6, rng), at + 0.655 * beat, 1.0);
            }
        }
        // The left hand answers in a different place each bar, and now and then sits one out.
        let stabs: &[(f32, f32)] = match (rng.range(0.0, 5.0)) as usize {
            0 => &[(0.0, 0.5), (1.655, 0.25)],
            1 => &[(1.655, 0.3), (3.0, 0.3)],
            2 => &[(0.655, 0.3), (2.655, 0.9)],
            3 => &[(3.655, 0.6)],
            _ => &[(1.0, 0.25), (2.655, 0.3)],
        };
        for &(when, long) in stabs {
            for (k, note) in chord.iter().enumerate() {
                let at = start + when * beat + 0.006 * k as f32;
                mix(&mut out, &piano(*note, rng.range(0.25, 0.5), long, rng), at, 0.42);
            }
        }
    }
    // Whatever is still ringing at the end rings over the start.
    let tail = out.split_off(length.min(out.len()));
    out.resize(length, 0.0);
    for (i, s) in tail.iter().enumerate() {
        out[i % length] += s;
    }
    set_peak(&mut out, 0.8);
    out
}

/// A row of little steel pins buzzing against your fingertip, 0 at the bottom.
fn pin(row: usize) -> Vec<f32> {
    let f = [330.0, 440.0, 587.0, 784.0, 1047.0][row.min(4)];
    let force = buzz_train(f, 0.1, 0.0006, |u| (u * 10.0).min(1.0) * ((1.0 - u) * 6.0).min(1.0));
    let mut out = drive(&[(f, 0.006, 1.0), (f * 2.0, 0.003, 0.5), (2600.0, 0.001, 0.3)], &force, 0.13);
    set_peak(&mut out, 0.4);
    out
}

/// A reading machine's camera being hauled across a page by a stepper motor, and back.
fn scan(rng: &mut Rng) -> Vec<f32> {
    let mut steps = Vec::new();
    let mut t = 0.0;
    while t < 1.9 {
        let fast = if t < 1.2 { 92.0 } else { 178.0 };
        if !(1.2..1.32).contains(&t) {
            contact(&mut steps, t, 0.0009, rng.range(0.8, 1.0));
        }
        t += 1.0 / fast;
    }
    let mut out = drive(&[(185.0, 0.006, 0.9), (410.0, 0.005, 1.0), (930.0, 0.003, 0.8), (2150.0, 0.002, 0.4)], &steps, 2.0);
    set_peak(&mut out, 0.4);
    let mut stop = Vec::new();
    contact(&mut stop, 0.0, 0.0015, 1.0);
    contact(&mut stop, 0.7, 0.0015, 0.9);
    let mut clunk = drive(&[(122.0, 0.05, 1.0), (276.0, 0.03, 0.8), (815.0, 0.02, 0.4)], &stop, 1.1);
    set_peak(&mut clunk, 0.55);
    mix(&mut out, &clunk, 1.22, 1.0);
    out
}

/// "key60" and the rest of the piano by MIDI number, "pin0" to "pin4", and "scan".
pub fn fx(name: &str, rng: &mut Rng) -> Option<Vec<f32>> {
    if let Some(n) = name.strip_prefix("key") {
        let midi = n.parse().ok().filter(|n| (24..=100).contains(n))?;
        let strength = rng.range(0.55, 0.75);
        return Some(piano(midi, strength, 1.3, rng));
    }
    if let Some(n) = name.strip_prefix("pin") {
        return n.parse().ok().filter(|n| *n < 5).map(pin);
    }
    (name == "scan").then(|| scan(rng))
}
