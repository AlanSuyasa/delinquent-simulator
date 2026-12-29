//! The vapes: hold to pull, let go to breathe out.
//!
//! What you hear in a pull is air rushing through a small hole, and now and then the liquid
//! inside bubbling. Pull too long, a blinker, and it bubbles about ten times a second.

use std::sync::Arc;

use medbox_core::dsp::{Biquad, Mode, Noise};
use medbox_core::{Device, AB, AF32, AU32};

/// The longest pull anyone has the lungs for, in seconds.
pub const MAX_PULL: f32 = 10.0;
/// Pull longer than this and you're taking a blinker: it bubbles without stopping.
pub const BLINKER: f32 = 6.0;
/// Seconds between bubbles in a blinker.
const BLINKER_GAP: f32 = 0.1;
/// How long the breath is held before it comes out.
pub const HOLD: f32 = 0.35;

pub struct Kind {
    pub id: &'static str,
    pub name: &'static str,
    /// The rush of air: pitch, sharpness and level.
    air_hz: f32,
    air_q: f32,
    air: f32,
    /// The pitch range of its bubbles, in Hz, and their level.
    bubble_lo: f32,
    bubble_hi: f32,
    bubble: f32,
    /// How loud burning leaf crackles, for something that's on fire.
    ember: f32,
    /// It has a button, which clicks.
    button: bool,
    exhale: f32,
}

/// How many of them are vapes. The rest are only for home.
pub const VAPES: usize = 12;

const fn kind(id: &'static str, name: &'static str, air_hz: f32, air_q: f32, air: f32, bubble_lo: f32, bubble_hi: f32, bubble: f32, button: bool, exhale: f32) -> Kind {
    Kind { id, name, air_hz, air_q, air, bubble_lo, bubble_hi, bubble, ember: 0.0, button, exhale }
}

pub const KINDS: [Kind; 13] = [
    Kind {
        id: "geekbar", name: "Geek Bar", air_hz: 1900.0, air_q: 4.0, air: 0.1, bubble_lo: 260.0,
        bubble_hi: 480.0, bubble: 0.2, ember: 0.0, button: false, exhale: 0.4,
    },
    Kind {
        id: "yart", name: "Yart", air_hz: 1050.0, air_q: 5.0, air: 0.15, bubble_lo: 170.0,
        bubble_hi: 340.0, bubble: 0.3, ember: 0.0, button: true, exhale: 0.6,
    },
    // The disposables: a mesh coil behind a small air hole, each a little different.
    kind("elfbar", "Elf Bar BC5000", 2050.0, 4.5, 0.09, 280.0, 520.0, 0.18, false, 0.4),
    kind("lostmary", "Lost Mary MO5000", 1750.0, 4.0, 0.1, 250.0, 460.0, 0.2, false, 0.42),
    kind("raz", "Raz TN9000", 1650.0, 3.6, 0.11, 240.0, 440.0, 0.22, false, 0.45),
    // Refillable pods: a tight mouth-to-lung draw, a whistle, and the juice gurgling in the pod.
    kind("xros", "Vaporesso XROS", 2350.0, 5.5, 0.08, 300.0, 560.0, 0.26, false, 0.38),
    kind("caliburn", "Uwell Caliburn G2", 2550.0, 6.0, 0.07, 320.0, 600.0, 0.24, false, 0.36),
    // A box mod: an open, direct-to-lung draw, a deep rush and a big cloud. It has a fire button.
    kind("dragx", "VOOPOO Drag X", 720.0, 2.4, 0.22, 150.0, 300.0, 0.34, true, 0.9),
    // THC carts and disposables: thick oil, a slow gurgle.
    kind("boutiq", "Boutiq Switch V5", 1200.0, 5.0, 0.13, 180.0, 330.0, 0.27, false, 0.62),
    kind("ace", "Ace Ultra Premium", 1100.0, 5.0, 0.14, 175.0, 320.0, 0.28, false, 0.6),
    kind("muha", "Muha Meds", 1150.0, 4.8, 0.14, 170.0, 315.0, 0.3, false, 0.6),
    kind("stiiizy", "STIIIZY", 1250.0, 5.2, 0.12, 185.0, 340.0, 0.26, false, 0.58),
    Kind {
        id: "blunt", name: "Blunt", air_hz: 780.0, air_q: 3.5, air: 0.09, bubble_lo: 200.0,
        bubble_hi: 300.0, bubble: 0.0, ember: 0.09, button: false, exhale: 0.7,
    },
];

/// How long breathing out takes after a pull this long.
pub fn exhale_seconds(pull: f32) -> f32 {
    (0.5 + 0.42 * pull).clamp(0.6, 3.6)
}

/// Shared with the audio thread.
pub struct Params {
    pub pulling: AB,
    pub kind: AU32,
    /// Seconds pulled so far, or in the last pull.
    pub pulled: AF32,
    /// The longest pull, and how long it's held before it comes out, in seconds.
    pub longest: AF32,
    pub hold: AF32,
    /// 0 nothing, 1 pulling, 2 holding it in, 3 breathing out.
    pub phase: AU32,
}

