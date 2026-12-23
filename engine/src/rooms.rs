//! What a room sounds like when nobody is doing anything: fans, motors, ballasts, compressors.
//! They're all turning at some speed, so each is a train of pushes into sheet metal and ducts,
//! never a hiss. Every one is a loop that meets its own beginning.

use std::f32::consts::{PI, TAU};

use crate::material::drive;
use crate::synth::{contact, samples, set_peak, Rng};
use crate::SR;

/// Seconds in a loop. Everything in it goes round a whole number of times.
pub const LONG: f32 = 8.0;

type Modes<'a> = &'a [(f32, f32, f32)];

/// Ring these modes and lay whatever is still sounding at the end over the start.
fn ring(out: &mut [f32], force: &[f32], modes: Modes, level: f32) {
    let x = drive(modes, force, LONG + 1.0);
    let mut round = vec![0.0; out.len()];
    for (i, s) in x.iter().enumerate() {
        round[i % out.len()] += s;
    }
    let mean = round.iter().sum::<f32>() / round.len() as f32;
    round.iter_mut().for_each(|s| *s -= mean);
    set_peak(&mut round, level);
    for (o, s) in out.iter_mut().zip(&round) {
        *o += s;
    }
}

/// Something turning: `hz` pushes a second, each blade or pole a little different from the next.
/// `sway` is how much it swells and sinks, twice in a loop.
fn motor(out: &mut [f32], rng: &mut Rng, hz: f32, touch: f32, blades: &[f32], sway: f32, modes: Modes, level: f32) {
    let count = (hz * LONG).round() as usize;
    let phase = rng.range(0.0, TAU);
    let mut force = Vec::new();
    for k in 0..count {
        let t = k as f32 * LONG / count as f32;
        let swell = 1.0 - sway * (0.5 + 0.5 * (TAU * 2.0 * t / LONG + phase).sin());
        contact(&mut force, t, touch, blades[k % blades.len()] * swell * rng.range(0.95, 1.0));
    }
    ring(out, &force, modes, level);
}

/// A loose grille, ticking against its screws now and then.
fn rattle(out: &mut [f32], rng: &mut Rng, bursts: usize, modes: Modes, level: f32) {
    let mut force = Vec::new();
    for _ in 0..bursts {
        let at = rng.range(0.1, LONG - 0.6);
        for k in 0..rng.range(3.0, 9.0) as usize {
            contact(&mut force, at + 0.045 * k as f32 + rng.range(0.0, 0.006), 0.0005, rng.range(0.3, 1.0));
        }
    }
    ring(out, &force, modes, level);
}

/// Single small things at even times: a clock, a drip.
fn every(out: &mut [f32], rng: &mut Rng, count: usize, touch: f32, modes: Modes, level: f32) {
    let mut force = Vec::new();
    for k in 0..count {
        contact(&mut force, (k as f32 + 0.5) * LONG / count as f32, touch, if k % 2 == 0 { 1.0 } else { 0.8 } * rng.range(0.9, 1.0));
    }
    ring(out, &force, modes, level);
}

/// Crickets: each rubs out three or four quick pulses, and waits.
fn crickets(out: &mut [f32], rng: &mut Rng, level: f32) {
    let n = out.len();
    for (hz, chirps) in [(4150.0, 13), (4480.0, 17), (3890.0, 11)] {
        let loud = rng.range(0.4, 1.0);
        for c in 0..chirps {
            let at = c as f32 * LONG / chirps as f32;
            for p in 0..3 {
                let start = samples(at + 0.042 * p as f32);
                let long = samples(0.024);
                for i in 0..long {
                    let u = i as f32 / long as f32;
                    out[(start + i) % n] += level * loud * (PI * u).sin().powi(2) * (TAU * hz * i as f32 / SR).sin();
                }
            }
        }
    }
}

const LIGHTS: Modes = &[(120.0, 0.04, 0.5), (240.0, 0.03, 1.0), (480.0, 0.01, 0.5), (1320.0, 0.003, 0.35)];
const DUCT: Modes = &[(43.0, 0.08, 1.0), (86.0, 0.05, 1.0), (172.0, 0.03, 0.7), (258.0, 0.015, 0.45), (415.0, 0.008, 0.25)];
const TIN: Modes = &[(890.0, 0.012, 1.0), (1530.0, 0.01, 0.8), (2470.0, 0.007, 0.6), (3900.0, 0.004, 0.4)];
const COOLER: Modes = &[(60.0, 0.06, 1.0), (120.0, 0.05, 0.9), (180.0, 0.03, 0.4), (360.0, 0.015, 0.3)];

pub const NAMES: [&str; 12] = ["hallway", "classroom", "bathroom", "office", "cafeteria", "music", "house", "street", "night", "chicken", "guitar", "gym"];

