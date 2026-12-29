//! The gym and the band hall: flutes, a tuba, a whole band one beat at a time, the bass drum, a
//! coach's whistle, a basketball, and somebody moving about on the bleachers.

use std::f32::consts::{PI, TAU};

use crate::material::drive;
use crate::street::buzz_train;
use crate::synth::{chatter, contact, mix, samples, set_peak, Rng};
use crate::SR;

fn hz(midi: f32) -> f32 {
    440.0 * 2f32.powf((midi - 69.0) / 12.0)
}

/// One note on a flute. The air column is nearly a pure tone with a little vibrato, and it speaks
/// an octave up for an instant before it settles. `sag` is how many semitones it goes flat by.
fn flute(midi: f32, long: f32, sag: f32, rng: &mut Rng) -> Vec<f32> {
    let n = samples(long);
    let wobble = rng.range(4.8, 5.8);
    let (mut out, mut phase) = (Vec::with_capacity(n), 0.0f32);
    let (mut step, mut chiff, mut loud) = (0.0, 0.0, 1.0);
    for i in 0..n {
        let t = i as f32 / SR;
        if i % 48 == 0 {
            // The slow things, a thousand times a second.
            let settled = (t / 0.25).min(1.0);
            let sway = settled * (TAU * wobble * t).sin();
            step = hz(midi + 0.16 * sway - sag * (t / long).powi(2)) / SR;
            chiff = 0.5 * (-t / 0.018).exp();
            loud = 1.0 + 0.12 * sway;
        }
        phase = (phase + step).fract();
        // Four harmonics from one sine and cosine.
        let (s, c) = (TAU * phase).sin_cos();
        let (s2, c2) = (2.0 * s * c, 1.0 - 2.0 * s * s);
        let tone = s + (0.28 + chiff) * s2 + 0.1 * (s2 * c + c2 * s) + 0.06 * s2 * c2;
        let swell = (t / 0.022).min(1.0) * ((long - t) / 0.035).clamp(0.0, 1.0);
        out.push(tone * swell * loud);
    }
    out
}

/// Notes one after another: (MIDI, seconds, how flat it goes).
fn tune(notes: &[(f32, f32, f32)], rng: &mut Rng) -> Vec<f32> {
    let (mut out, mut at) = (Vec::new(), 0.0);
    for &(midi, long, sag) in notes {
        mix(&mut out, &flute(midi, long, sag, rng), at, 1.0);
        at += long * 0.96;
    }
    out
}

/// What a flute player does instead of saying hello.
fn flourish(which: usize, rng: &mut Rng) -> Vec<f32> {
    let trill = |low: f32, n: usize| (0..n).map(move |k| (low + 2.0 * (k % 2) as f32, 0.062, 0.0));
    let notes: Vec<(f32, f32, f32)> = match which {
        0 => trill(84.0, 13).chain([(84.0, 0.3, 0.0)]).collect(),
        1 => [77.0, 79.0, 81.0, 82.0, 84.0, 86.0, 88.0].iter().map(|m| (*m, 0.075, 0.0)).chain([(89.0, 0.42, 0.0)]).collect(),
        // Out of breath.
        2 => vec![(82.0, 0.14, 0.0), (86.0, 0.75, 1.6)],
        // Giggling.
        3 => [91.0, 88.0, 84.0, 89.0, 86.0, 82.0, 86.0, 82.0, 79.0].iter().map(|m| (*m, 0.07, 0.0)).collect(),
        // The wrong note, and then the right one, louder.
        _ => vec![(80.0, 0.22, 0.0), (81.0, 0.13, 0.0), (81.0, 0.4, 0.0)],
    };
    let mut out = tune(&notes, rng);
    set_peak(&mut out, 0.42);
    out
}

