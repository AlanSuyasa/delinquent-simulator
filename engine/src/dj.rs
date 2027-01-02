//! The decks (the user, 2027-01-01: "a dj minigame... a made drum beat and the real AHH sample").
//!
//! The famous "ahh" on scratch records is off a 1982 record, and it isn't public domain, so this
//! "ahh" is our own: a shouted vowel made from a voice's pulses through the formants of "ah",
//! band-limited like it came off vinyl. The beat is our own boom bap. A scratch is the record
//! moving under the needle: the sample played at a speed that changes, forwards and back, with
//! the crossfader letting it through or not.

use std::f32::consts::TAU;

use medbox_core::dsp::Biquad;

use crate::material::drive;
use crate::synth::{contact, mix, samples, set_peak, Rng};
use crate::SR;

/// Beats a minute on the decks.
pub const TEMPO: f32 = 92.0;
/// Bars in one go round of the beat.
pub const BARS: usize = 2;
/// How long the "ahh" is.
pub const AHH: f32 = 0.95;

/// Our own "ahh": a shout, a voice's pulses through the formants of "ah".
pub fn ahh(rng: &mut Rng) -> Vec<f32> {
    let n = samples(AHH);
    // (frequency, bandwidth, gain) of a shouted "ah"
    let formants = [(780.0, 90.0, 1.0), (1220.0, 110.0, 0.72), (2600.0, 160.0, 0.36), (3400.0, 220.0, 0.2), (4300.0, 300.0, 0.1)];
    let mut bands: Vec<(Biquad, f32)> = formants.iter().map(|&(f, bw, g)| (Biquad::new_bandpass(SR as f64, f as f64, (f / bw) as f64), g)).collect();
    let mut breath = Biquad::new_bandpass(SR as f64, 2400.0, 0.8);
    let (wobble, drift) = (rng.range(5.2, 6.0), rng.range(-0.01, 0.01));
    let mut phase = 0.0f32;
    let mut out: Vec<f32> = (0..n)
        .map(|i| {
            let t = i as f32 / SR;
            // Up into it, then down as the breath runs out.
            let rise = (t / 0.09).min(1.0);
            let pitch = (175.0 + 45.0 * rise - 60.0 * (t / AHH).powi(2)) * (1.0 + drift + 0.018 * (TAU * wobble * t).sin() * (t / 0.25).min(1.0));
            phase = (phase + pitch / SR).fract();
            // The voice: harmonics falling off like a shout, up to 5 kHz.
            let top = (5000.0 / pitch) as usize;
            let mut voiced = 0.0;
            for k in 1..=top {
                voiced += (TAU * k as f32 * phase).sin() / k as f32;
            }
            let pulse = (1.0 - phase).powi(6);
            let air = breath.process(rng.noise()) * (0.35 * (-t / 0.05).exp() + 0.06 + 0.1 * pulse);
            let mut v = 0.0;
            for (b, g) in bands.iter_mut() {
                v += b.process(voiced * 0.25) * *g;
            }
            let voice_in = (t / 0.035).min(1.0);
            let env = (t / 0.012).min(1.0) * (1.0 - ((t - (AHH - 0.32)) / 0.32).clamp(0.0, 1.0)).powf(1.5);
            (v * voice_in + air) * env
        })
        .collect();
    // Off a record: the low end and the top rolled off.
    let (mut hp, mut lp) = (Biquad::new_highpass(SR as f64, 110.0, 0.7), Biquad::new_lowpass(SR as f64, 7500.0, 0.7));
    out.iter_mut().for_each(|s| *s = lp.process(hp.process(*s)));
    set_peak(&mut out, 0.85);
    out
}

fn kick() -> Vec<f32> {
    let n = samples(0.42);
    let mut turn = 0.0;
    (0..n)
        .map(|i| {
            let t = i as f32 / SR;
            turn += TAU * (52.0 + 110.0 * (-t / 0.028).exp()) / SR;
            let knock = (TAU * 1800.0 * t).sin() * (-t / 0.003).exp() * 0.25;
            (turn.sin() * (-t / 0.2).exp() + knock) * (t / 0.001).min(1.0) * (1.0 - i as f32 / n as f32)
        })
        .collect()
}

/// The snare: the drum's head ringing, and the wires under it.
fn snare(rng: &mut Rng) -> Vec<f32> {
    let mut tip = Vec::new();
    contact(&mut tip, 0.0, 0.0006, 1.0);
    let head = [(190.0 * rng.range(0.98, 1.02), 0.07, 1.0), (330.0, 0.05, 0.6), (510.0, 0.03, 0.3)];
    let mut body = drive(&head, &tip, 0.25);
    set_peak(&mut body, 0.6);
    let mut wires = Biquad::new_bandpass(SR as f64, 3800.0, 0.7);
    let n = samples(0.2);
    let mut out: Vec<f32> = (0..n).map(|i| wires.process(rng.noise()) * (-(i as f32 / SR) / 0.07).exp() * 0.55).collect();
    for (o, b) in out.iter_mut().zip(&body) {
        *o += b;
    }
    set_peak(&mut out, 0.7);
    out
}

