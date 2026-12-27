//! What the school is made of, and how each material rings when something hits it.
//!
//! A hit is a contact force driving the object's vibration modes. Sheets (floors, locker
//! doors, glass) have the modes of a plate; pipes and rungs have those of a bar. How fast a
//! mode dies away follows from the material's loss factor. Where the hit lands decides how
//! strongly each mode sounds, which is why two taps on one locker differ.

use std::f32::consts::{PI, TAU};

use crate::synth::Rng;
use crate::SR;

pub enum Shape {
    /// A sheet: its lowest mode in Hz, and its proportions.
    Plate { f0: f32, aspect: f32 },
    /// A pipe or a rung: its lowest mode in Hz.
    Bar { f0: f32 },
}

pub struct Material {
    pub id: &'static str,
    pub name: &'static str,
    pub shape: Shape,
    /// The highest mode worth making, in Hz.
    pub top: f32,
    /// Loss factor: the share of a mode's energy lost each cycle. Steel rings, carpet doesn't.
    pub loss: f32,
    /// The longest any mode lasts, in seconds: what it is fixed to soaks up the rest.
    pub longest: f32,
    /// Below this many Hz it gives off little sound, however much it shakes: thin panels
    /// and pipes just slip through the air.
    pub thin: f32,
    /// How long a cane tip touches it, in seconds. Soft things touch for longer.
    pub touch: f32,
    /// The hard click of the surface itself: how much, and around what pitch.
    pub grit: f32,
    pub grit_hz: f32,
    /// How much of the cane's own shaft you hear.
    pub shaft: f32,
    /// How much a cane tip bounces: 0 for none.
    pub bounce: f32,
    /// Loose parts that rattle after a hit, like a locker door on its latch.
    pub rattle: f32,
    /// How loud a normal tap is, 0 to 1.
    pub level: f32,
    /// Metres between joints the cane tip ticks over in a sweep, or 0 for a smooth surface.
    pub joint: f32,
    /// Whether you can walk or climb on it.
    pub walk: bool,
}

pub const MATERIALS: [Material; 11] = [
    Material {
        id: "tile", name: "Hallway tile",
        shape: Shape::Plate { f0: 620.0, aspect: 0.93 },
        top: 9000.0, loss: 0.09, longest: 0.02, thin: 0.0, touch: 0.00035, grit: 0.55, grit_hz: 4200.0,
        shaft: 0.3, bounce: 0.16, rattle: 0.0, level: 0.55, joint: 0.305, walk: true,
    },
    Material {
        id: "wood", name: "Gym floor",
        shape: Shape::Plate { f0: 105.0, aspect: 0.62 },
        top: 3200.0, loss: 0.035, longest: 0.06, thin: 170.0, touch: 0.0007, grit: 0.35, grit_hz: 2100.0,
        shaft: 0.2, bounce: 0.12, rattle: 0.0, level: 0.6, joint: 0.057, walk: true,
    },
    Material {
        id: "concrete", name: "Concrete",
        shape: Shape::Plate { f0: 1100.0, aspect: 0.81 },
        top: 7000.0, loss: 0.16, longest: 0.008, thin: 0.0, touch: 0.0003, grit: 0.8, grit_hz: 3000.0,
        shaft: 0.35, bounce: 0.2, rattle: 0.0, level: 0.5, joint: 1.2, walk: true,
    },
    Material {
        id: "asphalt", name: "Road",
        shape: Shape::Plate { f0: 640.0, aspect: 0.77 },
        top: 4200.0, loss: 0.22, longest: 0.007, thin: 0.0, touch: 0.0006, grit: 0.7, grit_hz: 1700.0,
        shaft: 0.3, bounce: 0.1, rattle: 0.0, level: 0.45, joint: 0.0, walk: true,
    },
    Material {
        id: "carpet", name: "Carpet",
        shape: Shape::Plate { f0: 130.0, aspect: 0.7 },
        top: 1100.0, loss: 0.3, longest: 0.02, thin: 0.0, touch: 0.0028, grit: 0.12, grit_hz: 900.0,
        shaft: 0.1, bounce: 0.0, rattle: 0.0, level: 0.32, joint: 0.0, walk: true,
    },
    Material {
        id: "locker", name: "Locker",
        shape: Shape::Plate { f0: 41.0, aspect: 0.36 },
        top: 5200.0, loss: 0.0055, longest: 0.32, thin: 650.0, touch: 0.0006, grit: 0.12, grit_hz: 3600.0,
        shaft: 0.15, bounce: 0.1, rattle: 0.35, level: 0.75, joint: 0.305, walk: false,
    },
    Material {
        id: "ladder", name: "Metal ladder",
        shape: Shape::Bar { f0: 385.0 },
        top: 12000.0, loss: 0.0011, longest: 0.55, thin: 900.0, touch: 0.00025, grit: 0.15, grit_hz: 5200.0,
        shaft: 0.25, bounce: 0.18, rattle: 0.06, level: 0.6, joint: 0.0, walk: true,
    },
    Material {
        id: "glass", name: "Glass door",
        shape: Shape::Plate { f0: 118.0, aspect: 0.47 },
        top: 7500.0, loss: 0.013, longest: 0.085, thin: 600.0, touch: 0.0003, grit: 0.18, grit_hz: 5600.0,
        shaft: 0.22, bounce: 0.12, rattle: 0.0, level: 0.55, joint: 0.0, walk: false,
    },
    Material {
        // The bathrooms' floor (the user, 2026-12-26): softer and duller than tile, no joints.
        // Upstairs (the user, 2026-12-26): the same tile to the cane, its own recorded steps.
        id: "tile2", name: "Hallway tile",
        shape: Shape::Plate { f0: 620.0, aspect: 0.93 },
        top: 9000.0, loss: 0.09, longest: 0.02, thin: 0.0, touch: 0.00035, grit: 0.55, grit_hz: 4200.0,
        shaft: 0.3, bounce: 0.16, rattle: 0.0, level: 0.55, joint: 0.305, walk: true,
    },
    Material {
        // The school's stairs (the user, 2026-12-26): concrete treads, climbed like a ladder.
        id: "stairs", name: "Stairs",
        shape: Shape::Plate { f0: 900.0, aspect: 0.8 },
        top: 7000.0, loss: 0.15, longest: 0.01, thin: 0.0, touch: 0.0003, grit: 0.7, grit_hz: 3200.0,
        shaft: 0.3, bounce: 0.18, rattle: 0.0, level: 0.5, joint: 0.3, walk: true,
    },
    Material {
        id: "linoleum", name: "Linoleum",
        shape: Shape::Plate { f0: 380.0, aspect: 0.88 },
        top: 5000.0, loss: 0.14, longest: 0.012, thin: 0.0, touch: 0.0008, grit: 0.3, grit_hz: 2600.0,
        shaft: 0.25, bounce: 0.1, rattle: 0.0, level: 0.45, joint: 0.0, walk: true,
    },
];

