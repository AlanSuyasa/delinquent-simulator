//! The weekend: steak, the bong going round the table, Guitar Center, and being sick.
//! Frying is thousands of tiny drops bursting on a pan, so that is how it's made. And two beats of
//! our own, one from each coast, to play down the phone to the state.

use std::f32::consts::{PI, TAU};

use crate::material::drive;
use crate::music::piano;
use crate::street::buzz_train;
use crate::synth::{chatter, contact, mix, samples, set_peak, Rng};
use crate::SR;

/// Drops bursting on hot iron, `rate(t)` a second. `wet` ones are duller.
fn fry(rng: &mut Rng, long: f32, wet: bool, rate: impl Fn(f32) -> f32) -> Vec<f32> {
    let ends = |t: f32| (t / 0.15).min(1.0) * ((long - t) / 0.5).clamp(0.0, 1.0);
    let force = chatter(rng, long, if wet { 0.0006 } else { 0.0002 }, rate, ends);
    let pan: &[(f32, f32, f32)] = if wet {
        &[(710.0, 0.004, 1.0), (1240.0, 0.003, 1.0), (2100.0, 0.0016, 0.7), (3300.0, 0.001, 0.4)]
    } else {
        &[(980.0, 0.006, 0.5), (2300.0, 0.0022, 1.0), (4100.0, 0.0014, 1.0), (6600.0, 0.0009, 0.8)]
    };
    let mut out = drive(pan, &force, long + 0.05);
    set_peak(&mut out, 0.5);
    out
}

/// One bubble: a small round note that rises as it closes.
fn bubble(out: &mut Vec<f32>, at: f32, hz: f32, long: f32, loud: f32) {
    let (start, n) = (samples(at), samples(long * 5.0));
    if out.len() < start + n {
        out.resize(start + n, 0.0);
    }
    let mut turn = 0.0;
    for i in 0..n {
        let t = i as f32 / SR;
        turn += TAU * hz * (1.0 + 0.5 * t / long) / SR;
        out[start + i] += loud * (t / 0.002).min(1.0) * (-t / long).exp() * turn.sin();
    }
}

fn bubbles(rng: &mut Rng, long: f32, rate: f32, low: f32, high: f32) -> Vec<f32> {
    let mut out = Vec::new();
    let mut t = 0.0;
    while t < long {
        let swell = (PI * (t / long).clamp(0.03, 0.97)).sin().sqrt();
        bubble(&mut out, t, rng.range(low, high), rng.range(0.012, 0.035), swell * rng.range(0.4, 1.0));
        t += rng.range(0.5, 1.5) / rate;
    }
    out
}

fn hit(touch: f32, modes: &[(f32, f32, f32)], level: f32, long: f32) -> Vec<f32> {
    let mut force = Vec::new();
    contact(&mut force, 0.0, touch, 1.0);
    let mut x = drive(modes, &force, long);
    set_peak(&mut x, level);
    x
}

/// A lid with a lot of steam under it.
fn lid(rng: &mut Rng) -> Vec<f32> {
    let force = chatter(rng, 1.6, 0.0005, |t| 14.0 + 16.0 * t, |t| (t / 0.3).min(1.0) * ((1.6 - t) / 0.2).min(1.0));
    let mut out = drive(&[(830.0, 0.05, 1.0), (1370.0, 0.045, 0.9), (2240.0, 0.03, 0.7), (3650.0, 0.02, 0.4)], &force, 2.0);
    set_peak(&mut out, 0.45);
    out
}

/// A smoke detector's one note.
fn beep(long: f32) -> Vec<f32> {
    let force = buzz_train(3120.0, long, 0.00012, |u| (u * 30.0).min(1.0) * ((1.0 - u) * 30.0).min(1.0));
    let mut out = drive(&[(3120.0, 0.003, 1.0), (6240.0, 0.001, 0.4)], &force, long + 0.03);
    set_peak(&mut out, 0.4);
    out
}

