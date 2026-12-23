//! Small DSP building blocks shared by the engine and the sound effects.

use std::f64::consts::PI as PI64;

#[derive(Clone, Copy, Default)]
pub struct Biquad {
    b0: f32,
    b1: f32,
    b2: f32,
    a1: f32,
    a2: f32,
    z1: f32,
    z2: f32,
}

impl Biquad {
    #[inline]
    pub fn process(&mut self, x: f32) -> f32 {
        let y = self.b0 * x + self.z1;
        self.z1 = self.b1 * x - self.a1 * y + self.z2;
        self.z2 = self.b2 * x - self.a2 * y;
        if self.z1.abs() < 1e-20 {
            self.z1 = 0.0;
        }
        if self.z2.abs() < 1e-20 {
            self.z2 = 0.0;
        }
        y
    }

    fn set(&mut self, b0: f64, b1: f64, b2: f64, a0: f64, a1: f64, a2: f64) {
        self.b0 = (b0 / a0) as f32;
        self.b1 = (b1 / a0) as f32;
        self.b2 = (b2 / a0) as f32;
        self.a1 = (a1 / a0) as f32;
        self.a2 = (a2 / a0) as f32;
    }

    fn w(sr: f64, f: f64, q: f64) -> (f64, f64) {
        let f = f.clamp(10.0, sr * 0.45);
        let w = 2.0 * PI64 * f / sr;
        (w.cos(), w.sin() / (2.0 * q.max(0.05)))
    }

    /// Band-pass, 0 dB peak gain.
    pub fn bandpass(&mut self, sr: f64, f: f64, q: f64) {
        let (c, a) = Self::w(sr, f, q);
        self.set(a, 0.0, -a, 1.0 + a, -2.0 * c, 1.0 - a);
    }
    pub fn lowpass(&mut self, sr: f64, f: f64, q: f64) {
        let (c, a) = Self::w(sr, f, q);
        self.set((1.0 - c) / 2.0, 1.0 - c, (1.0 - c) / 2.0, 1.0 + a, -2.0 * c, 1.0 - a);
    }
    pub fn highpass(&mut self, sr: f64, f: f64, q: f64) {
        let (c, a) = Self::w(sr, f, q);
        self.set((1.0 + c) / 2.0, -(1.0 + c), (1.0 + c) / 2.0, 1.0 + a, -2.0 * c, 1.0 - a);
    }

    pub fn new_bandpass(sr: f64, f: f64, q: f64) -> Self {
        let mut b = Self::default();
        b.bandpass(sr, f, q);
        b
    }
    pub fn new_lowpass(sr: f64, f: f64, q: f64) -> Self {
        let mut b = Self::default();
        b.lowpass(sr, f, q);
        b
    }
    pub fn new_highpass(sr: f64, f: f64, q: f64) -> Self {
        let mut b = Self::default();
        b.highpass(sr, f, q);
        b
    }
}

/// xorshift32 white noise in -1..1.
pub struct Noise(pub u32);
impl Noise {
    /// The next sample. (Not an iterator: the noise never ends.)
    #[inline]
    #[allow(clippy::should_implement_trait)]
    pub fn next(&mut self) -> f32 {
        let mut x = self.0;
        x ^= x << 13;
        x ^= x >> 17;
        x ^= x << 5;
        self.0 = x;
        (x as f32 / u32::MAX as f32) * 2.0 - 1.0
    }
    /// Uniform in 0..1.
    #[inline]
    pub fn unit(&mut self) -> f64 {
        (self.next() as f64 + 1.0) * 0.5
    }
}

/// One vibration mode of a struck metal object: an exponentially decaying sinusoid,
/// computed by rotating a phasor in double precision. Feeding it input drives the mode
/// like a very sharp resonator; `strike` hits it.
#[derive(Clone, Copy, Default)]
pub struct Mode {
    x: f64,
    y: f64,
    c: f64,
    s: f64,
}

impl Mode {
    pub fn new(sr: f64, f: f64, decay_s: f64) -> Self {
        if f >= sr * 0.45 {
            return Self::default(); // above the audio band: silent
        }
        let w = 2.0 * PI64 * f / sr;
        let d = (-1.0 / (decay_s.max(1e-3) * sr)).exp();
        Mode { x: 0.0, y: 0.0, c: w.cos() * d, s: w.sin() * d }
    }
    pub fn strike(&mut self, amp: f64) {
        self.x += amp;
    }
    #[inline]
    pub fn process(&mut self, input: f64) -> f32 {
        let x = self.c * self.x - self.s * self.y + input;
        let y = self.s * self.x + self.c * self.y;
        self.x = if x.abs() < 1e-12 { 0.0 } else { x };
        self.y = if y.abs() < 1e-12 { 0.0 } else { y };
        self.y as f32
    }
}
