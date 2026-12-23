//! The cane: tapping, sweeping, swishing through open air, and hooking on to pull you over.

use std::f32::consts::{PI, TAU};

use medbox_core::dsp::Biquad;

use crate::material::{decay, drive, Material, BAR};
use crate::synth::{chatter, contact, mix, samples, set_peak, silence, trim, Rng};
use crate::SR;

/// The shaft's lowest mode: an aluminium tube 1.3 metres long and 12 millimetres across.
const SHAFT_HZ: f32 = 44.0;

/// The cane's own rattle, damped by the hand holding it.
fn shaft(force: &[f32], rng: &mut Rng) -> Vec<f32> {
    let modes: Vec<_> = (0..12)
        .map(|i| {
            let ratio = BAR.get(i).copied().unwrap_or_else(|| ((2 * i + 3) as f32 / 3.0).powi(2));
            let f = SHAFT_HZ * ratio * rng.range(0.99, 1.01);
            // The hand kills the lowest modes; the tip end is free, so every mode is driven.
            let g = if i < 2 { 0.25 } else { 1.0 } * rng.range(0.6, 1.0);
            // A thin tube gives off hardly any bass.
            (f, decay(f, 0.006, 0.045), g * f / (f + 700.0))
        })
        .collect();
    let mut out = drive(&modes, force, force.len() as f32 / SR + 0.45);
    set_peak(&mut out, 1.0);
    out
}

/// One tap. `strength` is 0 to 1, about 0.5 for a normal tap.
pub fn tap(m: &Material, strength: f32, rng: &mut Rng) -> Vec<f32> {
    let strength = strength.clamp(0.05, 1.0);
    let mut force = Vec::new();
    // A harder tap is a shorter, brighter one.
    let touch = m.touch * (1.35 - 0.7 * strength) * rng.range(0.85, 1.15);
    contact(&mut force, 0.0, touch, 1.0);
    let mut at = 0.0;
    let mut amp = m.bounce * rng.range(0.6, 1.3);
    let mut gap = rng.range(0.034, 0.055);
    while amp > 0.03 {
        at += gap;
        contact(&mut force, at, touch * 1.2, amp);
        amp *= 0.35;
        gap *= 0.6;
    }
    let mut out = m.ring(&force, rng);
    mix(&mut out, &m.crunch(&force, rng), 0.0, m.grit);
    mix(&mut out, &shaft(&force, rng), 0.0, m.shaft);
    if m.rattle > 0.0 {
        // Loose parts knock back a few times, each a separate small hit.
        let mut knocks = Vec::new();
        let mut at = rng.range(0.012, 0.022);
        let mut amp = 1.0;
        for _ in 0..(2.0 + strength * 5.0) as usize {
            contact(&mut knocks, at, 0.0004, amp * rng.range(0.5, 1.0));
            at += rng.range(0.014, 0.034);
            amp *= 0.62;
        }
        mix(&mut out, &m.ring(&knocks, rng), 0.0, m.rattle * strength);
    }
    set_peak(&mut out, m.level * (0.25 + 1.0 * strength).min(1.2) * rng.range(0.92, 1.05));
    trim(&mut out);
    out
}

/// How fast the tip moves over a sweep, 0 to 1 and back.
fn arc(t: f32, seconds: f32) -> f32 {
    (PI * (t / seconds).clamp(0.0, 1.0)).sin()
}

/// The tip sliding across a surface, ticking over its joints.
pub fn sweep(m: &Material, seconds: f32, rng: &mut Rng) -> Vec<f32> {
    let seconds = seconds.clamp(0.2, 3.0);
    // The tip skips over bumps too small to see, faster in the middle of the arc.
    let skips = chatter(rng, seconds, m.touch, |t| 150.0 * arc(t, seconds), |t| 0.25 + 0.75 * arc(t, seconds));
    let mut out = m.ring(&skips, rng);
    mix(&mut out, &m.crunch(&skips, rng), 0.0, m.grit);
    mix(&mut out, &shaft(&skips, rng), 0.0, m.shaft);
    set_peak(&mut out, m.level * 0.3);
    if m.joint > 0.0 {
        // 1.2 metres of arc. The tip is where the speed adds up to.
        let mut ticks = Vec::new();
        let mut next = m.joint * rng.range(0.1, 1.0);
        while next < 1.2 {
            let t = seconds * (1.0 - 2.0 * next / 1.2).acos() / PI;
            contact(&mut ticks, t, m.touch * 1.5, arc(t, seconds) * rng.range(0.4, 1.0));
            next += m.joint;
        }
        if !ticks.is_empty() {
            let mut t = m.ring(&ticks, rng);
            mix(&mut t, &m.crunch(&ticks, rng), 0.0, m.grit);
            mix(&mut t, &shaft(&ticks, rng), 0.0, m.shaft);
            // Many small joints are each quieter than a few big ones.
            set_peak(&mut t, m.level * if m.joint < 0.1 { 0.16 } else { 0.42 });
            mix(&mut out, &t, 0.0, 1.0);
        }
    }
    trim(&mut out);
    out
}