impl Params {
    pub fn new() -> Self {
        Params { pulling: AB::new(false), kind: AU32::new(0), pulled: AF32::new(0.0), longest: AF32::new(MAX_PULL), hold: AF32::new(HOLD), phase: AU32::new(0) }
    }
    pub fn press(&self) {
        self.pulled.set(0.0);
        self.pulling.set(true);
    }
    /// Let go. Returns how long the pull was, in seconds.
    pub fn release(&self) -> f32 {
        self.pulling.set(false);
        self.pulled.get()
    }
}

impl Default for Params {
    fn default() -> Self {
        Self::new()
    }
}

#[derive(Clone, Copy, PartialEq)]
enum Phase {
    Idle,
    Pull,
    Hold,
    Exhale,
}

/// One bubble: a low round note that rises a little as the bubble closes.
#[derive(Clone, Copy, Default)]
struct Bubble {
    hz: f32,
    amp: f32,
    t: f32,
    phase: f32,
}

impl Bubble {
    #[inline]
    fn sample(&mut self, dt: f32) -> f32 {
        if self.amp == 0.0 {
            return 0.0;
        }
        let rise = 1.0 + 0.35 * (1.0 - (-self.t / 0.03).exp());
        self.phase = (self.phase + self.hz * rise * dt).fract();
        let env = (self.t / 0.004).min(1.0) * (-self.t / 0.022).exp();
        self.t += dt;
        let y = (std::f32::consts::TAU * self.phase).sin() * env * self.amp;
        if self.t > 0.2 {
            self.amp = 0.0;
        }
        y
    }
}

pub struct Vape {
    p: Arc<Params>,
    sr: f32,
    noise: Noise,
    phase: Phase,
    /// Seconds in this phase.
    t: f32,
    /// The key has been let go since the last pull began.
    ready: bool,
    kind: usize,
    flow: f32,
    air: [Biquad; 2],
    lips: Biquad,
    breath: [Biquad; 3],
    /// The button's clicks ringing now. The oldest is replaced.
    pops: [Mode; 16],
    next_pop: usize,
    bubbles: [Bubble; 8],
    next_bubble: usize,
    /// Seconds until the next bubble.
    until_bubble: f32,
    exhale_len: f32,
    out_level: f32,
    /// Slow unevenness of the breath.
    drift: f32,
}

impl Vape {
    pub fn new(sr: f64, p: Arc<Params>) -> Self {
        let mut v = Vape {
            p,
            sr: sr as f32,
            noise: Noise(0x1357_9BDF),
            phase: Phase::Idle,
            t: 0.0,
            ready: true,
            kind: 0,
            flow: 0.0,
            air: [Biquad::default(); 2],
            lips: Biquad::new_bandpass(sr, 700.0, 0.7),
            breath: [Biquad::new_bandpass(sr, 480.0, 2.6), Biquad::new_bandpass(sr, 1250.0, 3.5), Biquad::new_bandpass(sr, 2700.0, 4.0)],
            pops: [Mode::default(); 16],
            next_pop: 0,
            bubbles: [Bubble::default(); 8],
            next_bubble: 0,
            until_bubble: 0.0,
            exhale_len: 1.0,
            out_level: 0.0,
            drift: 0.0,
        };
        v.fit();
        v
    }

    fn fit(&mut self) {
        let k = &KINDS[self.kind];
        self.air[0].bandpass(self.sr as f64, k.air_hz as f64, k.air_q as f64);
        self.air[1].bandpass(self.sr as f64, (k.air_hz * 2.3) as f64, 5.0);
    }

    fn go(&mut self, phase: Phase) {
        self.phase = phase;
        self.t = 0.0;
        self.p.phase.set(phase as u32);
    }

    fn ping(&mut self, hz: f32, seconds: f32, amp: f32) {
        let mut m = Mode::new(self.sr as f64, hz as f64, seconds as f64);
        m.strike(amp as f64);
        self.pops[self.next_pop] = m;
        self.next_pop = (self.next_pop + 1) % self.pops.len();
    }

    fn button(&mut self, amp: f32) {
        for (hz, a) in [(1350.0, 0.5), (2900.0, 1.0), (4700.0, 0.6)] {
            let hz = hz * (1.0 + 0.03 * self.noise.next());
            self.ping(hz, 0.0022, amp * a);
        }
    }

    /// Look at the key, once a block.
    fn listen(&mut self) {
        let down = self.p.pulling.get();
        if !down {
            self.ready = true;
        }
        if down && self.ready && self.phase != Phase::Pull {
            self.ready = false;
            self.kind = (self.p.kind.get() as usize).min(KINDS.len() - 1);
            self.fit();
            self.until_bubble = 0.3 + 0.7 * self.noise.unit() as f32;
            self.go(Phase::Pull);
            if KINDS[self.kind].button {
                self.button(0.16);
            }
        } else if self.phase == Phase::Pull && (!down || self.t >= self.p.longest.get()) {
            self.exhale_len = exhale_seconds(self.t);
            if KINDS[self.kind].button {
                self.button(0.1);
            }
            self.go(Phase::Hold);
        }
    }

