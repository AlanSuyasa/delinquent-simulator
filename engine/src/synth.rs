//! Building blocks for the one-shot sounds.
//!
//! Solid things are made of hits and resonances only, never noise: a layer of noise over
//! everything is what makes synthesized sound fuzzy. Noise is for moving air.

use medbox_core::dsp::{Biquad, Noise};

use crate::SR;

/// Random numbers and noise.
pub struct Rng(Noise);

impl Rng {
    pub fn new(seed: u32) -> Self {
        // Spread nearby seeds apart; xorshift must not start at zero.
        let mut r = Rng(Noise((seed ^ 0x5bd1_e995).wrapping_mul(0x9E37_79B9) | 1));
        for _ in 0..8 {
            r.0.next();
        }
        r
    }
    /// White noise, -1 to 1.
    #[inline]
    pub fn noise(&mut self) -> f32 {
        self.0.next()
    }
    #[inline]
    pub fn range(&mut self, lo: f32, hi: f32) -> f32 {
        lo + (hi - lo) * self.0.unit() as f32
    }
    pub fn chance(&mut self, p: f32) -> bool {
        self.range(0.0, 1.0) < p
    }
}

/// Seconds as a number of samples.
pub fn samples(seconds: f32) -> usize {
    (seconds.max(0.0) * SR) as usize
}

pub fn silence(seconds: f32) -> Vec<f32> {
    vec![0.0; samples(seconds)]
}

pub fn peak(x: &[f32]) -> f32 {
    x.iter().fold(0.0, |m, s| m.max(s.abs()))
}

/// Scale so the loudest sample is `level`. Silence stays silent.
pub fn set_peak(x: &mut [f32], level: f32) {
    let p = peak(x);
    if p > 1e-9 {
        let g = level / p;
        x.iter_mut().for_each(|s| *s *= g);
    }
}

/// Take out the steady push that a long run of hits all in one direction leaves behind.
pub fn center(x: &mut [f32]) {
    let mut f = Biquad::new_highpass(SR as f64, 28.0, 0.707);
    x.iter_mut().for_each(|s| *s = f.process(*s));
}

/// Add `x` into `out`, starting `at` seconds in, making `out` longer if it has to be.
pub fn mix(out: &mut Vec<f32>, x: &[f32], at: f32, gain: f32) {
    let start = samples(at);
    if out.len() < start + x.len() {
        out.resize(start + x.len(), 0.0);
    }
    for (o, s) in out[start..].iter_mut().zip(x) {
        *o += s * gain;
    }
}

/// Cut the tail once it is 70 dB down, and fade the very end so it can't click.
pub fn trim(x: &mut Vec<f32>) {
    let floor = peak(x) * 3e-4;
    let end = x.iter().rposition(|s| s.abs() > floor).map_or(0, |i| i + 1);
    x.truncate(end);
    let n = samples(0.004).min(x.len());
    let start = x.len() - n;
    for (i, s) in x[start..].iter_mut().enumerate() {
        *s *= 1.0 - (i + 1) as f32 / n as f32;
    }
}

/// The force of one thing touching another: a smooth pulse as long as the contact. A hard
/// tip touches for a fraction of a millisecond and excites the highs; a rubber heel takes
/// ten and doesn't.
pub fn contact(force: &mut Vec<f32>, at: f32, seconds: f32, amp: f32) {
    let start = samples(at);
    let n = samples(seconds).max(2);
    if force.len() < start + n {
        force.resize(start + n, 0.0);
    }
    for i in 0..n {
        let w = (std::f32::consts::PI * (i as f32 + 0.5) / n as f32).sin();
        // The same push however long it takes, as for the same mass at the same speed.
        force[start + i] += amp * w * w.sqrt() / n as f32;
    }
}

/// A scrape, as what it really is: separate small hits as one thing skips over another.
/// `rate(t)` is hits a second and `amp(t)` how hard, with t in seconds. There is no noise in
/// it, so it chatters instead of hissing.
pub fn chatter(rng: &mut Rng, seconds: f32, touch: f32, rate: impl Fn(f32) -> f32, amp: impl Fn(f32) -> f32) -> Vec<f32> {
    let mut force = Vec::new();
    let mut t = 0.0;
    while t < seconds {
        let r = rate(t);
        if r < 1.0 {
            t += 0.004;
            continue;
        }
        // Mostly light skips, and now and then a real knock.
        let k = 0.12 + 0.88 * rng.range(0.0, 1.0).powi(3);
        contact(&mut force, t, touch * rng.range(0.8, 1.3), amp(t) * k);
        t += rng.range(0.45, 1.55) / r;
    }
    if force.is_empty() {
        force.push(0.0);
    }
    force
}

/// Noise that wanders slowly, 0 to about 1, for the unevenness of scraping and breathing.
pub struct Wander {
    from: f32,
    to: f32,
    left: usize,
    len: usize,
    hz: f32,
}

impl Wander {
    pub fn new(rng: &mut Rng, hz: f32) -> Self {
        Wander { from: rng.range(0.0, 1.0), to: rng.range(0.0, 1.0), left: 1, len: 1, hz }
    }
    #[inline]
    pub fn next(&mut self, rng: &mut Rng) -> f32 {
        self.left -= 1;
        if self.left == 0 {
            self.from = self.to;
            self.to = rng.range(0.0, 1.0);
            self.len = ((SR / self.hz * rng.range(0.5, 1.5)) as usize).max(1);
            self.left = self.len;
        }
        let t = 1.0 - self.left as f32 / self.len as f32;
        self.from + (self.to - self.from) * t
    }
}