pub fn find(id: &str) -> Option<&'static Material> {
    MATERIALS.iter().find(|m| m.id == id)
}

/// A bar's modes, as multiples of its lowest.
pub const BAR: [f32; 9] = [1.0, 2.757, 5.404, 8.933, 13.34, 18.64, 24.81, 31.87, 39.81];

/// How long a mode at `f` takes to fall to 1/e.
pub fn decay(f: f32, loss: f32, longest: f32) -> f32 {
    1.0 / (PI * f * loss + 1.0 / longest)
}

/// How many modes are done side by side.
const N: usize = 8;

/// Run a force through a set of modes: (Hz, decay, gain).
///
/// Each mode is a point going round a shrinking circle. Many are done side by side, in vector
/// instructions: a locker has hundreds, and a tap has to be ready the moment the key goes down.
pub fn drive(modes: &[(f32, f32, f32)], force: &[f32], seconds: f32) -> Vec<f32> {
    #[cfg(target_arch = "x86_64")]
    if std::arch::is_x86_feature_detected!("avx2") {
        // SAFETY: the processor has just said it has it.
        return unsafe { drive_avx2(modes, force, seconds) };
    }
    drive_with(modes, force, seconds)
}

/// The same code, compiled for vectors twice as wide.
#[cfg(target_arch = "x86_64")]
#[target_feature(enable = "avx2")]
unsafe fn drive_avx2(modes: &[(f32, f32, f32)], force: &[f32], seconds: f32) -> Vec<f32> {
    drive_with(modes, force, seconds)
}

#[inline(always)]
fn drive_with(modes: &[(f32, f32, f32)], force: &[f32], seconds: f32) -> Vec<f32> {
    let n = ((seconds * SR) as usize).max(force.len());
    let mut out = vec![0.0f32; n];
    let mut modes: Vec<_> = modes.iter().copied().filter(|m| m.0 < SR * 0.45).collect();
    // Modes that last about as long go together, so short ones can stop early.
    modes.sort_by(|a, b| b.1.total_cmp(&a.1));
    let mut rest = &modes[..];
    while !rest.is_empty() {
        let (now, later) = rest.split_at(rest.len().min(if rest.len() > 2 * N { 4 * N } else if rest.len() > N { 2 * N } else { N }));
        match now.len().div_ceil(N) {
            1 => together::<1>(now, force, &mut out),
            2 => together::<2>(now, force, &mut out),
            _ => together::<4>(now, force, &mut out),
        }
        rest = later;
    }
    out
}