    fn sample(&mut self) -> f32 {
        let dt = 1.0 / self.sr;
        let k = &KINDS[self.kind];
        let pulling = self.phase == Phase::Pull;
        let glide = |tau: f32| 1.0 - (-dt / tau).exp();
        self.flow += (pulling as u8 as f32 - self.flow) * glide(if pulling { 0.07 } else { 0.035 });
        let x = self.noise.next();
        self.drift += (self.noise.next() * 30.0 - self.drift) * glide(0.03);

        let mut y = 0.0;
        if self.flow > 1e-4 {
            let push = self.flow * self.flow * (1.0 + 0.25 * self.drift).clamp(0.6, 1.4);
            y += (self.air[0].process(x) + 0.35 * self.air[1].process(x)) * push * k.air;
            y += self.lips.process(x) * push * 0.025;
        }
        // The liquid gulps now and then. Past the blinker it can't keep up, and bubbles
        // steadily until you stop.
        if pulling {
            self.until_bubble -= dt;
            if self.t >= BLINKER {
                self.until_bubble = self.until_bubble.min(BLINKER_GAP);
            }
            if self.until_bubble <= 0.0 {
                let u = self.noise.unit() as f32;
                self.until_bubble = if self.t >= BLINKER { BLINKER_GAP * (0.85 + 0.3 * u) } else { 0.6 + 1.5 * u };
                let hz = k.bubble_lo * (k.bubble_hi / k.bubble_lo).powf(self.noise.unit() as f32);
                let amp = k.bubble * (0.6 + 0.4 * self.noise.unit() as f32);
                self.bubbles[self.next_bubble] = Bubble { hz, amp, t: 0.0, phase: 0.0 };
                self.next_bubble = (self.next_bubble + 1) % self.bubbles.len();
            }
        }
        // Each crackle is one bit of leaf splitting.
        if pulling && k.ember > 0.0 && self.noise.unit() as f32 * self.sr < 30.0 {
            let (a, b) = (self.noise.unit() as f32, self.noise.unit() as f32);
            self.ping(1400.0 + 3200.0 * a, 0.0012, k.ember * (0.15 + 0.85 * b * b * b));
        }
        for b in &mut self.bubbles {
            y += b.sample(dt);
        }
        for m in &mut self.pops {
            y += m.process(0.0);
        }

        // Breathing out: loose lips, starting full and running down.
        let level = if self.phase == Phase::Exhale {
            let u = (self.t / self.exhale_len).min(1.0);
            (self.t / 0.09).min(1.0) * (1.0 - u).powf(0.75)
        } else {
            0.0
        };
        self.out_level += (level - self.out_level) * glide(0.012);
        if self.out_level > 1e-4 {
            let n = self.breath[0].process(x) + 0.5 * self.breath[1].process(x) + 0.14 * self.breath[2].process(x);
            y += n * self.out_level * k.exhale * (1.0 + 0.3 * self.drift).clamp(0.6, 1.4);
        }
        self.t += dt;
        y
    }
}

/// Somebody else hitting one for this long, and breathing it out, from the other side of a stall door.
pub fn puff(id: &str, seconds: f32, seed: u32) -> Option<Vec<f32>> {
    let kind = KINDS.iter().position(|k| k.id == id)?;
    let p = Arc::new(Params::new());
    p.kind.set(kind as u32);
    p.longest.set(60.0);
    let mut v = Vape::new(crate::SR as f64, p.clone());
    v.noise = Noise(seed | 1);
    let mut door = Biquad::new_lowpass(crate::SR as f64, 3800.0, 0.6);
    let mut out = Vec::new();
    let mut block = [0.0f32; 512];
    p.press();
    loop {
        v.render(&mut block);
        out.extend(block.as_chunks::<2>().0.iter().map(|f| door.process(f[0])));
        if v.phase == Phase::Pull && v.t >= seconds.clamp(0.3, 59.0) {
            p.release();
        }
        if v.phase == Phase::Idle {
            return Some(out);
        }
    }
}

impl Device for Vape {
    fn name(&self) -> &str {
        "Vape"
    }

    fn render(&mut self, out: &mut [f32]) {
        self.listen();
        if self.phase == Phase::Idle && self.flow < 1e-4 && self.out_level < 1e-4 {
            out.fill(0.0);
            return;
        }
        for frame in out.as_chunks_mut::<2>().0 {
            let y = self.sample();
            frame[0] = y;
            frame[1] = y;
            if self.phase == Phase::Hold && self.t >= self.p.hold.get() {
                self.go(Phase::Exhale);
            } else if self.phase == Phase::Exhale && self.t >= self.exhale_len {
                self.go(Phase::Idle);
            }
        }
        if self.phase == Phase::Pull {
            self.p.pulled.set(self.t.min(self.p.longest.get()));
        }
    }
}
