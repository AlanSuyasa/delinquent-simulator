//! The train, like a London Underground Jubilee line train (the user, 2026-12-29: the recorded
//! trains were far too loud). Made, not recorded, and quiet.
//!
//! What makes that stock sound like itself is its traction inverter: pulling away, the motors'
//! whine climbs in steps, a scale, as the inverter's pulses change gear against the speed; at speed
//! it settles into one hum; braking, it sinks back down the same way. Under that: the wheels over
//! the rail joints in pairs, da-dum, da-dum, as each bogie goes over, quicker as it speeds up; the
//! car body drumming with the rail; the air in the tunnel, the only noise here (moving air); and
//! at the stops the brakes' hiss and the door beeps. Solid things are hits and resonances.

use std::f32::consts::TAU;

use medbox_core::dsp::Biquad;

use crate::material::drive;
use crate::synth::{center, chatter, contact, mix, samples, set_peak, Rng};
use crate::SR;

/// A wheel ringing on the rail, short.
const WHEEL: [(f32, f32, f32); 4] = [(340.0, 0.02, 1.0), (780.0, 0.016, 0.6), (1320.0, 0.01, 0.35), (2150.0, 0.006, 0.2)];
/// The car's body and floor: low, boomy, long.
const BODY: [(f32, f32, f32); 4] = [(58.0, 0.22, 1.0), (93.0, 0.18, 0.7), (151.0, 0.12, 0.45), (236.0, 0.07, 0.25)];
/// A door leaf hitting its stop.
const DOOR: [(f32, f32, f32); 4] = [(110.0, 0.08, 1.0), (245.0, 0.06, 0.7), (520.0, 0.04, 0.4), (980.0, 0.02, 0.2)];

const TOP: f32 = 1.0; // speed, 0 to 1
const CAR: f32 = 0.55; // seconds between the bogies over a joint, at full speed
const JOINT: f32 = 2.4; // seconds between rail joints at full speed

/// How fast, at each moment.
type Speed = dyn Fn(f32) -> f32;

/// The inverter: the motors' fundamental with its harmonics, and the switching tone above it
/// that steps down through its pulse numbers as the speed climbs, the Jubilee scale.
fn inverter(out: &mut [f32], v: &Speed, loud: f32) {
    let n = out.len();
    let (mut p1, mut p2, mut p3) = (0.0f32, 0.0f32, 0.0f32);
    for (i, o) in out.iter_mut().enumerate().take(n) {
        let t = i as f32 / SR;
        let s = v(t).clamp(0.0, 1.2);
        if s < 0.005 {
            continue;
        }
        let motor = 18.0 + 112.0 * s; // Hz of the motors' field
        // The pulses per cycle, fewer as it gets faster: each change is a step in the whine.
        let pulses = if s < 0.12 { 21.0 } else if s < 0.25 { 15.0 } else if s < 0.42 { 9.0 } else if s < 0.65 { 5.0 } else { 3.0 };
        let carrier = (motor * pulses).min(2600.0);
        p1 = (p1 + motor / SR).fract();
        p2 = (p2 + carrier / SR).fract();
        p3 = (p3 + 6.0 * motor / SR).fract();
        let field = (TAU * p1).sin() * 0.5 + (TAU * 2.0 * p1).sin() * 0.25;
        let whine = (TAU * p2).sin() + 0.3 * (TAU * 2.0 * p2).sin();
        let six = (TAU * p3).sin() * 0.3;
        // It pulls hardest at the start: the whine is loud then, and fades as it cruises.
        let effort = (1.0 - s * 0.55).max(0.25);
        *o += loud * (0.35 * field + 0.5 * whine * effort * s.sqrt().min(1.0) + six);
    }
}

/// The wheels over the joints: da-dum (the two wheels of a bogie), then the next car's.
fn joints(force: &mut Vec<f32>, v: &Speed, seconds: f32, rng: &mut Rng) {
    let mut t = 0.4;
    while t < seconds {
        let s = v(t).max(0.03);
        let gap = CAR / s.max(0.08) * 0.35;
        let amp = (0.3 + 0.7 * s) * rng.range(0.8, 1.1);
        contact(force, t, 0.0025, amp);
        contact(force, t + gap, 0.0025, amp * 0.85);
        contact(force, t + CAR / s.max(0.08), 0.0025, amp * 0.9);
        contact(force, t + CAR / s.max(0.08) + gap, 0.0025, amp * 0.75);
        t += JOINT / s.max(0.06);
    }
}

/// The air in the tunnel, rising with the speed. The only noise.
fn air(out: &mut [f32], v: &Speed, loud: f32, rng: &mut Rng) {
    let sr = SR as f64;
    let mut low = Biquad::new_lowpass(sr, 260.0, 0.7);
    let mut band = Biquad::new_bandpass(sr, 900.0, 0.6);
    for (i, o) in out.iter_mut().enumerate() {
        let t = i as f32 / SR;
        let s = v(t).clamp(0.0, 1.2);
        let n = rng.noise();
        *o += loud * s * s * (low.process(n) * 1.4 + band.process(n) * 0.25 * s);
    }
}

