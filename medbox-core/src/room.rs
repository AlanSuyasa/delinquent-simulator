//! The room you are standing in: a reverb on everything placed in the world.
//!
//! Only world sounds go through it: placed devices, footsteps, doors, people talking face
//! to face. Interface sounds (menus, the Vocera badge) and devices heard straight (the
//! soundbench) stay dry.
//!
//! A stereo Schroeder-Moorer reverb, the Freeverb layout: eight damped combs in parallel and
//! four allpasses in series on each side, the right side's delays a little longer so the
//! two sides differ. The delay lines are long enough for the biggest room, and the room's
//! size just uses less of them, so changing rooms never allocates on the audio thread.

use crate::atomic::AF32;
use crate::dsp::Biquad;

/// What the room sounds like, shared with the audio thread.
pub struct RoomParams {
    /// How big the room is: 0.3 a cupboard, 1 a big room, 2 a long hall.
    pub size: AF32,
    /// Seconds for the reverb to die away by 60 dB (RT60).
    pub decay: AF32,
    /// How much the walls soak up the highs, 0 bright tile to 1 soft furnishing.
    pub damp: AF32,
    /// How much reverb, 0 for none (the reverb is then skipped altogether).
    pub wet: AF32,
    /// Milliseconds before the first reflection.
    pub predelay_ms: AF32,
}

impl RoomParams {
    pub fn new() -> Self {
        RoomParams {
            size: AF32::new(1.0),
            decay: AF32::new(0.8),
            damp: AF32::new(0.4),
            wet: AF32::new(0.0),
            predelay_ms: AF32::new(10.0),
        }
    }
}

impl Default for RoomParams {
    fn default() -> Self {
        Self::new()
    }
}

/// Freeverb's delay lengths, in samples at 44.1 kHz.
const COMBS: [usize; 8] = [1116, 1188, 1277, 1356, 1422, 1491, 1557, 1617];
const ALLPASSES: [usize; 4] = [556, 441, 341, 225];
const SPREAD: usize = 23;
const MAX_SIZE: f32 = 2.2;
const MIN_SIZE: f32 = 0.2;
const MAX_PREDELAY_MS: f32 = 80.0;

struct Line {
    buf: Vec<f32>,
    len: usize,
    idx: usize,
}

impl Line {
    fn new(max: usize) -> Self {
        Line { buf: vec![0.0; max.max(2)], len: max.max(2), idx: 0 }
    }

    fn set_len(&mut self, len: usize) {
        let len = len.clamp(2, self.buf.len());
        if len != self.len {
            self.len = len;
            if self.idx >= len {
                self.idx = 0;
            }
        }
    }
}

struct Comb {
    line: Line,
    store: f32,
    fb: f32,
}

impl Comb {
    #[inline]
    fn process(&mut self, x: f32, damp: f32) -> f32 {
        let l = &mut self.line;
        let out = l.buf[l.idx];
        self.store = out * (1.0 - damp) + self.store * damp;
        l.buf[l.idx] = x + self.store * self.fb;
        l.idx += 1;
        if l.idx >= l.len {
            l.idx = 0;
        }
        out
    }
}

struct Allpass {
    line: Line,
}

impl Allpass {
    #[inline]
    fn process(&mut self, x: f32) -> f32 {
        let l = &mut self.line;
        let b = l.buf[l.idx];
        l.buf[l.idx] = x + b * 0.5;
        l.idx += 1;
        if l.idx >= l.len {
            l.idx = 0;
        }
        b - x
    }
}

pub struct RoomReverb {
    sr: f32,
    combs: [Vec<Comb>; 2],
    aps: [Vec<Allpass>; 2],
    pre: Line,
    /// Keeps rumble out of the reverb, so big rooms don't boom.
    low_cut: Biquad,
    /// The last settings the delay lengths were worked out for.
    shape: (f32, f32),
    /// Glides the wet level, so changing rooms doesn't click.
    wet: f32,
    /// Blocks of silence since the input stopped: the tail is let ring out, then skipped.
    quiet: u32,
}

impl RoomReverb {
    pub fn new(sr: f64) -> Self {
        let sr = sr as f32;
        let scale = sr / 44_100.0;
        let max = |n: usize, extra: usize| ((n + extra) as f32 * scale * MAX_SIZE) as usize + 1;
        let side = |extra: usize| -> (Vec<Comb>, Vec<Allpass>) {
            (
                COMBS.iter().map(|&n| Comb { line: Line::new(max(n, extra)), store: 0.0, fb: 0.0 }).collect(),
                ALLPASSES.iter().map(|&n| Allpass { line: Line::new(max(n, extra)) }).collect(),
            )
        };
        let (cl, al) = side(0);
        let (cr, ar) = side(SPREAD);
        let mut r = RoomReverb {
            sr,
            combs: [cl, cr],
            aps: [al, ar],
            pre: Line::new((MAX_PREDELAY_MS * 0.001 * sr) as usize + 2),
            low_cut: Biquad::new_highpass(sr as f64, 160.0, 0.707),
            shape: (-1.0, -1.0),
            wet: 0.0,
            quiet: u32::MAX,
        };
        r.reshape(1.0, 0.8);
        r
    }