/// The three of them, playing you something they wrote. They don't agree on how it goes.
fn serenade(rng: &mut Rng) -> Vec<f32> {
    let line = [(77.0, 0.3), (81.0, 0.3), (84.0, 0.45), (82.0, 0.15), (81.0, 0.3), (79.0, 0.3), (84.0, 0.3), (89.0, 0.9)];
    let mut out = Vec::new();
    for (k, up) in [0.0, 4.0, 7.0].iter().enumerate() {
        let off = rng.range(-0.28, 0.28);
        let slow = rng.range(0.94, 1.08);
        let part: Vec<_> = line.iter().map(|&(m, long)| (m + up + off, long * slow, if long > 0.8 { 0.3 * k as f32 } else { 0.0 })).collect();
        mix(&mut out, &tune(&part, rng), 0.05 * k as f32, 1.0);
    }
    set_peak(&mut out, 0.5);
    out
}

/// Lips buzzing into a length of brass tube: pushes of air, ringing the tube's own harmonics.
fn brass(midi: f32, long: f32, bright: f32, swell: impl Fn(f32) -> f32) -> Vec<f32> {
    let f = hz(midi);
    let force = buzz_train(f, long, (0.32 / f).clamp(0.0006, 0.005), |u| (u * long / 0.03).min(1.0) * ((1.0 - u) * long / 0.05).min(1.0) * swell(u));
    let bore: Vec<_> = (1..=9)
        .map(|k| {
            let k = k as f32;
            (k * f, 0.02 / k.sqrt(), k.powf(0.5) * (-(k - 1.0) / (2.0 + 4.0 * bright)).exp())
        })
        .collect();
    drive(&bore, &force, long + 0.12)
}

fn tuba(wet: bool, rng: &mut Rng) -> Vec<f32> {
    if !wet {
        let mut out = brass([34.0, 36.0, 39.0, 41.0][rng.range(0.0, 3.99) as usize], rng.range(0.7, 1.1), 0.5, |u| 1.0 - 0.3 * u);
        set_peak(&mut out, 0.7);
        return out;
    }
    // Eighteen feet of pipe, with a cloud coming the other way through whatever was already in there.
    let mut out = Vec::new();
    for (midi, long, at) in [(34.0, 1.1, 0.0), (33.0, 0.5, 1.05), (31.0, 1.3, 1.5)] {
        let gargle = rng.range(13.0, 16.0);
        mix(&mut out, &brass(midi, long, 0.7, |u| 0.35 + 0.65 * (PI * gargle * u * long).sin().powi(2)), at, 1.0);
    }
    set_peak(&mut out, 0.75);
    out
}

/// Beats in the march before it comes round.
pub const MARCH: usize = 16;

/// One beat of the band's march, for as long as nobody gives them another. Each is a tuba, three
/// horns, and a flute that would like to be noticed.
fn band(beat: usize, rng: &mut Rng) -> Vec<f32> {
    let k = beat % MARCH;
    let chord = [[58.0, 62.0, 65.0], [57.0, 60.0, 65.0], [58.0, 63.0, 67.0], [58.0, 62.0, 65.0]][[0, 0, 2, 0, 1, 1, 0, 1, 2, 2, 0, 0, 1, 1, 3, 3][k]];
    let low = [34.0, 41.0, 39.0, 34.0, 41.0, 36.0, 34.0, 41.0, 39.0, 34.0, 38.0, 41.0, 41.0, 36.0, 34.0, 34.0][k];
    let top = [77.0, 82.0, 79.0, 77.0, 75.0, 72.0, 74.0, 77.0, 79.0, 82.0, 86.0, 82.0, 81.0, 84.0, 82.0, 82.0][k];
    let long = if k == MARCH - 1 { 1.1 } else { 0.55 };
    let mut out = Vec::new();
    let mut add = |mut x: Vec<f32>, level: f32, late: f32| {
        set_peak(&mut x, level);
        mix(&mut out, &x, late, 1.0);
    };
    add(brass(low, long, 0.5, |u| 1.0 - 0.4 * u), 0.5, rng.range(0.0, 0.012));
    for note in chord {
        // Nobody in a school band has ever been exactly in tune.
        add(brass(note + rng.range(-0.14, 0.14), long * rng.range(0.85, 1.0), 0.8, |u| 1.0 - 0.5 * u), 0.22, rng.range(0.0, 0.03));
    }
    add(flute(top + rng.range(-0.1, 0.1), long, 0.0, rng), 0.14, rng.range(0.0, 0.03));
    set_peak(&mut out, 0.65);
    out
}

