//! Everything you hear, swimming: the pitch of the world sways, its top end comes and goes,
//! and it trails an echo of itself. For a listener who isn't quite with it.
//!
//! At 0 it does nothing at all, to the last bit.

use std::f32::consts::TAU;

/// Seconds of sound it remembers.
const MEMORY: f32 = 0.5;
/// How fast the two sways and the tone go round, in Hz.
const RATES: [f32; 3] = [0.31, 0.83, 0.13];

pub struct Swim {
    sr: f32,
    past: [Vec<f32>; 2],
    at: usize,
    amount: f32,
    phase: [f32; 3],
    tone: [f32; 2],
    trail: [f32; 2],
}

impl Swim {
    pub fn new(sr: f64) -> Self {
        let sr = sr as f32;
        let n = (sr * MEMORY) as usize + 4;
        Swim { sr, past: [vec![0.0; n], vec![0.0; n]], at: 0, amount: 0.0, phase: [0.0; 3], tone: [0.0; 2], trail: [0.0; 2] }
    }

    /// The sound this many seconds ago, between samples.
    fn ago(&self, c: usize, seconds: f32) -> f32 {
        let n = self.past[c].len();
        let d = (seconds * self.sr).clamp(0.0, (n - 3) as f32);
        let i = d as usize;
        let f = d - i as f32;
        let (a, b) = (self.past[c][(self.at + n - i) % n], self.past[c][(self.at + n - i - 1) % n]);
        a + (b - a) * f
    }

    /// Process interleaved stereo in place. `target` is how much, 0 to 1; it glides there.
    pub fn process(&mut self, buf: &mut [f32], target: f32) {
        let target = target.clamp(0.0, 1.0);
        if target == 0.0 && self.amount < 0.002 {
            if self.amount > 0.0 {
                self.amount = 0.0;
                (self.tone, self.trail) = ([0.0; 2], [0.0; 2]);
                self.past.iter_mut().for_each(|p| p.fill(0.0));
            }
            return;
        }
        let glide = 1.0 - (-1.0 / (0.4 * self.sr)).exp();
        for frame in buf.as_chunks_mut::<2>().0 {
            self.amount += (target - self.amount) * glide;
            let a = self.amount;
            for (p, r) in self.phase.iter_mut().zip(RATES) {
                *p = (*p + TAU * r / self.sr) % TAU;
            }
            self.at = (self.at + 1) % self.past[0].len();
            let wet = (a * 8.0).min(1.0);
            let open = 1.0 - a * (0.5 + 0.35 * self.phase[2].sin());
            let k = 1.0 - (-TAU * 15_000.0 * open * open / self.sr).exp();
            for c in 0..2 {
                // The two ears sway a little apart, so the world leans as it bends.
                let lean = c as f32 * 0.9;
                self.past[c][self.at] = frame[c] + self.trail[c] * 0.45 * a;
                let sway = 0.0075 * (self.phase[0] + lean).sin() + 0.0028 * (self.phase[1] + lean).sin();
                let bent = self.ago(c, 0.004 + a * (0.022 + sway));
                self.tone[c] += (bent - self.tone[c]) * k;
                let echo = self.ago(1 - c, 0.27 + a * sway);
                self.trail[c] += (echo - self.trail[c]) * 0.25;
                frame[c] += (self.tone[c] + 0.35 * a * self.trail[c] - frame[c]) * wet;
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    const SR: usize = 48_000;

    fn tone(seconds: usize) -> Vec<f32> {
        (0..SR * seconds).flat_map(|i| [(i as f32 * TAU * 500.0 / SR as f32).sin() * 0.4; 2]).collect()
    }

    /// The pitch in each tenth of a second, from the upward zero crossings on the left.
    fn pitches(x: &[f32]) -> Vec<f32> {
        x.as_chunks::<2>().0.chunks(SR / 10).map(|c| {
            let ups: Vec<usize> = (1..c.len()).filter(|&i| c[i - 1][0] < 0.0 && c[i][0] >= 0.0).collect();
            (ups.len() - 1) as f32 * SR as f32 / (ups[ups.len() - 1] - ups[0]) as f32
        }).collect()
    }

    #[test]
    fn nothing_is_touched_when_it_is_off() {
        let x = tone(1);
        let mut y = x.clone();
        let mut s = Swim::new(SR as f64);
        s.process(&mut y, 0.0);
        assert_eq!(x, y);
        s.process(&mut y, 1.0);
        assert_ne!(x, y);
        for _ in 0..8 {
            s.process(&mut x.clone(), 0.0);
        }
        let mut z = x.clone();
        s.process(&mut z, 0.0);
        assert_eq!(x, z, "it lets go completely");
    }

    #[test]
    fn the_pitch_sways_and_it_never_runs_away() {
        let mut y = tone(12);
        Swim::new(SR as f64).process(&mut y, 1.0);
        let p = &pitches(&y)[20..];
        let (lo, hi) = p.iter().fold((f32::MAX, 0.0f32), |(l, h), &v| (l.min(v), h.max(v)));
        assert!(hi - lo > 12.0 && hi - lo < 60.0, "from {lo} to {hi} Hz");
        assert!(y.iter().all(|s| s.is_finite() && s.abs() < 1.2));
    }
}