    fn reshape(&mut self, size: f32, decay: f32) {
        let size = size.clamp(MIN_SIZE, MAX_SIZE);
        let decay = decay.clamp(0.1, 10.0);
        if self.shape == (size, decay) {
            return;
        }
        self.shape = (size, decay);
        let scale = self.sr / 44_100.0 * size;
        for (c, side) in self.combs.iter_mut().enumerate() {
            let extra = if c == 0 { 0 } else { SPREAD };
            for (comb, &n) in side.iter_mut().zip(&COMBS) {
                let len = ((n + extra) as f32 * scale) as usize;
                comb.line.set_len(len);
                // Feedback for the decay time: each trip round the loop loses len/(T60*sr)
                // of the 60 dB.
                comb.fb = 10f32.powf(-3.0 * comb.line.len as f32 / (decay * self.sr)).min(0.98);
            }
        }
        for (c, side) in self.aps.iter_mut().enumerate() {
            let extra = if c == 0 { 0 } else { SPREAD };
            for (ap, &n) in side.iter_mut().zip(&ALLPASSES) {
                ap.line.set_len(((n + extra) as f32 * scale) as usize);
            }
        }
    }

    /// Add the room's reverb of `input` (interleaved stereo) into `out`.
    pub fn process(&mut self, input: &[f32], out: &mut [f32], p: &RoomParams) {
        let target = p.wet.get().clamp(0.0, 1.0);
        let frames = input.len() / 2;
        let silent_in = input.iter().all(|s| s.abs() < 1e-7);
        if silent_in {
            self.quiet = self.quiet.saturating_add(1);
        } else {
            self.quiet = 0;
        }
        // Nothing to add: no reverb in this room, or the tail has long since died away.
        let tail_blocks = ((p.decay.get().max(0.1) * 1.2 * self.sr) as usize / frames.max(1)) as u32 + 2;
        if (target <= 0.0 && self.wet <= 1e-4) || self.quiet > tail_blocks {
            self.wet = target;
            return;
        }
        self.reshape(p.size.get(), p.decay.get());
        self.pre.set_len((p.predelay_ms.get().clamp(0.0, MAX_PREDELAY_MS) * 0.001 * self.sr) as usize + 1);
        let damp = p.damp.get().clamp(0.0, 0.95);
        let step = (target - self.wet) / frames.max(1) as f32;
        // The combs add up eight copies; this keeps the reverb's level near the dry sound's.
        let gain = 0.06;
        for (i, o) in out.as_chunks_mut::<2>().0.iter_mut().enumerate().take(frames) {
            self.wet += step;
            let x = (input[2 * i] + input[2 * i + 1]) * 0.5;
            let x = self.low_cut.process(x) * gain;
            let pre = &mut self.pre;
            let delayed = pre.buf[pre.idx];
            pre.buf[pre.idx] = x;
            pre.idx += 1;
            if pre.idx >= pre.len {
                pre.idx = 0;
            }
            for c in 0..2 {
                let mut y = 0.0;
                for comb in &mut self.combs[c] {
                    y += comb.process(delayed, damp);
                }
                for ap in &mut self.aps[c] {
                    y = ap.process(y);
                }
                o[c] += y * self.wet;
            }
        }
        self.wet = target;
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn energy(buf: &[f32]) -> f32 {
        buf.iter().map(|s| s * s).sum()
    }

    fn click_then_silence(p: &RoomParams, blocks: usize) -> Vec<f32> {
        let mut r = RoomReverb::new(48_000.0);
        let mut tail = Vec::new();
        for b in 0..blocks {
            let mut input = vec![0.0f32; 960];
            if b == 0 {
                for s in input.iter_mut().take(96) {
                    *s = 0.8;
                }
            }
            let mut out = vec![0.0f32; 960];
            r.process(&input, &mut out, p);
            tail.extend(out);
        }
        tail
    }

    #[test]
    fn no_reverb_adds_nothing() {
        let p = RoomParams::new();
        let tail = click_then_silence(&p, 20);
        assert!(tail.iter().all(|&s| s == 0.0));
    }

    #[test]
    fn a_click_rings_on_and_dies_away() {
        let p = RoomParams::new();
        p.wet.set(0.5);
        p.decay.set(1.0);
        let tail = click_then_silence(&p, 150); // three seconds
        let block = |b: usize| energy(&tail[b * 960..(b + 1) * 960]);
        let early: f32 = (2..10).map(block).sum();
        let late: f32 = (90..98).map(block).sum();
        assert!(early > 1e-4, "it rings: {early}");
        assert!(late < early * 1e-3, "and dies away: early {early} late {late}");
        assert!(tail.iter().all(|s| s.abs() < 1.0), "never runs away");
    }

    #[test]
    fn a_longer_decay_rings_longer() {
        let short = RoomParams::new();
        short.wet.set(0.5);
        short.decay.set(0.4);
        let long = RoomParams::new();
        long.wet.set(0.5);
        long.decay.set(2.0);
        let at = |t: &[f32]| energy(&t[40 * 960..50 * 960]);
        assert!(at(&click_then_silence(&long, 60)) > 20.0 * at(&click_then_silence(&short, 60)));
    }

    #[test]
    fn the_two_sides_differ() {
        let p = RoomParams::new();
        p.wet.set(0.5);
        let tail = click_then_silence(&p, 20);
        let f = tail.as_chunks::<2>().0;
        let diff: f32 = f.iter().map(|x| (x[0] - x[1]).abs()).sum();
        assert!(diff > 0.01, "stereo: {diff}");
    }
}