/// Add up to `G` lots of `N` modes into `out`, the longest-lasting first.
#[inline(always)]
fn together<const G: usize>(modes: &[(f32, f32, f32)], force: &[f32], out: &mut [f32]) {
    let zero = [[0.0f32; N]; G];
    let (mut x, mut y, mut c, mut s, mut g) = (zero, zero, zero, zero, zero);
    for (k, &(f, d, gain)) in modes.iter().enumerate() {
        let w = TAU as f64 * f as f64 / SR as f64;
        let shrink = (-1.0 / (d.max(1e-4) as f64 * SR as f64)).exp();
        c[k / N][k % N] = (w.cos() * shrink) as f32;
        s[k / N][k % N] = (w.sin() * shrink) as f32;
        g[k / N][k % N] = gain;
    }
    // Nothing is left to hear after nine decays.
    let last = (force.len() + (modes[0].1 * 9.0 * SR) as usize).min(out.len());
    for (b, block) in out[..last].chunks_mut(64).enumerate() {
        for (i, o) in block.iter_mut().enumerate() {
            let push = force.get(64 * b + i).copied().unwrap_or(0.0);
            // Each lane keeps its own sum until the end: adding the modes up one after
            // another took longer than everything else put together.
            let mut sum = [0.0f32; N];
            for j in 0..G {
                for k in 0..N {
                    let nx = c[j][k] * x[j][k] - s[j][k] * y[j][k] + push * g[j][k];
                    y[j][k] = s[j][k] * x[j][k] + c[j][k] * y[j][k];
                    x[j][k] = nx;
                    sum[k] += y[j][k];
                }
            }
            *o += ((sum[0] + sum[4]) + (sum[1] + sum[5])) + ((sum[2] + sum[6]) + (sum[3] + sum[7]));
        }
        // Between the hits of a scrape a mode can shrink to almost nothing, and numbers that
        // small are many times slower to work with.
        for j in 0..G {
            for k in 0..N {
                if x[j][k].abs() + y[j][k].abs() < 1e-15 {
                    (x[j][k], y[j][k]) = (0.0, 0.0);
                }
            }
        }
    }
}

impl Material {
    /// The modes as a hit somewhere on it finds them.
    fn modes(&self, rng: &mut Rng) -> Vec<(f32, f32, f32)> {
        let mut out = Vec::new();
        let (px, py) = (rng.range(0.12, 0.88), rng.range(0.12, 0.88));
        let mut add = |f: f32, g: f32| {
            if f < self.top {
                out.push((f, decay(f, self.loss, self.longest), g * f / (f + self.thin)));
            }
        };
        match self.shape {
            Shape::Plate { f0, aspect } => {
                for m in 1..=14 {
                    for n in 1..=24 {
                        let (m, n) = (m as f32, n as f32);
                        let f = f0 * (m * m + aspect * aspect * n * n) / (1.0 + aspect * aspect);
                        add(f, (PI * m * px).sin() * (PI * n * py).sin());
                    }
                }
            }
            Shape::Bar { f0 } => {
                for (i, r) in BAR.iter().enumerate() {
                    // A round pipe has each mode twice, a hair apart, so it beats a little.
                    let g = (PI * (i + 1) as f32 * px).sin();
                    add(f0 * r, g);
                    add(f0 * r * 1.0035, g * 0.6);
                }
            }
        }
        out
    }

    /// The object's own sound when this force hits it, with its loudest sample at 1.
    pub fn ring(&self, force: &[f32], rng: &mut Rng) -> Vec<f32> {
        let seconds = force.len() as f32 / SR + (self.longest * 7.0).min(1.8);
        let mut out = drive(&self.modes(rng), force, seconds);
        crate::synth::set_peak(&mut out, 1.0);
        out
    }

    /// The hard click of the surface itself: a few high resonances, gone in a few
    /// milliseconds. No noise.
    pub fn crunch(&self, force: &[f32], rng: &mut Rng) -> Vec<f32> {
        let modes: Vec<_> = [0.62, 1.0, 1.47, 2.2, 3.1]
            .iter()
            .map(|r| (self.grit_hz * r * rng.range(0.94, 1.06), 0.0028 / r, rng.range(0.6, 1.0)))
            .collect();
        let mut out = drive(&modes, force, force.len() as f32 / SR + 0.02);
        crate::synth::set_peak(&mut out, 1.0);
        out
    }
}