/// A telephone with a real bell in it, once.
fn ring() -> Vec<f32> {
    let mut force = Vec::new();
    let mut t = 0.0;
    while t < 1.1 {
        contact(&mut force, t, 0.0003, 1.0);
        t += 1.0 / 23.0;
    }
    let mut out = drive(&[(1310.0, 0.12, 1.0), (1655.0, 0.11, 0.9), (3480.0, 0.05, 0.5), (4390.0, 0.04, 0.4)], &force, 1.8);
    set_peak(&mut out, 0.4);
    out
}

/// One plucked steel string, through an amplifier if `dirt` is more than nothing.
fn string(midi: f32, long: f32, dirt: f32) -> Vec<f32> {
    let f0 = 440.0 * 2f32.powf((midi - 69.0) / 12.0);
    let modes: Vec<_> = (1..=18)
        .map(|n| n as f32)
        .filter(|k| k * f0 < 7000.0)
        .map(|k| (k * f0 * (1.0 + 0.00008 * k * k), 0.9 / (1.0 + 0.25 * (k - 1.0)), (PI * k * 0.17).sin().abs() / k.powf(0.4)))
        .collect();
    let mut x = hit(0.0007, &modes, 1.0, long + 0.06);
    if dirt > 0.0 {
        x.iter_mut().for_each(|s| *s = (*s * dirt).tanh());
    }
    let (n, fade) = (x.len(), samples(0.05));
    for (i, s) in x.iter_mut().rev().take(fade).enumerate() {
        *s *= i as f32 / fade as f32;
    }
    debug_assert!(n > fade);
    x
}

/// The same half a riff he's been playing since they opened, or all of it.
fn riff(whole: bool, rng: &mut Rng) -> Vec<f32> {
    let half: [(f32, f32); 6] = [(40.0, 0.5), (52.0, 0.25), (50.0, 0.25), (47.0, 0.5), (40.0, 0.25), (43.0, 0.75)];
    let rest: [(f32, f32); 7] = [(45.0, 0.25), (47.0, 0.25), (50.0, 0.5), (47.0, 0.25), (45.0, 0.25), (43.0, 0.5), (40.0, 1.6)];
    let mut out = Vec::new();
    let mut at = 0.0;
    for &(note, beats) in half.iter().chain(rest.iter().filter(|_| whole)) {
        let long = beats * 0.52;
        // He's nearly in time.
        let late = if whole { 0.0 } else { rng.range(0.0, 0.03) };
        for up in [0.0, 7.0] {
            mix(&mut out, &string(note + up, long, 6.0), at + late, 0.3);
        }
        at += long;
    }
    set_peak(&mut out, 0.55);
    out
}

/// Somebody trying out an acoustic with one string badly out.
fn strum(rng: &mut Rng) -> Vec<f32> {
    let chords = [[43.0, 47.0, 50.0, 55.0, 59.0, 67.0], [40.0, 47.0, 52.0, 55.0, 59.0, 64.0], [48.0, 52.0, 55.0, 60.0, 64.0, 67.0]];
    let chord = chords[rng.range(0.0, 2.99) as usize];
    let flat = rng.range(-0.6, -0.25);
    let mut out = Vec::new();
    for at in [0.0, 0.42, 0.63, 0.84] {
        for (k, note) in chord.iter().enumerate() {
            mix(&mut out, &string(note + if k == 4 { flat } else { 0.0 }, 0.7, 0.0), at + 0.011 * k as f32, 0.2);
        }
    }
    set_peak(&mut out, 0.45);
    out
}

/// A kid on electronic drums with the sound off: only rubber, being beaten to death.
fn pads(rng: &mut Rng) -> Vec<f32> {
    let mut out = Vec::new();
    let mut t = 0.0;
    while t < 1.8 {
        let f = rng.range(150.0, 260.0);
        mix(&mut out, &hit(0.003, &[(f, 0.012, 1.0), (f * 2.3, 0.006, 0.7), (f * 4.6, 0.003, 0.3)], 0.5, 0.12), t, rng.range(0.4, 1.0));
        t += [0.075, 0.075, 0.11, 0.15, 0.3][rng.range(0.0, 4.99) as usize];
    }
    out
}

