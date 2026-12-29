//! The strip's own sounds: the arcade's cabinets, a car alarm, the car wash's tunnel and dryers
//! and roll-up door, the claw machine, the smoke shop's bell, and a skateboard.
//!
//! The arcade chip and the car alarm are the car wash simulator's (CWSIM, the user's own),
//! rendered here a sound at a time instead of live: a square-wave chip into a cheap speaker,
//! and the alarm's four patterns. The tunnel follows CWSIM's recipes: the conveyor's 60 Hz
//! drive and its chain links clacking over the trough's joints, cloth strips slapping the car's
//! panels, and the spray drumming on them. Solid things are hits and resonances; noise is only
//! for moving air and water.

use std::f32::consts::TAU;

use medbox_core::dsp::Biquad;

use crate::material::drive;
use crate::synth::{chatter, contact, mix, samples, set_peak, Rng};
use crate::SR;

// ----------------------------------------------------------------- the arcade chip

#[derive(Clone, Copy, PartialEq)]
enum Wave {
    Square,
    Tri,
    Sine,
    Noise,
}

/// (from, seconds, start hz, end hz, level, wave, dies away)
type Note = (f32, f32, f32, f32, f32, Wave, bool);

const SIMON_HZ: [f32; 4] = [415.3, 329.6, 277.2, 207.7];
const MOLE_HZ: [f32; 3] = [600.0, 900.0, 1350.0];

fn tune(notes: &[(f32, f32)], step: f32, amp: f32, from: f32) -> Vec<Note> {
    let mut t = from;
    let mut out = Vec::new();
    for &(f, beats) in notes {
        if f > 0.0 {
            out.push((t, step * beats * 0.9, f, f, amp, Wave::Square, false));
        }
        t += step * beats;
    }
    out
}

fn chip_notes(name: &str) -> Option<Vec<Note>> {
    use Wave::*;
    let digit = |prefix: &str, most: usize| name.strip_prefix(prefix).and_then(|n| n.parse::<usize>().ok()).filter(|&n| n < most);
    if let Some(b) = digit("arc_tone", 4) {
        let f = SIMON_HZ[b];
        return Some(vec![(0.0, 0.4, f, f, 0.5, Square, false), (0.0, 0.4, f * 2.0, f * 2.0, 0.25, Tri, false)]);
    }
    if let Some(h) = digit("arc_pop", 3) {
        let f = MOLE_HZ[h];
        return Some(vec![(0.0, 0.14, f, f * 1.6, 0.6, Tri, false), (0.0, 0.03, 0.0, 0.0, 0.15, Noise, true)]);
    }
    if let Some(h) = digit("arc_duck", 3) {
        let f = MOLE_HZ[h];
        return Some(vec![(0.0, 0.15, f * 1.2, f * 0.6, 0.25, Tri, false)]);
    }
    Some(match name {
        "arc_buzz" => vec![(0.0, 0.9, 55.0, 52.0, 0.9, Square, false), (0.0, 0.9, 82.0, 78.0, 0.5, Square, false)],
        "arc_start" => tune(&[(523.3, 1.0), (659.3, 1.0), (784.0, 1.0), (1046.5, 2.0)], 0.08, 0.45, 0.0),
        "arc_win" => {
            let mut v = tune(&[(784.0, 1.0), (1046.5, 1.0), (1318.5, 1.0), (1568.0, 3.0), (1318.5, 1.0), (1568.0, 4.0)], 0.1, 0.5, 0.0);
            for k in 0..8 {
                v.push((1.1 + k as f32 * 0.05, 0.04, 2093.0 + 300.0 * (k % 2) as f32, 2093.0, 0.25, Square, false));
            }
            v
        }
        "arc_lose" => {
            let mut v = tune(&[(392.0, 1.0), (370.0, 1.0), (349.2, 1.0)], 0.25, 0.45, 0.0);
            v.push((0.75, 0.9, 330.0, 110.0, 0.5, Square, false));
            v
        }
        "arc_coin" => vec![
            (0.0, 0.06, 4200.0, 4200.0, 0.4, Sine, true),
            (0.0, 0.08, 2900.0, 2900.0, 0.3, Sine, true),
            (0.05, 0.25, 0.0, 0.0, 0.05, Noise, true),
            (0.3, 0.07, 987.8, 987.8, 0.4, Square, false),
            (0.37, 0.25, 1318.5, 1318.5, 0.4, Square, false),
        ],
        "arc_whack" => vec![(0.0, 0.07, 0.0, 0.0, 0.7, Noise, true), (0.0, 0.12, 160.0, 70.0, 0.9, Sine, true), (0.02, 0.15, 880.0, 440.0, 0.4, Square, true)],
        "arc_miss" => vec![(0.0, 0.05, 0.0, 0.0, 0.35, Noise, true), (0.0, 0.1, 110.0, 80.0, 0.6, Sine, true)],
        "arc_tick" => vec![(0.0, 0.015, 1500.0, 1500.0, 0.35, Square, false)],
        "arc_jackpot" => {
            let mut v: Vec<Note> = (0..10).map(|k| {
                let f = 1046.5 * 2f32.powf(k as f32 / 6.0);
                (k as f32 * 0.035, 0.04, f, f, 0.4, Square, false)
            }).collect();
            v.push((0.35, 0.6, 2093.0, 2093.0, 0.4, Sine, true));
            v
        }
        "arc_prize" => vec![
            (0.0, 0.18, 0.0, 0.0, 0.5, Noise, true),
            (0.0, 0.2, 140.0, 90.0, 0.8, Sine, true),
            (0.15, 0.12, 0.0, 0.0, 0.25, Noise, true),
            (0.2, 0.1, 230.0, 180.0, 0.4, Sine, true),
        ],
        // An achievement (the game's, not the arcade's): a rising bell arpeggio, G C E G, and a
        // shimmer of two high partials on top. Sines that ring down, so it's a chime, not a beep.
        "achievement" => {
            let mut v: Vec<Note> = [784.0f32, 1046.5, 1318.5, 1568.0]
                .iter()
                .enumerate()
                .flat_map(|(k, &f)| {
                    let t = k as f32 * 0.09;
                    [(t, 0.9, f, f, 0.42, Sine, true), (t, 0.5, f * 2.76, f * 2.76, 0.08, Sine, true)]
                })
                .collect();
            v.push((0.27, 1.2, 3136.0, 3136.0, 0.07, Sine, true));
            v.push((0.31, 1.1, 2349.3, 2349.3, 0.08, Sine, true));
            v
        }
        "arc_attract" => tune(
            &[(659.3, 1.0), (784.0, 1.0), (880.0, 1.0), (784.0, 1.0), (659.3, 1.0), (523.3, 1.0), (587.3, 2.0), (0.0, 1.0), (659.3, 1.0), (523.3, 3.0)],
            0.13,
            0.3,
            0.0,
        ),
        _ => return None,
    })
}