/// The bass drum: a skin a metre across, and the hoop it's stretched on.
fn boom(rng: &mut Rng) -> Vec<f32> {
    let mut beater = Vec::new();
    contact(&mut beater, 0.0, 0.007, 1.0);
    let skin: Vec<_> = [(49.0, 0.34, 1.0), (78.0, 0.2, 0.8), (105.0, 0.13, 0.6), (143.0, 0.08, 0.45), (212.0, 0.04, 0.3), (330.0, 0.02, 0.2)]
        .iter()
        .map(|&(f, d, g): &(f32, f32, f32)| (f * rng.range(0.98, 1.02), d, g))
        .collect();
    let mut out = drive(&skin, &beater, 1.8);
    set_peak(&mut out, 0.9);
    out
}

/// A steel whistle, with a pea going round in it.
fn whistle(rng: &mut Rng) -> Vec<f32> {
    let mut out = Vec::new();
    for (at, long) in [(0.0, 0.13), (0.2, 0.55)] {
        let pea = rng.range(31.0, 36.0);
        let n = samples(long);
        let (mut a, mut b) = (0.0f32, 0.0f32);
        let x: Vec<f32> = (0..n)
            .map(|i| {
                let t = i as f32 / SR;
                let round = (TAU * pea * t).sin();
                a = (a + (2310.0 + 70.0 * round) / SR).fract();
                b = (b + (2590.0 + 70.0 * round) / SR).fract();
                let swell = (t / 0.012).min(1.0) * ((long - t) / 0.03).clamp(0.0, 1.0);
                swell * (0.65 + 0.35 * round) * ((TAU * a).sin() + 0.7 * (TAU * b).sin())
            })
            .collect();
        mix(&mut out, &x, at, 1.0);
    }
    set_peak(&mut out, 0.4);
    out
}

/// One half-second blast of a school fire alarm horn (the user, 2026-12-26: as genuine as
/// possible, with the 60 Hz buzz). Two things make it: a buzzer driven off the 60 Hz mains, a
/// train of sharp pulses that rings the metal body and the horn's throat, and the electronic
/// horn's own 3.1 kHz tone chopped at the same 60 Hz, all driven hard enough to rasp. The game
/// plays it three times, half a second on and half off, then rests a second and a half.
fn fire_horn(rng: &mut Rng) -> Vec<f32> {
    use medbox_core::dsp::Biquad;
    let long = 0.5;
    let n = samples(long + 0.05);
    let sr = SR as f64;
    let mains = 60.0 * rng.range(0.998, 1.002);
    let mut bodies = [
        (Biquad::new_bandpass(sr, 520.0, 6.0), 1.0),
        (Biquad::new_bandpass(sr, 1100.0, 5.0), 0.7),
        (Biquad::new_bandpass(sr, 2900.0, 9.0), 0.9),
        (Biquad::new_bandpass(sr, 3400.0, 12.0), 0.5),
    ];
    let mut low = Biquad::new_highpass(sr, 90.0, 0.7);
    let (mut top, mut top2) = (Biquad::new_lowpass(sr, 6500.0, 0.7), Biquad::new_lowpass(sr, 6500.0, 0.7));
    let (mut phase, mut tone) = (0.0f32, 0.0f32);
    let mut out: Vec<f32> = (0..n)
        .map(|i| {
            let t = i as f32 / SR;
            phase = (phase + mains / SR).fract();
            // The armature slaps the pole once a cycle: a sharp pulse, and a smaller rebound.
            let pulse = (-phase / 0.012).exp() - 0.35 * (-(phase - 0.5).abs() / 0.02).exp();
            let rung: f32 = bodies.iter_mut().map(|(b, g)| b.process(pulse) * *g).sum();
            tone = (tone + 3100.0 / SR).fract();
            let s = (TAU * tone).sin();
            let chopped = if phase < 0.5 { s + 0.25 * (3.0 * TAU * tone).sin() } else { 0.0 };
            let swell = (t / 0.008).min(1.0) * ((long - t) / 0.015).clamp(0.0, 1.0);
            let x = 10.0 * rung + 0.3 * chopped + 0.2 * pulse;
            top2.process(top.process(low.process((1.4 * x).tanh() * swell)))
        })
        .collect();
    set_peak(&mut out, 0.7);
    out
}