/// Everything for one stretch of the ride, at speeds v(t).
fn ride(seconds: f32, v: &Speed, rng: &mut Rng) -> Vec<f32> {
    let n = samples(seconds);
    let mut out = vec![0.0; n];
    inverter(&mut out, v, 0.05);
    let mut force = Vec::new();
    joints(&mut force, v, seconds, rng);
    let mut wheels = drive(&WHEEL, &force, seconds);
    set_peak(&mut wheels, 0.12);
    mix(&mut out, &wheels, 0.0, 1.0);
    let mut floor = drive(&BODY, &force, seconds);
    set_peak(&mut floor, 0.16);
    mix(&mut out, &floor, 0.0, 1.0);
    // The rail under the wheels all the time: tiny knocks into the body, more with speed.
    let rumble = chatter(rng, seconds, 0.003, |t| 40.0 + 260.0 * v(t), |t| 0.2 + 0.8 * v(t));
    let mut body = drive(&BODY, &rumble, seconds);
    set_peak(&mut body, 0.14);
    mix(&mut out, &body, 0.0, 1.0);
    air(&mut out, v, 0.09, rng);
    out.truncate(n);
    out
}

/// Join the end onto the start, so it loops without a seam.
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

fn ease(t: f32) -> f32 {
    let t = t.clamp(0.0, 1.0);
    t * t * (3.0 - 2.0 * t)
}

pub const START: f32 = 14.0; // seconds of pulling away
pub const STOP: f32 = 12.0; // seconds of braking

/// Pulling away: the scale going up.
fn start(rng: &mut Rng) -> Vec<f32> {
    let v = |t: f32| TOP * ease(t / (START - 1.0)).powf(0.8);
    let mut out = ride(START, &v, rng);
    center(&mut out);
    out
}

/// At speed, to loop.
fn run(rng: &mut Rng) -> Vec<f32> {
    let wobble: Vec<f32> = (0..20).map(|_| rng.range(-0.03, 0.03)).collect();
    let v = move |t: f32| {
        let k = (t / 0.5) as usize % wobble.len();
        TOP + wobble[k] * 0.5
    };
    let out = ride(10.0, &v, rng);
    let mut out = seamless(out, 1.5);
    center(&mut out);
    out
}

/// Braking: down the scale, the wheels slowing, then the brakes' squeal and hiss.
fn stop(rng: &mut Rng) -> Vec<f32> {
    let v = |t: f32| TOP * (1.0 - ease(t / (STOP - 1.6))).powf(1.1);
    let mut out = ride(STOP, &v, rng);
    // The friction brakes at the very end: a faint ring of the blocks on the wheels.
    let at = STOP - 3.2;
    let mut ring = vec![0.0; samples(2.2)];
    let mut p = 0.0f32;
    for (i, o) in ring.iter_mut().enumerate() {
        let t = i as f32 / SR;
        p = (p + (2380.0 - 60.0 * t) / SR).fract();
        *o = (TAU * p).sin() * 0.018 * (t / 0.4).min(1.0) * (1.0 - t / 2.2).max(0.0);
    }
    mix(&mut out, &ring, at, 1.0);
    // The last lurch as it stops, into the body.
    let mut lurch = Vec::new();
    contact(&mut lurch, 0.0, 0.03, 1.0);
    let mut l = drive(&BODY, &lurch, 1.2);
    set_peak(&mut l, 0.12);
    mix(&mut out, &l, STOP - 1.5, 1.0);
    // And the brakes letting go: air.
    let h = hiss(1.4, 0.06, rng);
    mix(&mut out, &h, STOP - 1.3, 1.0);
    center(&mut out);
    out
}

/// Air out of a valve: moving air, so noise.
fn hiss(seconds: f32, loud: f32, rng: &mut Rng) -> Vec<f32> {
    let sr = SR as f64;
    let mut hp = Biquad::new_highpass(sr, 1800.0, 0.7);
    let mut bp = Biquad::new_bandpass(sr, 4200.0, 0.9);
    (0..samples(seconds))
        .map(|i| {
            let t = i as f32 / SR;
            let env = (t / 0.03).min(1.0) * (-t * 2.4).exp();
            let n = rng.noise();
            loud * env * (hp.process(n) * 0.6 + bp.process(n))
        })
        .collect()
}