/// The sound of an empty room, to loop.
pub fn tone(name: &str, rng: &mut Rng) -> Option<Vec<f32>> {
    let mut x = vec![0.0; samples(LONG)];
    let o = &mut x;
    match name {
        "hallway" => {
            motor(o, rng, 120.0, 0.0007, &[1.0, 0.8], 0.1, LIGHTS, 0.3);
            motor(o, rng, 43.0, 0.007, &[1.0, 0.7, 0.9], 0.3, DUCT, 0.6);
        }
        // The air conditioner: a big slow fan above the ceiling, its compressor, and the vent.
        "classroom" => {
            motor(o, rng, 86.0, 0.004, &[1.0, 0.75, 0.95, 0.7], 0.3, DUCT, 0.8);
            motor(o, rng, 60.0, 0.004, &[1.0], 0.15, COOLER, 0.35);
            motor(o, rng, 120.0, 0.0006, &[1.0, 0.85], 0.0, LIGHTS, 0.14);
            rattle(o, rng, 4, TIN, 0.12);
        }
        // An exhaust fan from 1974, humming at 60 Hz, with one bent blade that just touches something.
        "bathroom" => {
            let housing = [(60.0, 0.06, 1.0), (120.0, 0.05, 0.9), (180.0, 0.03, 0.55), (240.0, 0.025, 0.4), (360.0, 0.015, 0.25), (600.0, 0.008, 0.12)];
            motor(o, rng, 60.0, 0.003, &[1.0], 0.12, &housing, 0.8);
            motor(o, rng, 15.0, 0.0008, &[1.0, 0.7], 0.6, TIN, 0.08);
            rattle(o, rng, 4, TIN, 0.1);
            every(o, rng, 5, 0.0012, &[(1180.0, 0.03, 1.0), (1870.0, 0.018, 0.6)], 0.14);
        }
        "office" => {
            motor(o, rng, 98.0, 0.003, &[1.0, 0.8, 0.9], 0.25, DUCT, 0.6);
            motor(o, rng, 60.0, 0.004, &[1.0], 0.1, COOLER, 0.4);
            // Her computer's fan.
            motor(o, rng, 294.0, 0.0008, &[1.0, 0.8, 0.9, 0.7, 0.85], 0.1, &[(294.0, 0.02, 1.0), (588.0, 0.01, 0.6), (1470.0, 0.003, 0.3)], 0.16);
            rattle(o, rng, 5, TIN, 0.12);
        }
        // Two milk coolers that don't agree, so they beat.
        "cafeteria" => {
            motor(o, rng, 59.0, 0.004, &[1.0], 0.2, COOLER, 0.6);
            motor(o, rng, 60.25, 0.004, &[1.0], 0.2, COOLER, 0.6);
            motor(o, rng, 43.0, 0.007, &[1.0, 0.7, 0.9], 0.3, DUCT, 0.5);
        }
        "music" => {
            motor(o, rng, 72.0, 0.005, &[1.0, 0.8, 0.9, 0.85], 0.3, DUCT, 0.6);
            // An amplifier somebody left on.
            motor(o, rng, 60.0, 0.0009, &[1.0], 0.0, &[(60.0, 0.05, 0.7), (180.0, 0.03, 1.0), (300.0, 0.02, 0.6), (540.0, 0.01, 0.3)], 0.25);
        }
        // The fridge, and the kitchen clock.
        "house" => {
            motor(o, rng, 60.0, 0.0045, &[1.0, 0.9], 0.15, COOLER, 0.6);
            every(o, rng, 8, 0.0004, &[(1900.0, 0.006, 1.0), (3300.0, 0.004, 0.7), (640.0, 0.006, 0.5)], 0.2);
        }
        // A transformer on a pole, and a road a long way off.
        "street" | "night" => {
            motor(o, rng, 120.0, 0.0012, &[1.0, 0.9], 0.2, &[(120.0, 0.06, 1.0), (240.0, 0.04, 0.6), (360.0, 0.02, 0.3)], 0.3);
            motor(o, rng, 37.0, 0.01, &[1.0, 0.6, 0.8, 0.7, 0.9], 0.7, &[(37.0, 0.06, 1.0), (74.0, 0.05, 0.8), (111.0, 0.03, 0.5)], 0.55);
            if name == "night" {
                crickets(o, rng, 0.14);
            }
        }
        // The hood over the fryers, a cooler, and a fryer that's done.
        "chicken" => {
            motor(o, rng, 104.0, 0.003, &[1.0, 0.8, 0.95, 0.75], 0.2, DUCT, 0.7);
            motor(o, rng, 60.0, 0.004, &[1.0], 0.2, COOLER, 0.4);
            for k in 0..3 {
                let (start, long) = (samples(5.0 + 0.4 * k as f32), samples(0.16));
                for i in 0..long {
                    let u = i as f32 / long as f32;
                    o[start + i] += 0.07 * (u * 20.0).min(1.0) * ((1.0 - u) * 20.0).min(1.0) * (TAU * 2050.0 * i as f32 / SR).sin();
                }
            }
        }
        // Forty amplifiers, all switched on.
        "guitar" => {
            motor(o, rng, 86.0, 0.004, &[1.0, 0.75, 0.95, 0.7], 0.3, DUCT, 0.6);
            motor(o, rng, 60.0, 0.0006, &[1.0], 0.0, &[(120.0, 0.05, 1.0), (180.0, 0.03, 1.0), (360.0, 0.02, 0.7), (900.0, 0.006, 0.4)], 0.4);
        }
        // Two blowers up in the roof that don't quite agree, and a row of old lamps in cages.
        "gym" => {
            motor(o, rng, 38.0, 0.008, &[1.0, 0.7, 0.9], 0.35, DUCT, 0.6);
            motor(o, rng, 38.75, 0.008, &[1.0, 0.8], 0.2, DUCT, 0.45);
            motor(o, rng, 120.0, 0.0008, &[1.0, 0.7], 0.05, LIGHTS, 0.3);
        }
        _ => return None,
    }
    set_peak(&mut x, 0.7);
    Some(x)
}
