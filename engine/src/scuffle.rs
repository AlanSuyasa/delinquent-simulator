//! Lunch and math: punches, a dropped tray, chewing, and chalk on a board.

use crate::material::drive;
use crate::synth::{chatter, contact, mix, set_peak, trim, Rng};

/// A punch landing, through a hoodie. `strength` is 0 to 1.
pub fn thud(strength: f32, rng: &mut Rng) -> Vec<f32> {
    let s = strength.clamp(0.0, 1.0);
    let mut body = Vec::new();
    contact(&mut body, 0.0, 0.009 - 0.004 * s, 1.0);
    let flesh: Vec<_> = [(64.0, 0.045), (101.0, 0.035), (166.0, 0.022), (255.0, 0.013), (390.0, 0.007)]
        .iter()
        .map(|&(f, d)| (f * rng.range(0.92, 1.08), d, rng.range(0.7, 1.0)))
        .collect();
    let mut out = drive(&flesh, &body, 0.35);
    set_peak(&mut out, 0.45 + 0.4 * s);
    let mut skin = Vec::new();
    contact(&mut skin, 0.0, 0.0009, 1.0);
    let mut slap = drive(&[(880.0, 0.0035, 1.0), (1470.0, 0.0024, 0.8), (2350.0, 0.0016, 0.6)], &skin, 0.05);
    set_peak(&mut slap, 0.1 + 0.25 * s);
    mix(&mut out, &slap, 0.0, 1.0);
    trim(&mut out);
    out
}

/// One stroke of chalk: it knocks on the board, then catches and lets go along it.
pub fn chalk(rng: &mut Rng) -> Vec<f32> {
    let long = rng.range(0.07, 0.3);
    let hump = |t: f32| (std::f32::consts::PI * (t / long).min(1.0)).sin();
    let mut force = chatter(rng, long, 0.0003, |t| 90.0 + 160.0 * hump(t), |t| 0.3 * hump(t));
    contact(&mut force, 0.0, 0.0005, 1.0);
    let board: Vec<_> = [(385.0, 0.018), (640.0, 0.014), (1120.0, 0.008), (1930.0, 0.005), (3100.0, 0.003)]
        .iter()
        .map(|&(f, d)| (f * rng.range(0.96, 1.04), d, rng.range(0.6, 1.0)))
        .collect();
    let mut out = drive(&board, &force, long + 0.12);
    set_peak(&mut out, 0.3);
    trim(&mut out);
    out
}

/// A bite and some chewing.
pub fn munch(rng: &mut Rng) -> Vec<f32> {
    let mut force = Vec::new();
    let mut t = 0.0;
    for k in 0..3 {
        let long = rng.range(0.07, 0.12);
        let size = if k == 0 { 1.0 } else { rng.range(0.35, 0.6) };
        let bite = chatter(rng, long, 0.0012, |u| 260.0 - 180.0 * u / long, |u| size * (1.0 - u / long));
        mix(&mut force, &bite, t, 1.0);
        t += rng.range(0.27, 0.36);
    }
    // Heard through a closed mouth.
    let mut out = drive(&[(240.0, 0.006, 1.0), (520.0, 0.004, 0.8), (1150.0, 0.002, 0.35)], &force, t + 0.1);
    set_peak(&mut out, 0.3);
    trim(&mut out);
    out
}

/// A lunch tray hitting the floor, with everything that was on it.
pub fn crash(rng: &mut Rng) -> Vec<f32> {
    let (mut tray, mut fork) = (Vec::new(), Vec::new());
    let (mut t, mut gap, mut amp) = (0.0, 0.17, 1.0);
    while gap > 0.012 {
        contact(&mut tray, t, 0.0007, amp);
        t += gap;
        gap *= rng.range(0.7, 0.82);
        amp *= 0.75;
    }
    for k in 0..7 {
        contact(&mut fork, 0.06 + k as f32 * rng.range(0.05, 0.09), 0.0002, rng.range(0.3, 1.0));
    }
    let plate: Vec<_> = [265.0, 430.0, 715.0, 1080.0, 1690.0, 2540.0].iter().map(|f| (f * rng.range(0.95, 1.05), 0.05, rng.range(0.5, 1.0))).collect();
    let mut out = drive(&plate, &tray, t + 0.3);
    set_peak(&mut out, 0.7);
    let mut steel = drive(&[(2310.0, 0.12, 1.0), (4120.0, 0.09, 0.7), (6650.0, 0.05, 0.5)], &fork, 1.2);
    set_peak(&mut steel, 0.3);
    mix(&mut out, &steel, 0.0, 1.0);
    trim(&mut out);
    out
}