fn hat(open: bool, rng: &mut Rng) -> Vec<f32> {
    let mut tip = Vec::new();
    contact(&mut tip, 0.0, 0.0002, 1.0);
    let ring = if open { 0.08 } else { 0.015 };
    let metal: Vec<_> = [3300.0, 4550.0, 6020.0, 7400.0, 8900.0, 10400.0].iter().map(|f| (f * rng.range(0.99, 1.01), ring, 1.0)).collect();
    let mut out = drive(&metal, &tip, if open { 0.28 } else { 0.07 });
    set_peak(&mut out, if open { 0.13 } else { 0.09 });
    out
}

/// A round sub bass note.
fn bass(hz: f32, long: f32) -> Vec<f32> {
    let n = samples(long);
    let mut p = 0.0f32;
    (0..n)
        .map(|i| {
            let t = i as f32 / SR;
            p = (p + hz / SR).fract();
            let s = (TAU * p).sin() + 0.2 * (2.0 * TAU * p).sin();
            s * (t / 0.005).min(1.0) * ((n - i) as f32 / samples(0.03) as f32).min(1.0) * 0.5
        })
        .collect()
}

/// Two bars of boom bap, swung, round and round.
pub fn beat(rng: &mut Rng) -> Vec<f32> {
    let step = 15.0 / TEMPO;
    let swing = step * 0.16;
    let bar = 16.0 * step;
    let length = samples(BARS as f32 * bar);
    let low = kick();
    let kicks: [&[usize]; 2] = [&[0, 7, 10], &[0, 3, 7, 10, 11]];
    let mut out = Vec::new();
    for b in 0..BARS {
        let start = b as f32 * bar;
        for i in 0..16 {
            let at = start + i as f32 * step + if i % 2 == 1 { swing } else { 0.0 };
            if kicks[b].contains(&i) {
                mix(&mut out, &low, at, 0.95);
            }
            if i % 8 == 4 {
                mix(&mut out, &snare(rng), at, 0.85);
            }
            if b == 1 && i == 14 {
                mix(&mut out, &hat(true, rng), at, 1.0);
            } else if i % 2 == 0 {
                mix(&mut out, &hat(false, rng), at, if i % 4 == 0 { 0.9 } else { 0.7 });
            } else if rng.chance(0.3) {
                mix(&mut out, &hat(false, rng), at, 0.4);
            }
        }
        // D, then down to B flat and up to C
        let notes: &[(usize, f32, f32)] = if b == 0 { &[(0, 73.42, 5.0), (10, 73.42, 3.0)] } else { &[(0, 58.27, 5.0), (7, 58.27, 3.0), (10, 65.41, 4.0)] };
        for &(i, hz, long) in notes {
            mix(&mut out, &bass(hz, step * long), start + i as f32 * step, 0.55);
        }
    }
    let tail = out.split_off(length.min(out.len()));
    out.resize(length, 0.0);
    for (i, s) in tail.iter().enumerate() {
        out[i % length] += s;
    }
    set_peak(&mut out, 0.8);
    out
}

/// The record under the needle. `start` is where the needle is, in seconds of the sample;
/// `moves` are (seconds, speed at the start, speed at the end), 1 being as recorded and
/// less than 0 backwards; `open` are the times the crossfader lets it through (all of it, if
/// empty). Moving vinyl hisses a little under the needle.
pub fn scratch(src: &[f32], start: f32, moves: &[(f32, f32, f32)], open: &[(f32, f32)], rng: &mut Rng) -> Vec<f32> {
    let long: f32 = moves.iter().map(|m| m.0).sum();
    let n = samples(long + 0.01);
    let mut pos = start * SR;
    let mut out = Vec::with_capacity(n);
    let mut hiss = Biquad::new_bandpass(SR as f64, 5000.0, 0.6);
    let ramp = 0.002;
    let (mut m, mut into) = (0usize, 0.0f32);
    for i in 0..n {
        let t = i as f32 / SR;
        while m < moves.len() && into > moves[m].0 {
            into -= moves[m].0;
            m += 1;
        }
        let speed = match moves.get(m) {
            Some(&(long, a, b)) => a + (b - a) * (into / long.max(1e-6)),
            None => 0.0,
        };
        into += 1.0 / SR;
        let j = pos.floor();
        let f = pos - j;
        let at = |k: f32| if k >= 0.0 && (k as usize) < src.len() { src[k as usize] } else { 0.0 };
        let s = at(j) + (at(j + 1.0) - at(j)) * f;
        pos += speed;
        let gate = if open.is_empty() {
            1.0
        } else {
            open.iter().map(|&(a, b)| ((t - a) / ramp).clamp(0.0, 1.0) * ((b - t) / ramp).clamp(0.0, 1.0)).fold(0.0f32, f32::max)
        };
        let scrape = hiss.process(rng.noise()) * 0.02 * speed.abs().min(3.0);
        out.push((s + scrape) * gate * ((n - i) as f32 / samples(0.004) as f32).min(1.0));
    }
    out
}

pub fn fx(name: &str, rng: &mut Rng) -> Option<Vec<f32>> {
    match name {
        "dj_ahh" => Some(ahh(rng)),
        _ => None,
    }
}

pub fn looped(name: &str, rng: &mut Rng) -> Option<Vec<f32>> {
    match name {
        "dj_beat" => Some(beat(rng)),
        _ => None,
    }
}

/// (name, what it is), for the sound bench.
pub const FX: [(&str, &str); 2] = [("dj_ahh", "The ahh on the decks, our own"), ("dj_beat", "The beat on the decks")];