/// A cabinet's sound chip, through its little speaker.
fn chip(notes: &[Note], rng: &mut Rng) -> Vec<f32> {
    let end = notes.iter().map(|n| n.0 + n.1).fold(0.0f32, f32::max) + 0.05;
    let mut out = vec![0.0f32; samples(end)];
    for &(from, long, f0, f1, amp, wave, decay) in notes {
        let (start, len) = (samples(from), samples(long).max(1));
        let mut phase = 0.0f32;
        for i in 0..len {
            let k = i as f32 / len as f32;
            phase = (phase + (f0 + (f1 - f0) * k) / SR).fract();
            let w = match wave {
                Wave::Square => if phase < 0.5 { 0.6 } else { -0.6 },
                Wave::Tri => 1.0 - 4.0 * (phase - 0.5).abs(),
                Wave::Sine => (phase * TAU).sin(),
                Wave::Noise => rng.noise(),
            };
            let left = (len - i) as f32 / SR;
            let att = (i as f32 / (0.003 * SR)).min(1.0);
            let env = if decay { (1.0 - k).powi(3) } else { (left / 0.012).min(1.0) };
            if let Some(s) = out.get_mut(start + i) {
                *s += w * amp * env * att;
            }
        }
    }
    let sr = SR as f64;
    let (mut lp, mut hp) = (Biquad::new_lowpass(sr, 3800.0, 0.7), Biquad::new_highpass(sr, 140.0, 0.7));
    for s in out.iter_mut() {
        *s = hp.process(lp.process(s.tanh()));
    }
    set_peak(&mut out, 0.6);
    out
}

// ----------------------------------------------------------------- a car alarm