/// The cane meeting nothing: only air going past the shaft.
pub fn swish(rng: &mut Rng) -> Vec<f32> {
    let seconds = rng.range(0.3, 0.38);
    let mut low = Biquad::default();
    let mut high = Biquad::default();
    let mut out = silence(seconds);
    for (i, o) in out.iter_mut().enumerate() {
        let v = arc(i as f32 / SR, seconds);
        if i % 32 == 0 {
            // Air sheds off a rod at a pitch that goes with its speed.
            // Narrow bands, so it whips instead of hissing.
            low.bandpass(SR as f64, (150.0 + 480.0 * v) as f64, 7.0);
            high.bandpass(SR as f64, (300.0 + 960.0 * v) as f64, 9.0);
        }
        let x = rng.noise();
        *o = (low.process(x) + 0.35 * high.process(x)) * v.powf(2.6);
    }
    set_peak(&mut out, 0.16);
    trim(&mut out);
    out
}

/// A small steel part snapping: the catch.
fn click(rng: &mut Rng) -> Vec<f32> {
    let mut force = Vec::new();
    contact(&mut force, 0.0, 0.0002, 1.0);
    let base = rng.range(1750.0, 1950.0);
    let modes: Vec<_> =
        [1.0, 1.52, 2.31, 3.07, 4.4].iter().map(|r| (base * r, decay(base * r, 0.006, 0.022), rng.range(0.5, 1.0))).collect();
    let mut out = drive(&modes, &force, 0.16);
    set_peak(&mut out, 1.0);
    out
}

/// Folding the cane up, or shaking it out: four hollow sections knocking home, one after
/// another. Shaken out, they snap faster and harder.
pub fn fold(up: bool, rng: &mut Rng) -> Vec<f32> {
    let mut out = Vec::new();
    let mut at = 0.0;
    for i in 0..4 {
        let mut force = Vec::new();
        contact(&mut force, 0.0, 0.0004, 1.0);
        let hz = rng.range(820.0, 900.0) * (1.0 + 0.09 * i as f32);
        let tube: Vec<_> = BAR[..4].iter().map(|r| (hz * r, decay(hz * r, 0.01, 0.02), rng.range(0.6, 1.0))).collect();
        let mut knock = drive(&tube, &force, 0.12);
        set_peak(&mut knock, 1.0);
        let gain = if up { 0.24 } else { 0.24 + 0.05 * i as f32 };
        mix(&mut out, &knock, at, gain);
        mix(&mut out, &click(rng), at, 0.4 * gain);
        at += if up { rng.range(0.13, 0.18) } else { rng.range(0.04, 0.06) };
    }
    trim(&mut out);
    out
}

/// Heavy steel on steel: what the hook is made of.
fn clank(rng: &mut Rng) -> Vec<f32> {
    let mut force = Vec::new();
    contact(&mut force, 0.0, 0.0004, 1.0);
    contact(&mut force, rng.range(0.009, 0.014), 0.0004, 0.45);
    let base = rng.range(395.0, 425.0);
    // A thick forged piece: its modes aren't in any musical order.
    let modes: Vec<_> = [1.0, 1.83, 2.71, 3.94, 5.17, 7.6, 10.3]
        .iter()
        .map(|r| (base * r, decay(base * r, 0.0022, 0.16), rng.range(0.6, 1.0)))
        .collect();
    let mut out = drive(&modes, &force, 0.9);
    set_peak(&mut out, 1.0);
    out
}

/// The cane reaching something you can hook on to: a solid clack, a clank as the hook bites,
/// then the latch.
pub fn hook(m: &Material, rng: &mut Rng) -> Vec<f32> {
    let mut out = tap(m, 0.9, rng);
    let at = rng.range(0.085, 0.1);
    mix(&mut out, &clank(rng), at, 0.5);
    mix(&mut out, &click(rng), at + 0.045, 0.35);
    trim(&mut out);
    out
}

/// Being pulled across: a winch winding up, its gears whining and its pawl clacking over the
/// teeth, then a clunk as it stops. Lasts about a third of a second plus a tenth for every
/// metre, and then rings.
pub fn pull(metres: f32, rng: &mut Rng) -> Vec<f32> {
    let seconds = 0.35 + 0.1 * metres.clamp(0.5, 12.0);
    let mut out = silence(seconds);
    // One phase drives everything, so motor, gears and teeth stay locked together.
    let mut turn = 0.0f32;
    let mut tooth = 0.0f32;
    let mut housing = [Biquad::new_bandpass(SR as f64, 310.0, 3.0), Biquad::new_bandpass(SR as f64, 1150.0, 4.0)];
    let mut teeth = Vec::new();
    for i in 0..samples(seconds) {
        let u = i as f32 / SR / seconds;
        let hz = 62.0 + 95.0 * u.powf(0.7);
        turn += hz / SR;
        let env = (u * 12.0).min(1.0) * ((1.0 - u) * 25.0).min(1.0);
        // The motor's hum is rich, like a brushed motor's; the gears mesh 13 to a turn.
        let motor = (2.0 * turn.fract() - 1.0) * 0.6;
        let gears = (TAU * 13.0 * turn).sin() * (0.6 + 0.4 * (TAU * turn).sin());
        let x = motor + 0.5 * gears;
        out[i] = (housing[0].process(x) + 0.7 * housing[1].process(x) + 0.12 * gears) * 0.2 * env;
        tooth += hz * 0.4 / SR;
        if tooth >= 1.0 {
            tooth -= 1.0;
            teeth.push(i as f32 / SR);
        }
    }
    for t in teeth {
        let gain = 0.2 * rng.range(0.75, 1.0);
        mix(&mut out, &click(rng), t, gain);
    }
    mix(&mut out, &clank(rng), seconds - 0.03, 0.32);
    trim(&mut out);
    out
}
