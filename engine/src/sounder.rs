//! The morning news sounder: two bars of music, built by the player out of steel, lockers and
//! reeds, and played to the whole school.

use medbox_core::dsp::Biquad;

use crate::body::{cough, Throat};
use crate::material::{decay, drive, find, BAR};
use crate::school::{bell, door};
use crate::scuffle::crash;
use crate::street::buzz_train;
use crate::synth::{center, contact, mix, set_peak, trim, Rng};
use crate::SR;

pub const STEPS: usize = 32;
/// Notes in a tune, a quarter note each.
pub const NOTES: usize = 8;
/// Beats, a sixteenth note to a letter: K kick, S a locker slamming, h a small steel tick,
/// A an anvil.
pub const BEATS: [(&str, &str); 6] = [
    ("None", "................................"),
    ("Slow and heavy", "K.......S.......K..K....S......."),
    ("Boom bap", "K.h.S.h.hKK.S.h.K.h.S.h.hKK.S.hh"),
    ("Assembly line", "K..A..K.A..K..A.K..A..K.A..K..AA"),
    ("Fire drill", "KhhhShhhKhhhShhhKhhhShhhKhShSSSS"),
    ("Marching to detention", "K...K...K.S.K...K...K...K.S.SSS."),
];
pub const BASSES: [&str; 4] = ["None", "Struck pipe", "Generator", "Buzz saw"];
pub const LEADS: [&str; 4] = ["Steel bar", "School bell", "Brass", "Organ pipes"];
pub const ENDINGS: [&str; 4] = ["Just stop", "The class bell", "A door slams", "Somebody drops a tray"];

pub struct Song {
    pub beat: usize,
    pub bass: usize,
    pub lead: usize,
    /// Steps up a minor scale, or below zero for a rest.
    pub notes: Vec<i32>,
    pub bpm: f32,
    pub ending: usize,
    pub cough: bool,
}

fn hz(step: i32) -> f32 {
    const MINOR: [i32; 7] = [0, 2, 3, 5, 7, 8, 10];
    let semis = MINOR[step.rem_euclid(7) as usize] + 12 * step.div_euclid(7);
    220.0 * 2f32.powf(semis as f32 / 12.0)
}

fn struck(modes: &[(f32, f32, f32)], touch: f32, level: f32, seconds: f32) -> Vec<f32> {
    let mut force = Vec::new();
    contact(&mut force, 0.0, touch, 1.0);
    let mut x = drive(modes, &force, seconds);
    set_peak(&mut x, level);
    trim(&mut x);
    x
}

/// A held note: a buzzing reed at the bottom of a pipe with these resonances.
fn held(f: f32, seconds: f32, touch: f32, pipe: &[(f32, f32, f32)], level: f32) -> Vec<f32> {
    let force = buzz_train(f, seconds, touch, |u| (u * 12.0).min(1.0) * ((1.0 - u) * 5.0).min(1.0));
    let mut x = drive(pipe, &force, seconds + 0.1);
    set_peak(&mut x, level);
    trim(&mut x);
    x
}

fn lead(kind: usize, f: f32, seconds: f32) -> Vec<f32> {
    match kind {
        0 => {
            let modes: Vec<_> = BAR[..4].iter().enumerate().map(|(i, r)| (2.0 * f * r, 0.35 / (1.0 + 2.0 * i as f32), 1.0 / (1.0 + i as f32))).collect();
            struck(&modes, 0.0005, 0.5, 1.2)
        }
        1 => {
            let modes: Vec<_> = [1.0, 1.006, 2.0, 2.4, 3.0, 4.2].iter().map(|r| (2.0 * f * r, decay(2.0 * f * r, 0.0006, 0.6), 1.0 / r)).collect();
            struck(&modes, 0.0004, 0.45, 2.0)
        }
        2 => held(f, seconds * 0.9, 0.0009, &[(f, 0.006, 0.6), (620.0, 0.003, 1.0), (1180.0, 0.002, 0.9), (2350.0, 0.0012, 0.5)], 0.4),
        _ => held(f, seconds, 0.0024, &[(f, 0.05, 1.0), (2.0 * f, 0.04, 0.7), (3.0 * f, 0.03, 0.35), (4.0 * f, 0.03, 0.3)], 0.35),
    }
}