/// Forks and plates, and nobody talking.
fn cutlery(rng: &mut Rng) -> Vec<f32> {
    let mut force = Vec::new();
    for _ in 0..7 {
        contact(&mut force, rng.range(0.0, 1.8), 0.0003, rng.range(0.3, 1.0));
    }
    let mut out = drive(&[(2140.0, 0.05, 1.0), (3370.0, 0.04, 0.8), (5020.0, 0.025, 0.5), (1180.0, 0.02, 0.5)], &force, 2.2);
    set_peak(&mut out, 0.35);
    out
}

/// A clove going off in a cigarette, or two, or three.
fn clove(rng: &mut Rng) -> Vec<f32> {
    let mut force = Vec::new();
    for _ in 0..rng.range(1.0, 4.0) as usize {
        contact(&mut force, rng.range(0.0, 0.09), 0.0002, rng.range(0.4, 1.0));
    }
    let f = rng.range(0.85, 1.2);
    let mut out = drive(&[(1500.0 * f, 0.003, 0.7), (2900.0 * f, 0.0025, 1.0), (5200.0 * f, 0.0015, 0.9)], &force, 0.13);
    set_peak(&mut out, rng.range(0.25, 0.45));
    out
}

/// Losing your lunch: your stomach first, then the floor.
fn hurl(rng: &mut Rng) -> Vec<f32> {
    let mut out = bubbles(rng, 0.5, 26.0, 80.0, 190.0);
    set_peak(&mut out, 0.5);
    let throat: Vec<f32> = buzz_train(74.0, 0.8, 0.004, |u| (PI * u).sin());
    let mut heave = drive(&[(240.0, 0.01, 1.0), (520.0, 0.006, 0.9), (1050.0, 0.003, 0.5)], &throat, 0.95);
    set_peak(&mut heave, 0.6);
    mix(&mut out, &heave, 0.35, 1.0);
    let drops = chatter(rng, 0.7, 0.0016, |t| 160.0 * (1.0 - t / 0.8), |t| 1.0 - t / 0.75);
    let mut splash = drive(&[(310.0, 0.01, 1.0), (680.0, 0.007, 0.9), (1300.0, 0.004, 0.6)], &drops, 0.9);
    set_peak(&mut splash, 0.7);
    mix(&mut out, &splash, 0.75, 1.0);
    out
}

/// Her car, from inside the building: all you get is the bottom of the music.
fn subs() -> Vec<f32> {
    let mut force = Vec::new();
    for k in 0..4 {
        for at in [0.0, 0.42, 0.98] {
            contact(&mut force, k as f32 * 1.28 + at, 0.012, 1.0);
        }
    }
    let mut out = drive(&[(46.0, 0.16, 1.0), (92.0, 0.06, 0.4), (212.0, 0.03, 0.2)], &force, 5.6);
    set_peak(&mut out, 0.7);
    out
}

fn kick() -> Vec<f32> {
    hit(0.003, &[(49.0, 0.14, 1.0), (76.0, 0.07, 0.8), (165.0, 0.02, 0.5), (1000.0, 0.003, 0.3)], 0.85, 0.6)
}

fn snare(rng: &mut Rng) -> Vec<f32> {
    let wires = chatter(rng, 0.11, 0.0003, |_| 520.0, |t| 1.0 - t / 0.12);
    let mut out = drive(&[(1900.0, 0.004, 1.0), (3100.0, 0.003, 0.9), (4700.0, 0.002, 0.6)], &wires, 0.16);
    set_peak(&mut out, 0.35);
    mix(&mut out, &hit(0.001, &[(188.0, 0.05, 1.0), (331.0, 0.035, 0.8), (720.0, 0.012, 0.5)], 0.6, 0.3), 0.0, 1.0);
    out
}