/// A basketball on a wooden floor: the floor, and the air inside the ball.
fn dribble(rng: &mut Rng) -> Vec<f32> {
    let mut force = Vec::new();
    contact(&mut force, 0.0, 0.006, 1.0);
    let mut out = drive(&[(74.0, 0.04, 1.0), (148.0, 0.03, 0.8), (236.0, 0.03, 0.6), (610.0 * rng.range(0.98, 1.02), 0.035, 0.5), (1080.0, 0.02, 0.25)], &force, 0.4);
    set_peak(&mut out, 0.6);
    out
}

/// Nothing but net: cords slapping one another, all inside a quarter of a second.
fn net(rng: &mut Rng) -> Vec<f32> {
    let force = chatter(rng, 0.24, 0.0007, |t| 260.0 + 500.0 * (PI * t / 0.24).sin(), |t| (PI * (t / 0.24).powf(0.6)).sin());
    let mut out = drive(&[(780.0, 0.004, 0.7), (1450.0, 0.003, 1.0), (2300.0, 0.002, 0.6)], &force, 0.32);
    set_peak(&mut out, 0.4);
    out
}

/// The rim: a steel hoop on a spring, bolted to a board that also has something to say.
fn rim(hits: &[(f32, f32)], rng: &mut Rng) -> Vec<f32> {
    let mut force = Vec::new();
    for &(at, amp) in hits {
        contact(&mut force, at, 0.003, amp);
    }
    let hoop: Vec<_> = [(212.0, 0.16, 0.8), (395.0, 0.2, 1.0), (668.0, 0.15, 0.8), (1040.0, 0.1, 0.5), (1590.0, 0.06, 0.3)]
        .iter()
        .map(|&(f, d, g): &(f32, f32, f32)| (f * rng.range(0.98, 1.02), d, g))
        .collect();
    let mut out = drive(&hoop, &force, 1.6);
    set_peak(&mut out, 0.6);
    let mut board = drive(&[(92.0, 0.05, 1.0), (171.0, 0.04, 0.8), (290.0, 0.02, 0.5)], &force, 1.0);
    set_peak(&mut board, 0.4);
    mix(&mut out, &board, 0.0, 1.0);
    out
}

/// Somebody shifting their weight on a plank overhead, and the steel frame passing it down.
fn plank(rng: &mut Rng) -> Vec<f32> {
    let mut force = Vec::new();
    contact(&mut force, 0.0, 0.008, 1.0);
    contact(&mut force, rng.range(0.1, 0.16), 0.005, 0.5);
    let mut out = drive(&[(63.0, 0.06, 1.0), (127.0, 0.05, 0.9), (240.0, 0.03, 0.5)], &force, 0.6);
    set_peak(&mut out, 0.5);
    let mut bolts = Vec::new();
    contact(&mut bolts, 0.01, 0.0008, 1.0);
    contact(&mut bolts, rng.range(0.12, 0.2), 0.0007, 0.6);
    let mut frame = drive(&[(418.0, 0.25, 1.0), (906.0, 0.2, 0.8), (1530.0, 0.12, 0.5), (2480.0, 0.06, 0.3)], &bolts, 1.4);
    set_peak(&mut frame, 0.22);
    mix(&mut out, &frame, 0.0, 1.0);
    out
}

