//! Sounds a body makes: coughs, for now.
//!
//! A cough is a burst of air as the throat springs open, then rushing air, then the vocal
//! folds catching roughly as it dies away. All of it goes through the throat and mouth,
//! which are a set of resonances.

use std::f32::consts::TAU;

use medbox_core::dsp::Biquad;

use crate::synth::{mix, samples, set_peak, silence, trim, Rng, Wander};
use crate::SR;

/// Whose throat it is.
#[derive(Clone, Copy)]
pub struct Throat {
    /// The pitch of the voice, in Hz.
    pub pitch: f32,
    /// Resonances compared with an adult man's: higher for a smaller head.
    pub size: f32,
}

impl Default for Throat {
    fn default() -> Self {
        Throat { pitch: 135.0, size: 1.06 }
    }
}

struct Tract {
    f: [Biquad; 4],
    hz: [f32; 4],
    q: [f32; 4],
}

const GAINS: [f32; 4] = [1.0, 0.75, 0.42, 0.28];

impl Tract {
    /// An open "uh", as in a cough.
    fn new(size: f32) -> Self {
        let hz = [690.0, 1180.0, 2520.0, 3600.0].map(|f| f * size);
        let mut t = Tract { f: [Biquad::default(); 4], hz, q: [4.0, 5.5, 7.0, 7.0] };
        t.open(1.0);
        t
    }
    /// Move the resonances: below 1 the mouth is closing.
    fn open(&mut self, by: f32) {
        for i in 0..4 {
            self.f[i].bandpass(SR as f64, (self.hz[i] * if i < 2 { by } else { 1.0 }) as f64, self.q[i] as f64);
        }
    }
    #[inline]
    fn process(&mut self, x: f32) -> f32 {
        self.f.iter_mut().zip(GAINS).map(|(f, g)| f.process(x) * g).sum()
    }
}

/// One cough, `strength` 0 to 1.
fn one(throat: Throat, strength: f32, rng: &mut Rng) -> Vec<f32> {
    let seconds = 0.24 + 0.16 * strength + rng.range(0.0, 0.07);
    let mut tract = Tract::new(throat.size * rng.range(0.97, 1.03));
    let mut wander = Wander::new(rng, 70.0);
    let voiced_from = rng.range(0.035, 0.06);
    let voiced = rng.range(0.5, 1.0) * (0.35 + 0.65 * strength);
    let start_hz = throat.pitch * rng.range(1.7, 2.3) * (0.8 + 0.4 * strength);
    let end_hz = throat.pitch * rng.range(0.85, 1.05);
    let mut phase = 0.0f32;
    let mut jitter = 1.0f32;
    let mut shimmer = 1.0f32;
    let mut out = silence(seconds + 0.05);
    let mut chest = 0.0f32;
    for (i, o) in out.iter_mut().enumerate() {
        let t = i as f32 / SR;
        let u = (t / seconds).min(1.0);
        if i % 64 == 0 {
            tract.open(1.08 - 0.3 * u);
        }
        let burst = (t / 0.0025).min(1.0) * (-t / 0.017).exp();
        let rush = (t / 0.012).min(1.0) * (-t / (0.07 + 0.05 * strength)).exp() * 0.26 * (0.55 + 0.45 * wander.next(rng));
        let voice = ((t - voiced_from) / 0.03).clamp(0.0, 1.0) * (1.0 - u).powf(1.3) * voiced;
        let hz = end_hz + (start_hz - end_hz) * (-(t - voiced_from).max(0.0) / 0.075).exp();
        phase += hz * jitter / SR;
        if phase >= 1.0 {
            phase -= 1.0;
            // Rough: no two cycles are the same length or loudness.
            jitter = rng.range(0.86, 1.14);
            shimmer = rng.range(0.55, 1.0);
        }
        // Air pulses through the folds: open slowly, shut fast.
        let pulse = if phase < 0.6 { (phase / 0.6).powi(2) } else { 0.0 } * shimmer;
        let air = rng.noise() * (burst + rush + 0.3 * voice * pulse);
        // The kick of the chest under the burst.
        chest += 1.0 / SR;
        let kick = (TAU * 95.0 * chest).sin() * (-t / 0.028).exp() * 0.22 * strength;
        *o = tract.process(air * 1.6 + (pulse - 0.22) * voice * 2.2) + kick;
    }
    set_peak(&mut out, 0.45 + 0.45 * strength);
    trim(&mut out);
    out
}

/// The quick breath in between coughs.
fn gasp(throat: Throat, seconds: f32, rng: &mut Rng) -> Vec<f32> {
    let mut tract = Tract::new(throat.size * 1.12);
    let mut wander = Wander::new(rng, 45.0);
    let mut out = silence(seconds);
    for (i, o) in out.iter_mut().enumerate() {
        let u = i as f32 / SR / seconds;
        let env = (u * 3.0).min(1.0) * ((1.0 - u) * 7.0).min(1.0) * (0.7 + 0.3 * wander.next(rng));
        *o = tract.process(rng.noise()) * env;
    }
    set_peak(&mut out, 0.13);
    out
}

/// A fit of coughing. `strength` 0 to 1 sets how hard and how many. Held in, it comes out
/// through the nose with the mouth shut: quieter, duller, and it still gives you away.
pub fn cough(throat: Throat, strength: f32, held_in: bool, rng: &mut Rng) -> Vec<f32> {
    let strength = strength.clamp(0.0, 1.0);
    let count = 1 + (strength * 4.0 + rng.range(0.0, 1.0)) as usize;
    let mut out = Vec::new();
    let mut at = 0.0;
    for i in 0..count {
        // The second is usually the hardest, and then they tail off.
        let k = strength * [0.85, 1.0, 0.8, 0.65, 0.5][i.min(4)] * rng.range(0.85, 1.1);
        let c = one(throat, k.clamp(0.1, 1.0), rng);
        mix(&mut out, &c, at, 1.0);
        at += c.len() as f32 / SR + rng.range(0.01, 0.08);
        if i + 1 < count && rng.chance(0.4) {
            let g = gasp(throat, rng.range(0.18, 0.32), rng);
            mix(&mut out, &g, at, 1.0);
            at += g.len() as f32 / SR + 0.03;
        }
    }
    if held_in {
        let mut nose = [Biquad::new_lowpass(SR as f64, 750.0, 0.8), Biquad::new_lowpass(SR as f64, 1500.0, 0.7)];
        for s in &mut out {
            let x = nose[0].process(*s);
            *s = nose[1].process(x);
        }
        set_peak(&mut out, 0.12 + 0.2 * strength);
    } else {
        set_peak(&mut out, 0.4 + 0.45 * strength);
    }
    trim(&mut out);
    debug_assert!(out.len() < samples(8.0));
    out
}
