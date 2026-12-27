//! Footsteps: a heel, the foot rolling, then the toe, in different shoes on every floor.

use crate::material::{drive, Material};
use crate::synth::{chatter, contact, mix, samples, set_peak, trim, Rng};

pub struct Shoe {
    pub id: &'static str,
    pub name: &'static str,
    /// How long the heel takes to land, in seconds. Rubber is slow and dull.
    heel: f32,
    toe: f32,
    /// How much floor, sole noise and body weight you hear.
    ring: f32,
    crunch: f32,
    thud: f32,
    scuff: f32,
}

pub const SHOES: [Shoe; 3] = [
    Shoe { id: "sneakers", name: "Sneakers", heel: 0.0026, toe: 0.0038, ring: 0.8, crunch: 0.1, thud: 0.6, scuff: 0.14 },
    Shoe { id: "dress", name: "Principal's hard shoes", heel: 0.0004, toe: 0.0009, ring: 1.0, crunch: 1.4, thud: 0.2, scuff: 0.07 },
    Shoe { id: "boots", name: "Janitor's boots", heel: 0.0016, toe: 0.003, ring: 0.8, crunch: 0.32, thud: 0.8, scuff: 0.18 },
];

pub fn find(id: &str) -> Option<&'static Shoe> {
    SHOES.iter().find(|s| s.id == id)
}

/// One footstep. `effort` is 0 to 1: about 0.15 sneaking, 0.5 walking, 1 running.
pub fn step(m: &Material, shoe: &Shoe, effort: f32, rng: &mut Rng) -> Vec<f32> {
    let effort = effort.clamp(0.05, 1.0);
    let roll = (0.15 - 0.085 * effort) * rng.range(0.9, 1.1);
    // Sneaking puts the foot down slowly; running slaps it down.
    let slow = 1.7 - effort;
    let mut force = Vec::new();
    let toe = rng.range(0.35, 0.6);
    contact(&mut force, 0.0, (shoe.heel * slow + 0.5 * m.touch) * rng.range(0.85, 1.15), 1.0);
    contact(&mut force, roll, (shoe.toe * slow + 0.5 * m.touch) * rng.range(0.85, 1.15), toe);
    // The hard edge of the heel and sole meet the floor first, in an instant.
    let mut edge = Vec::new();
    contact(&mut edge, 0.0, m.touch, 1.0);
    contact(&mut edge, roll, m.touch, toe);

    // The weight behind it, through the leg and into the floor.
    let low = rng.range(68.0, 88.0);
    let mut out = drive(&[(low, 0.022, 1.0), (low * 1.9, 0.014, 1.0), (low * 3.3, 0.009, 1.1), (low * 5.6, 0.006, 1.0)], &force, roll + 0.2);
    set_peak(&mut out, shoe.thud);
    mix(&mut out, &m.ring(&force, rng), 0.0, shoe.ring);
    mix(&mut out, &m.crunch(&edge, rng), 0.0, shoe.crunch * (0.4 + m.grit));

    // Bits of dirt under the sole, each a tiny hit as the foot rolls over it.
    let long = roll + 0.04;
    let grains = chatter(rng, long, 0.0005, |t| 130.0 * t / long, |t| t / long);
    let mut scuff = m.crunch(&grains, rng);
    mix(&mut scuff, &m.ring(&grains, rng), 0.0, 0.5);
    set_peak(&mut scuff, 1.0);
    mix(&mut out, &scuff, 0.01, shoe.scuff);
    set_peak(&mut out, 1.0);

    // Quieter floors make quieter steps, but never silent ones.
    let level = (0.12 + 0.6 * effort) * (0.45 + 0.75 * m.level) * rng.range(0.88, 1.05);
    set_peak(&mut out, level.min(0.95));
    trim(&mut out);
    out
}

/// Seconds between steps at this effort: 250 ms walking and 150 ms running (the user,
/// 2026-12-26), sneaking a little slower than walking.
pub fn pace(effort: f32) -> f32 {
    0.75 - 0.45 * effort.clamp(0.0, 1.0)
}

/// The longest a step can last, for tests.
pub fn longest() -> usize {
    samples(2.5)
}