/// CWSIM's alarm: a slow whoop, a fast warble, a two-tone, a rising ratchet, three seconds of
/// each, a square wave through a horn speaker.
fn car_alarm(seconds: f32) -> Vec<f32> {
    let sr = SR as f64;
    let mut lp = Biquad::new_lowpass(sr, 5000.0, 0.7);
    let mut body = Biquad::new_bandpass(sr, 1800.0, 1.2);
    let mut phase = 0.0f32;
    let mut out: Vec<f32> = (0..samples(seconds))
        .map(|i| {
            let t = i as f32 / SR;
            let cyc = t % 12.0;
            let f = if cyc < 3.0 {
                1050.0 + 420.0 * (TAU * 0.5 * t).sin()
            } else if cyc < 6.0 {
                1050.0 + 420.0 * (TAU * 5.0 * t).sin()
            } else if cyc < 9.0 {
                if ((t * 4.0) as i32) % 2 == 0 { 800.0 } else { 1300.0 }
            } else {
                900.0 + 1500.0 * (t * 10.0).fract()
            };
            phase = (phase + f / SR).fract();
            let sq = if phase < 0.5 { 1.0 } else { -1.0 };
            let x = (lp.process(sq) * 1.5).tanh() * 0.5;
            let edge = ((seconds - t) / 0.02).clamp(0.0, 1.0) * (t / 0.005).min(1.0);
            (x + 0.6 * body.process(x)) * edge
        })
        .collect();
    set_peak(&mut out, 0.7);
    out
}

/// The lock chirp: the alarm's horn, twice, short.
fn car_chirp() -> Vec<f32> {
    let mut out = Vec::new();
    for k in 0..2 {
        let mut beep = car_alarm(0.07);
        set_peak(&mut beep, 0.6);
        mix(&mut out, &beep, 0.16 * k as f32, 1.0);
    }
    out
}

// ----------------------------------------------------------------- the car wash

const CHAIN: [(f32, f32, f32); 4] = [(520.0, 0.03, 0.5), (1180.0, 0.025, 0.6), (1900.0, 0.018, 0.4), (2800.0, 0.012, 0.2)];
const PANEL: [(f32, f32, f32); 5] = [(71.0, 0.12, 1.0), (118.0, 0.1, 0.8), (190.0, 0.08, 0.6), (303.0, 0.05, 0.4), (467.0, 0.03, 0.25)];
const SLAT: [(f32, f32, f32); 4] = [(410.0, 0.025, 1.0), (930.0, 0.02, 0.6), (1610.0, 0.012, 0.35), (2650.0, 0.008, 0.2)];
const MOTOR: [(f32, f32, f32); 4] = [(120.0, 0.2, 1.0), (240.0, 0.15, 0.6), (360.0, 0.1, 0.35), (600.0, 0.06, 0.2)];

/// Join the end of a loop onto its start, so it goes round without a seam.
fn seamless(mut x: Vec<f32>, fade: f32) -> Vec<f32> {
    let f = samples(fade).min(x.len() / 2);
    let n = x.len() - f;
    for i in 0..f {
        let k = i as f32 / f as f32;
        x[i] = x[i] * k + x[n + i] * (1.0 - k);
    }
    x.truncate(n);
    x
}

/// The motor's iron humming at 60 Hz and its laminations rasping at 120.
fn mains(seconds: f32, loud: f32) -> Vec<f32> {
    let mut force = Vec::new();
    let mut t = 0.0;
    while t < seconds {
        contact(&mut force, t, 0.0016, 1.0);
        t += 1.0 / 120.0;
    }
    let mut out = drive(&MOTOR, &force, seconds);
    set_peak(&mut out, loud);
    out
}

/// Inside the tunnel, a car on the conveyor going through, a few seconds of it, to go round.
fn tunnel(rng: &mut Rng) -> Vec<f32> {
    let long = 8.0;
    let total = long + 0.5;
    let mut out = mains(total, 0.12);
    // The chain: a link over a joint in the trough, six or so a second, never quite even.
    let mut links = Vec::new();
    let mut t = 0.0;
    while t < total {
        contact(&mut links, t, 0.0025, rng.range(0.5, 1.0));
        t += rng.range(0.15, 0.19);
    }
    let mut chain = drive(&CHAIN, &links, total);
    set_peak(&mut chain, 0.22);
    mix(&mut out, &chain, 0.0, 1.0);
    // The brushes: wet cloth strips slapping the car, a dozen a second, a turn's pattern over again.
    let strips: Vec<f32> = (0..14).map(|_| rng.range(0.5, 1.0)).collect();
    let mut slaps = Vec::new();
    let (mut t, mut k) = (0.0, 0usize);
    while t < total {
        let swell = 0.6 + 0.4 * (TAU * t / 2.7).sin().abs();
        contact(&mut slaps, t, 0.006, strips[k % strips.len()] * swell);
        t += 1.0 / 12.0;
        k += 1;
    }
    let mut cloth = drive(&PANEL, &slaps, total);
    set_peak(&mut cloth, 0.55);
    mix(&mut out, &cloth, 0.0, 1.0);
    // The spray: thousands of drops on the panels, a drumming patter, mostly small, some big.
    let drops = chatter(rng, total, 0.0005, |_| 900.0, |_| 0.35);
    let mut patter = drive(&PANEL[2..], &drops, total);
    set_peak(&mut patter, 0.16);
    mix(&mut out, &patter, 0.0, 1.0);
    // And the hiss of it, moving air and water, sweeping side to side.
    let sr = SR as f64;
    let mut band = Biquad::new_bandpass(sr, 3200.0, 0.8);
    let hiss: Vec<f32> = (0..samples(total)).map(|i| {
        let t = i as f32 / SR;
        band.process(rng.noise()) * (0.6 + 0.4 * (TAU * t / 2.0).sin())
    }).collect();
    let mut hiss = hiss;
    set_peak(&mut hiss, 0.12);
    mix(&mut out, &hiss, 0.0, 1.0);
    let mut out = seamless(out, 0.5);
    set_peak(&mut out, 0.7);
    out
}