/// A bass note with nothing much above it, sliding in from the last one.
fn sub(out: &mut Vec<f32>, at: f32, from: f32, to: f32, long: f32, level: f32) {
    let n = samples(long);
    let mut x = Vec::with_capacity(n);
    let mut turn = 0.0;
    for i in 0..n {
        let (t, u) = (i as f32 / SR, i as f32 / n as f32);
        turn += TAU * (to + (from - to) * (-t / 0.03).exp()) / SR;
        let shape = turn.sin() + 0.35 * (2.0 * turn).sin() + 0.12 * (3.0 * turn).sin();
        x.push(shape * (t / 0.006).min(1.0) * ((1.0 - u) * 12.0).min(1.0));
    }
    mix(out, &x, at, level);
}

/// A thin, high synthesizer that never quite jumps from one note to the next.
fn whine(out: &mut Vec<f32>, at: f32, notes: &[(f32, f32)], level: f32) {
    let total: f32 = notes.iter().map(|n| n.1).sum();
    let n = samples(total);
    let mut x = Vec::with_capacity(n);
    let (mut turn, mut now) = (0.0, notes[0].0);
    for i in 0..n {
        let t = i as f32 / SR;
        let mut end = 0.0;
        let want = notes.iter().find(|n| { end += n.1; t < end }).map_or(now, |n| n.0);
        now += (want - now) / (0.045 * SR);
        let midi = now + 0.18 * (TAU * 5.6 * t).sin();
        turn += TAU * 440.0 * 2f32.powf((midi - 69.0) / 12.0) / SR;
        x.push((turn.sin() + 0.3 * (2.0 * turn).sin() + 0.12 * (3.0 * turn).sin()) * (t / 0.03).min(1.0) * ((total - t) / 0.05).min(1.0));
    }
    mix(out, &x, at, level);
}

/// Four bars, twice: "west" is slow and rubbery with a whine on top, "east" is a dusty piano and
/// a hard snare. Both are ours. Nobody owns a style.
pub fn beat(kind: &str, rng: &mut Rng) -> Option<Vec<f32>> {
    let west = match kind {
        "west" => true,
        "east" => false,
        _ => return None,
    };
    let step = 15.0 / if west { 92.0 } else { 94.0 };
    let bar = 16.0 * step;
    let mut out = Vec::new();
    let (low, crack) = (kick(), snare(rng));
    let tick = hit(0.0003, &[(5400.0, 0.012, 1.0), (7600.0, 0.009, 0.8), (3300.0, 0.007, 0.4)], 0.14, 0.1);
    let drums = if west { ["K..K....S..K..K.", "K..K..K.S.....K."] } else { ["K.....K.S..K.K..", "K.K...K.S....K.S"] };
    let hz = |midi: f32| 440.0 * 2f32.powf((midi - 69.0) / 12.0);
    for b in 0..8 {
        let start = b as f32 * bar;
        for (i, c) in drums[b % 2].bytes().enumerate() {
            // Every other sixteenth drags a little.
            let at = start + (i as f32 + if i % 2 == 1 { 0.22 } else { 0.0 }) * step;
            match c {
                b'K' => mix(&mut out, &low, at, 0.9),
                b'S' => mix(&mut out, &crack, at, if west { 0.7 } else { 1.0 }),
                _ => {}
            }
            if i % 2 == 0 {
                mix(&mut out, &tick, at, rng.range(0.6, 1.0));
            }
        }
        if west {
            let roots = [33.0, 33.0, 29.0, 31.0];
            let r = roots[b % 4];
            for (from, to, at, long) in [(r + 12.0, r, 0.0, 2.6), (r, r, 3.0, 1.6), (r, r + 12.0, 6.0, 1.4), (r + 7.0, r + 10.0, 10.0, 1.6), (r + 3.0, r, 13.0, 2.4)] {
                sub(&mut out, start + at * step, hz(from), hz(to), long * step, 0.42);
            }
            if b % 4 != 1 {
                let tune = [[(81.0, 4.0), (84.0, 2.0), (83.0, 2.0), (76.0, 6.0)], [(81.0, 4.0), (84.0, 2.0), (83.0, 2.0), (76.0, 6.0)], [(77.0, 3.0), (81.0, 3.0), (79.0, 2.0), (76.0, 6.0)], [(74.0, 4.0), (76.0, 2.0), (79.0, 4.0), (81.0, 4.0)]][b % 4];
                whine(&mut out, start, &tune.map(|(m, s)| (m, s * step)), 0.11);
            }
        } else {
            let (bass, chords): (f32, [[i32; 3]; 2]) = if b % 2 == 0 { (38.0, [[62, 65, 69], [60, 65, 69]]) } else { (34.0, [[58, 62, 65], [57, 61, 64]]) };
            for (half, chord) in chords.iter().enumerate() {
                for (k, note) in chord.iter().enumerate() {
                    let at = start + (8 * half) as f32 * step;
                    mix(&mut out, &piano(*note, 0.5, 5.0 * step, rng), at + 0.008 * k as f32, 0.45);
                    if k == 2 {
                        mix(&mut out, &piano(*note + 12, 0.35, 2.0 * step, rng), at + 5.0 * step, 0.4);
                    }
                }
            }
            for (at, long) in [(0.0, 3.0), (6.0, 1.6), (11.0, 1.6)] {
                sub(&mut out, start + at * step, hz(bass), hz(bass), long * step, 0.4);
            }
        }
    }
    set_peak(&mut out, 0.85);
    Some(out)
}