/// The steel cabinet of a vending machine: its big panels boom low, the frame rings, and
/// whatever's left in it clunks.
const CABINET: [(f32, f32, f32); 6] = [(41.0, 0.16, 1.0), (63.0, 0.13, 0.9), (97.0, 0.1, 0.7), (151.0, 0.07, 0.5), (233.0, 0.05, 0.35), (371.0, 0.035, 0.2)];
const CANS: [(f32, f32, f32); 4] = [(610.0, 0.05, 1.0), (1240.0, 0.04, 0.7), (1990.0, 0.025, 0.45), (3170.0, 0.015, 0.25)];
const GLASS: [(f32, f32, f32); 4] = [(1830.0, 0.09, 1.0), (2760.0, 0.07, 0.7), (4120.0, 0.05, 0.4), (5690.0, 0.03, 0.2)];
const FOOT: [(f32, f32, f32); 4] = [(820.0, 0.02, 1.0), (1460.0, 0.015, 0.7), (2390.0, 0.01, 0.45), (3600.0, 0.006, 0.25)];

/// Walking a vending machine across the tile: unplugged (the compressor dies with a clunk), then
/// rocked from one corner to the other, five times, each one a scrape of its steel feet and a
/// boom of the whole cabinet, glass front rattling, cans rolling about inside.
fn vending(rng: &mut Rng) -> Vec<f32> {
    let total = 4.6;
    let mut out = vec![0.0f32; samples(total)];
    // The compressor's hum, then the plug comes out.
    let hum = 0.55;
    for i in 0..samples(hum) {
        let t = i as f32 / SR;
        let fade = (1.0 - t / hum).max(0.0).powf(0.4);
        out[i] += ((TAU * 120.0 * t).sin() * 0.6 + (TAU * 240.0 * t).sin() * 0.25 + (TAU * 60.0 * t).sin() * 0.3) * 0.08 * fade;
    }
    let mut clunk = Vec::new();
    contact(&mut clunk, 0.0, 0.004, 0.6);
    mix(&mut out, &drive(&CABINET[2..], &clunk, 0.3), hum, 0.4);
    let mut at = 0.75;
    for k in 0..5 {
        let rock = rng.range(0.42, 0.6);
        // The feet chatter over the tile as it pivots.
        let feet = chatter(rng, rock, 0.0012, |t| 140.0 + 220.0 * (t * 3.0).min(1.0), |_| 0.5);
        let mut scrape = drive(&FOOT, &feet, rock + 0.05);
        set_peak(&mut scrape, 0.22);
        mix(&mut out, &scrape, at, 1.0);
        // It comes down on its other corner: the cabinet booms.
        let mut down = Vec::new();
        contact(&mut down, 0.0, 0.009, 1.0);
        contact(&mut down, rng.range(0.03, 0.06), 0.006, 0.35);
        let mut boom = drive(&CABINET, &down, 0.9);
        set_peak(&mut boom, 0.75 - 0.05 * k as f32);
        mix(&mut out, &boom, at + rock, 1.0);
        let mut rattle = Vec::new();
        for j in 0..4 {
            contact(&mut rattle, 0.01 + j as f32 * rng.range(0.02, 0.04), 0.0006, rng.range(0.3, 1.0));
        }
        let mut glass = drive(&GLASS, &rattle, 0.4);
        set_peak(&mut glass, 0.12);
        mix(&mut out, &glass, at + rock, 1.0);
        let mut cans = Vec::new();
        for j in 0..rng.range(3.0, 6.0) as usize {
            contact(&mut cans, j as f32 * rng.range(0.03, 0.08), 0.0015, rng.range(0.4, 1.0));
        }
        let mut c = drive(&CANS, &cans, 0.6);
        set_peak(&mut c, 0.18);
        mix(&mut out, &c, at + rock + 0.02, 1.0);
        at += rock + rng.range(0.12, 0.22);
    }
    out.truncate(samples(at + 0.9).min(out.len()));
    out
}

