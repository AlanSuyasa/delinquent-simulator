//! The pistol (the user, 2026-12-28: sounds.dat's stp "is not a pistol firing sound", and the old
//! made one was a plate on a frying pan). Built like the video maker's rifle (videomaker
//! sound/src/war.rs): a shock front, then the muzzle blast, which is moving air and so noise, then
//! the solid parts as resonances: the slide going back and slamming home, and the brass casing
//! bouncing on the pavement. Then the street throws it back off the houses.

use crate::material::drive;
use crate::synth::{contact, mix, peak, samples, set_peak, trim, Rng};
use crate::SR;
use medbox_core::dsp::Biquad;

fn lowpass(f: f32) -> Biquad {
    Biquad::new_lowpass(SR as f64, f as f64, 0.707)
}

fn bandpass(f: f32, q: f32) -> Biquad {
    Biquad::new_bandpass(SR as f64, f as f64, q as f64)
}

fn highpass(f: f32) -> Biquad {
    Biquad::new_highpass(SR as f64, f as f64, 0.707)
}

/// The shock front: straight up, a ramp down through zero, then back. The crack.
fn n_wave(out: &mut [f32], at: usize, seconds: f32, amp: f32) {
    let n = samples(seconds).max(4);
    for i in 0..n {
        if let Some(o) = out.get_mut(at + i) {
            *o += amp * (1.0 - 2.0 * i as f32 / n as f32);
        }
    }
}

/// Squash the loudest parts, the way a shot overloads every microphone.
fn overload(x: &mut [f32], drive: f32) {
    let p = peak(x).max(1e-9);
    for s in x.iter_mut() {
        *s = (drive * *s / p).tanh();
    }
}

/// The shot itself, with nothing around it: crack, blast and slide.
fn bang(r: &mut Rng) -> Vec<f32> {
    let n = samples(0.35);
    let mut out = vec![0.0; n];
    n_wave(&mut out, 0, r.range(0.0004, 0.0006), 1.0);
    let (mut mid, mut low, mut high) = (bandpass(r.range(1200.0, 1600.0), 0.7), lowpass(r.range(320.0, 420.0)), highpass(3000.0));
    for (i, o) in out.iter_mut().enumerate() {
        let t = i as f32 / SR;
        let w = r.noise();
        *o += 1.0 * mid.process(w) * (-t / 0.016).exp() + 1.3 * low.process(w) * (-t / 0.035).exp() + 0.45 * high.process(w) * (-t / 0.005).exp();
    }
    // The slide: back, then home, steel on steel.
    let mut force = Vec::new();
    contact(&mut force, r.range(0.006, 0.009), 0.0002, 0.7);
    contact(&mut force, r.range(0.019, 0.026), 0.0002, 1.0);
    let slide = drive(&[(r.range(3600.0, 4100.0), 0.02, 1.0), (r.range(6000.0, 6600.0), 0.012, 0.6), (r.range(2100.0, 2400.0), 0.03, 0.5)], &force, 0.12);
    set_peak(&mut out, 1.0);
    mix(&mut out, &slide, 0.0, 0.1 / peak(&slide).max(1e-9));
    overload(&mut out, 2.6);
    set_peak(&mut out, 1.0);
    out
}

/// The brass casing landing on the pavement, and bouncing twice.
fn casing(r: &mut Rng) -> Vec<f32> {
    let mut force = Vec::new();
    let first = r.range(0.42, 0.55);
    for (at, loud) in [(0.0, 1.0), (r.range(0.09, 0.13), 0.55), (r.range(0.17, 0.22), 0.3), (r.range(0.25, 0.3), 0.15)] {
        contact(&mut force, first + at, 0.00015, loud);
    }
    let mut out = drive(&[(r.range(7200.0, 7900.0), 0.07, 1.0), (r.range(10500.0, 11500.0), 0.045, 0.7), (r.range(4600.0, 5100.0), 0.05, 0.5), (r.range(13500.0, 14500.0), 0.03, 0.3)], &force, 0.9);
    set_peak(&mut out, 1.0);
    out
}

/// A pistol fired on the street at night.
pub fn pistol(r: &mut Rng) -> Vec<f32> {
    let shot = bang(r);
    let mut out = shot.clone();
    out.resize(samples(1.6), 0.0);
    // Off the houses: later, darker and quieter each time.
    for (at, loud, dark) in [(0.11, 0.38, 2600.0), (0.19, 0.26, 2000.0), (0.34, 0.18, 1500.0), (0.52, 0.11, 1100.0), (0.8, 0.06, 800.0)] {
        let mut lp = lowpass(dark);
        let back: Vec<f32> = shot.iter().map(|s| lp.process(*s)).collect();
        mix(&mut out, &back, at * r.range(0.92, 1.08), loud);
    }
    let brass = casing(r);
    mix(&mut out, &brass, 0.0, 0.07);
    set_peak(&mut out, 0.95);
    trim(&mut out);
    out
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_pistol_cracks_and_rings_out() {
        let mut r = Rng::new(7);
        let x = pistol(&mut r);
        let secs = x.len() as f32 / SR;
        assert!(secs > 0.8 && secs < 1.7, "{secs}");
        assert!(x.iter().all(|s| s.is_finite()));
        let first = peak(&x[..samples(0.01)]);
        let tail = peak(&x[samples(0.9)..]);
        assert!(first > 0.5 && tail < 0.2 * first, "{first} {tail}");
    }
}