/// Standing at a stop: the compressor and the fans, a low steady hum, to loop.
fn idle(rng: &mut Rng) -> Vec<f32> {
    let seconds = 6.0;
    let mut out = vec![0.0; samples(seconds)];
    let (mut a, mut b) = (0.0f32, 0.0f32);
    for (i, o) in out.iter_mut().enumerate() {
        let t = i as f32 / SR;
        a = (a + 100.0 / SR).fract();
        b = (b + 400.0 / SR).fract();
        *o = 0.03 * (TAU * a).sin() + 0.012 * (TAU * 2.0 * a).sin() + 0.006 * (TAU * b).sin() * (1.0 + 0.2 * (TAU * t / 3.0).sin());
    }
    // The fans: moving air, a little.
    let sr = SR as f64;
    let mut low = Biquad::new_lowpass(sr, 500.0, 0.7);
    for o in out.iter_mut() {
        *o += low.process(rng.noise()) * 0.025;
    }
    let mut out = seamless(out, 1.0);
    center(&mut out);
    out
}

/// A beep from the door warning.
fn beep(out: &mut Vec<f32>, at: f32, seconds: f32, hz: f32, loud: f32) {
    let mut x = vec![0.0; samples(seconds)];
    let mut p = 0.0f32;
    for (i, o) in x.iter_mut().enumerate() {
        let t = i as f32 / SR;
        p = (p + hz / SR).fract();
        let env = (t / 0.005).min(1.0) * ((seconds - t) / 0.01).clamp(0.0, 1.0);
        *o = loud * env * ((TAU * p).sin() * 0.8 + (TAU * 3.0 * p).sin() * 0.15);
    }
    mix(out, &x, at, 1.0);
}

/// The doors opening: the air, the leaves sliding, their stops.
fn doors_open(rng: &mut Rng) -> Vec<f32> {
    let mut out = vec![0.0; samples(2.0)];
    beep(&mut out, 0.0, 0.25, 880.0, 0.05);
    let h = hiss(0.8, 0.04, rng);
    mix(&mut out, &h, 0.3, 1.0);
    let slide = chatter(rng, 0.9, 0.002, |_| 120.0, |t| 0.4 + 0.6 * t);
    let mut s = drive(&DOOR, &slide, 1.0);
    set_peak(&mut s, 0.05);
    mix(&mut out, &s, 0.35, 1.0);
    let mut stop = Vec::new();
    contact(&mut stop, 0.0, 0.004, 1.0);
    let mut k = drive(&DOOR, &stop, 0.6);
    set_peak(&mut k, 0.12);
    mix(&mut out, &k, 1.25, 1.0);
    center(&mut out);
    out
}

/// The doors closing: the warning beeps, then the leaves slamming together.
fn doors_close(rng: &mut Rng) -> Vec<f32> {
    let mut out = vec![0.0; samples(3.2)];
    for k in 0..6 {
        beep(&mut out, k as f32 * 0.24, 0.12, 1180.0, 0.045);
    }
    let h = hiss(0.5, 0.03, rng);
    mix(&mut out, &h, 1.5, 1.0);
    let mut stop = Vec::new();
    contact(&mut stop, 0.0, 0.006, 1.0);
    contact(&mut stop, 0.03, 0.004, 0.6);
    let mut k = drive(&DOOR, &stop, 0.8);
    set_peak(&mut k, 0.16);
    mix(&mut out, &k, 2.1, 1.0);
    center(&mut out);
    out
}

/// From the platform: the air coming out of the tunnel ahead of it, then the train braking in.
fn arrive(rng: &mut Rng) -> Vec<f32> {
    let push = 4.0;
    let mut out = vec![0.0; samples(push)];
    let v = |t: f32| 0.25 + 0.75 * (t / 4.0);
    air(&mut out, &v, 0.07, rng);
    let s = stop(rng);
    mix(&mut out, &s, push - 0.5, 1.0);
    center(&mut out);
    out
}

/// From the platform: pulling out and going, its whine climbing away into the tunnel.
fn depart(rng: &mut Rng) -> Vec<f32> {
    let mut out = start(rng);
    let n = out.len();
    for (i, o) in out.iter_mut().enumerate() {
        let k = i as f32 / n as f32;
        *o *= 1.0 - ease((k - 0.45) / 0.55);
    }
    out
}

/// Any of these by name.
pub fn fx(name: &str, rng: &mut Rng) -> Option<Vec<f32>> {
    Some(match name {
        "tube_start" => start(rng),
        "tube_run" => run(rng),
        "tube_stop" => stop(rng),
        "tube_idle" => idle(rng),
        "tube_doors_open" => doors_open(rng),
        "tube_doors_close" => doors_close(rng),
        "tube_arrive" => arrive(rng),
        "tube_depart" => depart(rng),
        _ => return None,
    })
}

/// (name, what it is), for the sound bench.
pub const FX: [(&str, &str); 8] = [
    ("tube_start", "The train pulling away, its whine climbing the scale"),
    ("tube_run", "The train at speed"),
    ("tube_stop", "The train braking into a stop"),
    ("tube_idle", "The train standing at a stop"),
    ("tube_doors_open", "The train's doors opening"),
    ("tube_doors_close", "The train's door beeps, and the doors shutting"),
    ("tube_arrive", "A train coming in, from the platform"),
    ("tube_depart", "A train pulling out, from the platform"),
];