fn bass(kind: usize, f: f32, seconds: f32) -> Vec<f32> {
    match kind {
        1 => {
            let modes: Vec<_> = BAR[..5].iter().enumerate().map(|(i, r)| (f * r, 0.3 / (1.0 + i as f32), 1.0 / (1.0 + i as f32))).collect();
            struck(&modes, 0.003, 0.6, 1.0)
        }
        2 => held(f, seconds, 0.006, &[(f, 0.04, 1.0), (2.0 * f, 0.03, 0.6), (240.0, 0.01, 0.3)], 0.5),
        _ => held(f, seconds, 0.0008, &[(2.0 * f, 0.01, 1.0), (430.0, 0.004, 0.9), (1050.0, 0.002, 0.6)], 0.42),
    }
}

/// Make it. `pa` plays it through the speakers in the school's ceiling.
pub fn sounder(s: &Song, pa: bool, rng: &mut Rng) -> Vec<f32> {
    let step = 15.0 / s.bpm.clamp(60.0, 180.0);
    let quarter = 4.0 * step;
    let mut out = Vec::new();

    let kick = struck(&[(51.0, 0.11, 1.0), (78.0, 0.07, 0.8), (160.0, 0.02, 0.5), (900.0, 0.003, 0.3)], 0.003, 0.8, 0.6);
    let tick = struck(&[(5200.0, 0.012, 1.0), (7350.0, 0.01, 0.8), (3100.0, 0.008, 0.4)], 0.0003, 0.16, 0.1);
    let anvil = struck(&[(640.0, 0.2, 0.7), (1764.0, 0.16, 1.0), (3458.0, 0.1, 0.7), (5710.0, 0.05, 0.4)], 0.0003, 0.4, 0.8);
    let beat = BEATS[s.beat.min(BEATS.len() - 1)].1;
    for (i, c) in beat.bytes().enumerate() {
        let at = i as f32 * step;
        match c {
            b'K' => mix(&mut out, &kick, at, 1.0),
            b'h' => mix(&mut out, &tick, at, rng.range(0.7, 1.0)),
            b'A' => mix(&mut out, &anvil, at, rng.range(0.8, 1.0)),
            b'S' => {
                let mut slam = Vec::new();
                contact(&mut slam, 0.0, 0.0008, 1.0);
                contact(&mut slam, 0.013, 0.0007, 0.4);
                let mut x = find("locker").expect("a locker").ring(&slam, rng);
                x.truncate((0.28 * SR) as usize);
                trim(&mut x);
                set_peak(&mut x, 0.5);
                mix(&mut out, &x, at, 1.0);
            }
            _ => {}
        }
    }

    let notes: Vec<i32> = s.notes.iter().copied().take(NOTES).collect();
    for (i, &n) in notes.iter().enumerate().filter(|(_, n)| **n >= 0) {
        // A note rings through the rests after it.
        let rests = notes[i + 1..].iter().take_while(|n| **n < 0).count();
        mix(&mut out, &lead(s.lead, hz(n.min(14)), quarter * (1 + rests) as f32), i as f32 * quarter, 0.8);
    }
    if s.bass > 0 {
        // Under each half bar, the note the tune is on, two octaves down.
        let mut root = 0;
        for half in 0..4 {
            root = notes.get(2 * half).copied().filter(|n| *n >= 0).unwrap_or(root);
            let f = hz(root % 7) / 4.0;
            for k in 0..2 {
                mix(&mut out, &bass(s.bass, f, quarter * 0.92), (2 * half + k) as f32 * quarter, 0.8);
            }
        }
    }

    let end = STEPS as f32 * step;
    match s.ending {
        1 => mix(&mut out, &bell(0.5, rng), end, 0.7),
        2 => mix(&mut out, &door(rng), (end - 0.45).max(0.0), 1.0),
        3 => mix(&mut out, &crash(rng), end, 0.8),
        _ => {}
    }
    if s.cough {
        mix(&mut out, &cough(Throat::default(), 0.3, false, rng), end - 1.5 * quarter, 0.45);
    }
    if out.is_empty() {
        out.resize(SR as usize / 10, 0.0);
    }
    center(&mut out);
    if pa {
        // A tin cone in a ceiling tile, turned up too far.
        let mut f = [Biquad::new_highpass(SR as f64, 380.0, 0.8), Biquad::new_bandpass(SR as f64, 1500.0, 0.7), Biquad::new_lowpass(SR as f64, 4200.0, 0.8)];
        set_peak(&mut out, 1.0);
        for x in out.iter_mut() {
            let y = f[0].process(*x);
            let y = (y + f[1].process(y)) * 1.4;
            *x = f[2].process(y / (1.0 + y.abs() * 0.5));
        }
    }
    set_peak(&mut out, 0.85);
    trim(&mut out);
    out
}