/// The dryers: big blowers, the roar of air, the impeller's blade-pass tone and the motor.
fn blower(rng: &mut Rng) -> Vec<f32> {
    let total = 4.5;
    let sr = SR as f64;
    let (mut low, mut body) = (Biquad::new_lowpass(sr, 1400.0, 0.7), Biquad::new_bandpass(sr, 420.0, 0.7));
    let blade = 186.0 * rng.range(0.98, 1.02);
    let mut out: Vec<f32> = (0..samples(total)).map(|i| {
        let t = i as f32 / SR;
        let n = rng.noise();
        let air = low.process(n) * 0.8 + body.process(n) * 0.6;
        let tone = (TAU * blade * t).sin() * 0.05 + (TAU * blade * 2.0 * t).sin() * 0.02;
        air * (0.9 + 0.1 * (TAU * 0.7 * t).sin()) + tone
    }).collect();
    mix(&mut out, &mains(total, 0.05), 0.0, 1.0);
    let mut out = seamless(out, 0.4);
    set_peak(&mut out, 0.6);
    out
}

/// A roll-up door: the gear motor, and each slat's hinge clacking onto the drum.
fn rollup(rng: &mut Rng) -> Vec<f32> {
    let long = 3.0;
    let mut out = mains(long, 0.15);
    let mut clacks = Vec::new();
    let mut t = 0.1;
    while t < long - 0.2 {
        contact(&mut clacks, t, 0.002, rng.range(0.6, 1.0));
        t += rng.range(0.09, 0.11);
    }
    let mut slats = drive(&SLAT, &clacks, long);
    set_peak(&mut slats, 0.5);
    mix(&mut out, &slats, 0.0, 1.0);
    let mut stop = Vec::new();
    contact(&mut stop, 0.0, 0.008, 1.0);
    let mut thunk = drive(&SLAT, &stop, 0.4);
    set_peak(&mut thunk, 0.7);
    mix(&mut out, &thunk, long - 0.15, 1.0);
    out
}

// ----------------------------------------------------------------- the arcade's claw

/// The claw machine: the gantry's little motor, the drop, the grab, and the claw's rattle back up.
fn claw(rng: &mut Rng) -> Vec<f32> {
    let mut out = Vec::new();
    let whine = |seconds: f32, hz: f32| -> Vec<f32> {
        let mut force = Vec::new();
        let mut t = 0.0;
        while t < seconds {
            contact(&mut force, t, 0.0008, 0.5);
            t += 1.0 / hz;
        }
        let mut w = drive(&[(hz * 2.0, 0.02, 1.0), (hz * 4.1, 0.015, 0.4), (1900.0, 0.01, 0.2)], &force, seconds);
        set_peak(&mut w, 0.2);
        w
    };
    mix(&mut out, &whine(1.2, rng.range(140.0, 160.0)), 0.0, 1.0);
    mix(&mut out, &whine(0.9, 120.0), 1.4, 1.0);
    let mut grab = Vec::new();
    contact(&mut grab, 0.0, 0.003, 1.0);
    contact(&mut grab, 0.05, 0.002, 0.6);
    let mut clunk = drive(&[(610.0, 0.04, 1.0), (1370.0, 0.03, 0.6), (2410.0, 0.02, 0.3)], &grab, 0.4);
    set_peak(&mut clunk, 0.5);
    mix(&mut out, &clunk, 2.3, 1.0);
    mix(&mut out, &whine(1.1, 135.0), 2.5, 1.0);
    let mut rattle = Vec::new();
    for j in 0..6 {
        contact(&mut rattle, j as f32 * rng.range(0.05, 0.12), 0.001, rng.range(0.3, 0.7));
    }
    let mut r = drive(&[(1370.0, 0.03, 1.0), (2410.0, 0.02, 0.6)], &rattle, 0.9);
    set_peak(&mut r, 0.2);
    mix(&mut out, &r, 2.6, 1.0);
    out
}