pub fn fx(name: &str, rng: &mut Rng) -> Option<Vec<f32>> {
    Some(match name {
        // It foams up, and goes quiet when the water's gone.
        "butter" => fry(rng, 4.5, true, |t| 30.0 + 190.0 * (PI * (t / 4.5).min(1.0)).sin()),
        "sear" => fry(rng, 5.0, false, |t| 320.0 * (-t / 2.5).exp() + 80.0),
        "boil" => {
            let mut x = bubbles(rng, 3.0, 34.0, 190.0, 520.0);
            set_peak(&mut x, 0.4);
            x
        }
        "lid" => lid(rng),
        "chirp" => beep(0.06),
        "detector" => {
            let mut x = Vec::new();
            for k in 0..3 {
                mix(&mut x, &beep(0.42), 0.8 * k as f32, 1.0);
            }
            x
        }
        "cutlery" => cutlery(rng),
        "bong0" | "bong1" | "bong2" | "bong3" => {
            let long = [4.6, 2.2, 1.0, 0.45][name.as_bytes()[4] as usize - b'0' as usize];
            let mut x = bubbles(rng, long, 21.0, 150.0, 330.0);
            set_peak(&mut x, 0.6);
            x
        }
        "clove" => clove(rng),
        "gurgle" => {
            let mut x = bubbles(rng, 0.9, 13.0, 75.0, 210.0);
            set_peak(&mut x, 0.45);
            x
        }
        "hurl" => hurl(rng),
        "subs" => subs(),
        "ring" => ring(),
        "riff0" => riff(false, rng),
        "riff1" => riff(true, rng),
        "strum" => strum(rng),
        "pads" => pads(rng),
        _ => return None,
    })
}

/// (name, what it is), for the sound bench.
pub const FX: [(&str, &str); 19] = [
    ("butter", "Butter foaming"),
    ("sear", "The steak"),
    ("boil", "Boiling a steak"),
    ("lid", "The lid rattling"),
    ("chirp", "The low battery nobody fixes"),
    ("detector", "The smoke detector"),
    ("cutlery", "Dinner, and nobody talking"),
    ("bong0", "Your mom's turn"),
    ("bong2", "Your sister's turn"),
    ("clove", "A kretek crackling"),
    ("gurgle", "Your stomach"),
    ("hurl", "Too much nicotine"),
    ("subs", "Your girlfriend's car"),
    ("ring", "The TVI's phone"),
    ("riff0", "Half a riff"),
    ("riff1", "The whole riff"),
    ("strum", "Somebody trying out a guitar"),
    ("pads", "A kid on electronic drums"),
    ("bong1", "Your girlfriend's turn"),
];
