//! 3D placement: where the listener is, where each sound is, and how that sounds in
//! headphones.
//!
//! Coordinates are in metres. x runs to the right, y runs forward (away from you when you
//! face north), z runs up. Yaw is the direction the listener faces, in radians: 0 faces
//! +y, and positive turns to the right.

use crate::atomic::{AB, AF32};

/// The listener: position and facing. Shared with the audio thread.
pub struct Listener {
    pub x: AF32,
    pub y: AF32,
    pub z: AF32,
    pub yaw: AF32,
}

impl Listener {
    pub fn new() -> Self {
        Listener { x: AF32::new(0.0), y: AF32::new(0.0), z: AF32::new(1.6), yaw: AF32::new(0.0) }
    }

    pub fn set(&self, x: f32, y: f32, z: f32, yaw: f32) {
        self.x.set(x);
        self.y.set(y);
        self.z.set(z);
        self.yaw.set(yaw);
    }
}

impl Default for Listener {
    fn default() -> Self {
        Self::new()
    }
}

/// Where a device is. While `spatial` is off, the device is heard as it renders itself,
/// as if you were standing at it (the MRI's bore and control room are like that).
pub struct Placement {
    pub spatial: AB,
    pub x: AF32,
    pub y: AF32,
    pub z: AF32,
    /// Extra gain, 0 to 1. 0 silences the device.
    pub gain: AF32,
}

impl Placement {
    pub fn new() -> Self {
        Placement { spatial: AB::new(false), x: AF32::new(0.0), y: AF32::new(0.0), z: AF32::new(1.0), gain: AF32::new(1.0) }
    }
}

impl Default for Placement {
    fn default() -> Self {
        Self::new()
    }
}

/// How a source at a position sounds to the listener.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Spot {
    pub left: f32,
    pub right: f32,
    /// One-pole low-pass coefficient, 0 for open, towards 1 for dull (sources behind you).
    pub dull: f32,
}

/// Distance at which a source plays at full level.
pub const NEAR_M: f32 = 1.0;
/// How far to one side a source is all the way over in one ear.
pub const PAN_SPREAD_M: f32 = 9.0;
/// Beyond this a source is silent.
pub const FAR_M: f32 = 60.0;

/// Equal-power pan by direction, inverse-distance level, and a duller sound from behind.
pub fn spot(listener: [f32; 4], src: [f32; 3], sr: f32) -> Spot {
    let [lx, ly, lz, yaw] = listener;
    let (dx, dy, dz) = (src[0] - lx, src[1] - ly, src[2] - lz);
    let dist = (dx * dx + dy * dy + dz * dz).sqrt();
    if dist >= FAR_M {
        return Spot { left: 0.0, right: 0.0, dull: 0.0 };
    }
    let (s, c) = yaw.sin_cos();
    // Facing (sin yaw, cos yaw); right of that is (cos yaw, -sin yaw).
    let front = dx * s + dy * c;
    let side = dx * c - dy * s;
    let flat = (front * front + side * side).sqrt();
    // Pan evenly by how far to the side it is, about 3 dB between the ears a metre, all the way
    // over at PAN_SPREAD_M. Panning by the angle put anything past 2 m nearly hard left or
    // right, so nothing could be only a little to one side (the user, 2026-12-25).
    let pan = if flat < 1e-3 { 0.0 } else { (side / PAN_SPREAD_M).clamp(-1.0, 1.0) };
    let angle = (pan + 1.0) * std::f32::consts::FRAC_PI_4;
    let level = (NEAR_M / dist.max(NEAR_M)).powf(1.1);
    // Fade to nothing over the last fifth of the range.
    let fade = ((FAR_M - dist) / (0.2 * FAR_M)).clamp(0.0, 1.0);
    let behind = if flat < 1e-3 { 0.0 } else { (-front / flat).clamp(0.0, 1.0) };
    let cutoff = 16000.0 - 12500.0 * behind;
    let dull = (-std::f32::consts::TAU * cutoff / sr).exp();
    let g = level * fade * (1.0 - 0.25 * behind);
    Spot { left: angle.cos() * g, right: angle.sin() * g, dull }
}

/// Places a stream of mono samples, gliding between positions so nothing clicks.
pub struct Panner {
    cur: Spot,
    lp: [f32; 2],
    fresh: bool,
}

impl Panner {
    pub fn new() -> Self {
        Panner { cur: Spot { left: 0.0, right: 0.0, dull: 0.0 }, lp: [0.0; 2], fresh: true }
    }

    /// Add `mono` (one sample per frame) into interleaved stereo `out`, at `target`.
    pub fn add(&mut self, mono: impl Iterator<Item = f32>, out: &mut [f32], target: Spot) {
        if self.fresh {
            self.cur = target;
            self.fresh = false;
        }
        let frames = out.len() / 2;
        let inv = 1.0 / frames.max(1) as f32;
        let (dl, dr) = ((target.left - self.cur.left) * inv, (target.right - self.cur.right) * inv);
        let a = target.dull;
        let (mut gl, mut gr) = (self.cur.left, self.cur.right);
        for (frame, x) in out.as_chunks_mut::<2>().0.iter_mut().zip(mono) {
            gl += dl;
            gr += dr;
            self.lp[0] = x + (self.lp[0] - x) * a;
            frame[0] += self.lp[0] * gl;
            self.lp[1] = x + (self.lp[1] - x) * a;
            frame[1] += self.lp[1] * gr;
        }
        self.cur = target;
    }
}

impl Default for Panner {
    fn default() -> Self {
        Self::new()
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    const AT_ORIGIN_FACING_NORTH: [f32; 4] = [0.0, 0.0, 1.6, 0.0];

    #[test]
    fn a_source_to_the_right_is_louder_on_the_right() {
        let s = spot(AT_ORIGIN_FACING_NORTH, [6.0, 0.0, 1.6], 48000.0);
        assert!(s.right > 3.0 * s.left, "{s:?}");
    }

    #[test]
    fn a_little_to_one_side_is_only_a_little_over() {
        let s = spot(AT_ORIGIN_FACING_NORTH, [1.0, 3.0, 1.6], 48000.0);
        assert!(s.right > s.left && s.right < 1.5 * s.left, "{s:?}");
        let far = spot(AT_ORIGIN_FACING_NORTH, [9.0, 3.0, 1.6], 48000.0);
        assert!(far.left < 0.01 * far.right, "{far:?}");
    }

    #[test]
    fn turning_round_swaps_the_sides() {
        let facing_south = [0.0, 0.0, 1.6, std::f32::consts::PI];
        let s = spot(facing_south, [6.0, 0.0, 1.6], 48000.0);
        assert!(s.left > 3.0 * s.right, "{s:?}");
    }

    #[test]
    fn farther_is_quieter_and_far_away_is_silent() {
        let near = spot(AT_ORIGIN_FACING_NORTH, [0.0, 2.0, 1.6], 48000.0);
        let far = spot(AT_ORIGIN_FACING_NORTH, [0.0, 10.0, 1.6], 48000.0);
        assert!(near.left > 4.0 * far.left);
        let gone = spot(AT_ORIGIN_FACING_NORTH, [0.0, 70.0, 1.6], 48000.0);
        assert_eq!(gone.left + gone.right, 0.0);
    }

    #[test]
    fn behind_is_duller_than_in_front() {
        let front = spot(AT_ORIGIN_FACING_NORTH, [0.0, 3.0, 1.6], 48000.0);
        let back = spot(AT_ORIGIN_FACING_NORTH, [0.0, -3.0, 1.6], 48000.0);
        assert!(back.dull > front.dull + 0.3, "front {front:?} back {back:?}");
    }
}