// ----------------------------------------------------------------- the smoke shop

/// The bell on a spring over the door: struck, then struck again as it swings.
fn shop_bell(rng: &mut Rng) -> Vec<f32> {
    let mut strikes = Vec::new();
    let mut t = 0.0;
    for k in 0..5 {
        contact(&mut strikes, t, 0.0007, 0.8f32.powi(k) * rng.range(0.8, 1.0));
        t += rng.range(0.11, 0.17);
    }
    let modes = [(2140.0, 0.7, 1.0), (2960.0, 0.5, 0.5), (5180.0, 0.3, 0.35), (7790.0, 0.15, 0.2)];
    let mut out = drive(&modes, &strikes, t + 1.0);
    set_peak(&mut out, 0.45);
    out
}

// ----------------------------------------------------------------- the parking lot

const BOARD: [(f32, f32, f32); 4] = [(128.0, 0.06, 1.0), (341.0, 0.04, 0.7), (790.0, 0.025, 0.4), (1530.0, 0.015, 0.2)];

/// A skateboard going by over the sidewalk: the wheels' grit, and the board clacking over each joint.
fn skate(rng: &mut Rng) -> Vec<f32> {
    let long = 3.0;
    let grit = chatter(rng, long, 0.0004, |_| 1400.0, |t| 0.3 * (1.0 - (2.0 * t / long - 1.0).powi(2)).max(0.1));
    let mut out = drive(&BOARD, &grit, long);
    set_peak(&mut out, 0.25);
    let mut joints = Vec::new();
    let mut t = 0.2;
    while t < long - 0.2 {
        contact(&mut joints, t, 0.003, 1.0);
        contact(&mut joints, t + 0.05, 0.003, 0.8);
        t += rng.range(0.42, 0.5);
    }
    let mut clack = drive(&BOARD, &joints, long + 0.2);
    set_peak(&mut clack, 0.5);
    mix(&mut out, &clack, 0.0, 1.0);
    out
}

/// An ollie: the tail snaps on the concrete, and the board lands on all four wheels.
fn ollie(rng: &mut Rng) -> Vec<f32> {
    let mut pop = Vec::new();
    contact(&mut pop, 0.0, 0.0015, 1.0);
    let mut out = drive(&BOARD, &pop, 0.3);
    set_peak(&mut out, 0.7);
    let mut land = Vec::new();
    let at = rng.range(0.38, 0.5);
    contact(&mut land, 0.0, 0.004, 1.0);
    contact(&mut land, 0.012, 0.004, 0.8);
    let mut l = drive(&BOARD, &land, 0.4);
    set_peak(&mut l, 0.8);
    mix(&mut out, &l, at, 1.0);
    out
}

/// Any of these by name.
pub fn fx(name: &str, rng: &mut Rng) -> Option<Vec<f32>> {
    if let Some(notes) = chip_notes(name) {
        return Some(chip(&notes, rng));
    }
    Some(match name {
        "caralarm" => car_alarm(12.0),
        "carchirp" => car_chirp(),
        "tunnel" => tunnel(rng),
        "blower" => blower(rng),
        "rollup" => rollup(rng),
        "claw" => claw(rng),
        "shopbell" => shop_bell(rng),
        "skate" => skate(rng),
        "ollie" => ollie(rng),
        _ => return None,
    })
}

/// (name, what it is), for the sound bench.
pub const FX: [(&str, &str); 13] = [
    ("caralarm", "A car alarm, all four of its patterns"),
    ("carchirp", "A car locking"),
    ("tunnel", "Inside the car wash's tunnel"),
    ("blower", "The car wash's dryers"),
    ("rollup", "A roll-up door"),
    ("claw", "The claw machine"),
    ("shopbell", "The bell over the smoke shop's door"),
    ("skate", "A skateboard going by"),
    ("ollie", "An ollie"),
    ("arc_coin", "A coin in an arcade cabinet"),
    ("arc_tone0", "Simon, the first of its four"),
    ("arc_whack", "Whacking a mole"),
    ("arc_win", "An arcade cabinet, you won"),
];