/// The vending machine hits the door frame and stops: the cabinet, the door's own wood, and
/// every can in it at once.
fn barricade(rng: &mut Rng) -> Vec<f32> {
    let mut hit = Vec::new();
    contact(&mut hit, 0.0, 0.012, 1.0);
    let mut out = drive(&CABINET, &hit, 1.4);
    set_peak(&mut out, 0.85);
    let mut door = drive(&[(88.0, 0.09, 1.0), (176.0, 0.06, 0.6), (263.0, 0.04, 0.4), (410.0, 0.025, 0.25)], &hit, 0.6);
    set_peak(&mut door, 0.45);
    mix(&mut out, &door, 0.0, 1.0);
    let mut cans = Vec::new();
    for j in 0..9 {
        contact(&mut cans, 0.01 + j as f32 * rng.range(0.015, 0.05), 0.0015, rng.range(0.3, 1.0));
    }
    let mut c = drive(&CANS, &cans, 0.9);
    set_peak(&mut c, 0.3);
    mix(&mut out, &c, 0.0, 1.0);
    out
}

/// A fist on a wooden door with a vending machine against it: three heavy thumps, the door
/// hardly moving, the cabinet humming along.
fn pound(rng: &mut Rng) -> Vec<f32> {
    let mut force = Vec::new();
    let mut t = 0.0;
    for k in 0..3 {
        contact(&mut force, t, 0.011, [1.0, 0.85, 1.1][k] * rng.range(0.9, 1.0));
        t += rng.range(0.24, 0.32);
    }
    let mut out = drive(&[(92.0, 0.07, 1.0), (181.0, 0.05, 0.7), (277.0, 0.035, 0.45), (432.0, 0.02, 0.25)], &force, t + 0.5);
    set_peak(&mut out, 0.8);
    let mut cabinet = drive(&CABINET[..4], &force, t + 0.6);
    set_peak(&mut cabinet, 0.25);
    mix(&mut out, &cabinet, 0.0, 1.0);
    out
}

/// Any of these by name. "flute0" to "flute4", and "band0" to "band15", a beat each.
pub fn fx(name: &str, rng: &mut Rng) -> Option<Vec<f32>> {
    if let Some(n) = name.strip_prefix("flute").and_then(|n| n.parse::<usize>().ok()) {
        return (n < 5).then(|| flourish(n, rng));
    }
    if let Some(n) = name.strip_prefix("band").and_then(|n| n.parse::<usize>().ok()) {
        return (n < MARCH).then(|| band(n, rng));
    }
    Some(match name {
        "serenade" => serenade(rng),
        "tuba" => tuba(false, rng),
        "wet tuba" => tuba(true, rng),
        "boom" => boom(rng),
        "whistle" => whistle(rng),
        "firehorn" => fire_horn(rng),
        "dribble" => dribble(rng),
        "net" => net(rng),
        "rim" => rim(&[(0.0, 1.0), (0.31, 0.35)], rng),
        "rattle" => rim(&[(0.0, 0.7), (0.13, 0.6), (0.23, 0.5), (0.3, 0.4), (0.35, 0.3)], rng),
        "plank" => plank(rng),
        "vending" => vending(rng),
        "barricade" => barricade(rng),
        "pound" => pound(rng),
        _ => return None,
    })
}

/// (name, what it is), for the sound bench.
pub const FX: [(&str, &str); 18] = [
    ("vending", "Walking the vending machine across the tile"),
    ("barricade", "The vending machine hits the door"),
    ("pound", "The principal pounding on a barricaded door"),
    ("firehorn", "One blast of the school's fire alarm"),
    ("flute0", "A flute, showing off"),
    ("flute1", "A flute, running at you"),
    ("flute2", "A flute, out of breath"),
    ("flute3", "A flute, giggling"),
    ("flute4", "A flute, getting it wrong"),
    ("serenade", "All three of them, with your song"),
    ("tuba", "The tuba"),
    ("wet tuba", "The yart, through the tuba"),
    ("band0", "The band, one beat"),
    ("boom", "The bass drum"),
    ("whistle", "Coach's whistle"),
    ("net", "Nothing but net"),
    ("rim", "A brick"),
    ("plank", "Somebody up on the bleachers"),
];
