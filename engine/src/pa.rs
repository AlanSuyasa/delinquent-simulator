//! The school's PA, built the way the car wash simulator's loudspeakers are (mrisim/CWSIM,
//! engine/src/sound/speakers.rs and conv.rs, the user's own; the user asked for the same engine,
//! 2026-12-27): every speaker colours the voice its own way (a high-pass, a low-pass, a bump in
//! the bass, some presence at 2.6 kHz, and a little drive), hums with its amplifier's 60 Hz
//! ground buzz the whole time the PA is keyed, and is heard late by how far away it is, so the
//! far ones echo the near one down the hall. Then the room you're in rings it, by convolution
//! with an impulse response built from the room's size and surfaces.
//!
//! It's made ahead of time, in stereo, and played unplaced, so the game's own room reverb
//! doesn't ring it a second time.

use medbox_core::dsp::Biquad;
use rustfft::num_complex::Complex32;
use rustfft::FftPlanner;

use crate::synth::Rng;
use crate::SR;

/// One loudspeaker, as heard from where you are.
#[derive(Clone, Copy, Debug)]
pub struct Speaker {
    /// Metres from your ears.
    pub dist: f32,
    /// Where it is, -1 hard left to 1 hard right.
    pub side: f32,
    /// In another room: you hear it through a wall or the floor, dull.
    pub muffled: bool,
}

/// What a room is like, for building its impulse response (CWSIM's conv::Room).
#[derive(Clone, Copy)]
pub struct Room {
    /// Width, length and height in metres.
    pub size: [f32; 3],
    /// Where the sound and the ears are, roughly, for the early reflections.
    pub src: [f32; 3],
    pub ears: [f32; 3],
    /// Reverberation time (to -60 dB) in the bass, mids and treble.
    pub rt60: [f32; 3],
    /// How much of each reflection the walls send back, 0..1.
    pub reflect: f32,
    /// Seconds of tail to keep.
    pub length: f32,
    /// How much of the room you hear, against the speakers themselves.
    pub wet: f32,
    pub seed: u32,
}

/// The school's rooms, by the name the game gives them.
pub fn room(name: &str) -> Room {
    let r = |size, src, ears, rt60, reflect, length, wet, seed| Room { size, src, ears, rt60, reflect, length, wet, seed };
    match name {
        // Long, tiled, a wall of steel lockers: it rings for ages.
        "school" => r([3.4, 60.0, 3.3], [1.7, 20.0, 3.0], [1.7, 26.0, 1.6], [2.1, 1.7, 1.0], 0.78, 2.2, 0.42, 0x4a11),
        "cafeteria" => r([16.0, 24.0, 4.5], [8.0, 10.0, 4.2], [6.0, 14.0, 1.6], [1.7, 1.4, 0.8], 0.75, 1.8, 0.4, 0xcafe),
        "gym" => r([26.0, 36.0, 8.0], [13.0, 18.0, 7.5], [10.0, 12.0, 1.6], [3.0, 2.5, 1.4], 0.82, 3.0, 0.5, 0x6e11),
        "band" => r([12.0, 15.0, 4.6], [6.0, 7.0, 4.3], [4.0, 9.0, 1.6], [1.1, 0.95, 0.6], 0.7, 1.2, 0.3, 0xba4d),
        "music" => r([8.0, 10.0, 3.2], [4.0, 5.0, 3.0], [3.0, 6.0, 1.6], [0.8, 0.7, 0.45], 0.65, 0.9, 0.25, 0x3051),
        // The user: the bathroom shouldn't echo much.
        "bathroom" => r([4.0, 10.0, 2.8], [2.0, 4.0, 2.6], [2.0, 7.0, 1.6], [0.45, 0.4, 0.25], 0.55, 0.5, 0.12, 0xba7),
        // Carpet, a drop ceiling, a desk: hardly anything.
        "principal" | "office" | "club" => r([5.0, 7.0, 2.7], [2.5, 3.5, 2.5], [2.0, 2.0, 1.6], [0.35, 0.3, 0.2], 0.45, 0.4, 0.1, 0x0ff1),
        "bleachers" => r([3.0, 20.0, 2.5], [1.5, 5.0, 2.3], [1.5, 12.0, 1.0], [0.6, 0.5, 0.3], 0.5, 0.6, 0.15, 0xb1ea),
        // A train car: long, narrow, low, all steel and plastic seats.
        "train" => r([2.8, 20.0, 2.2], [1.4, 10.0, 2.1], [1.4, 12.0, 1.4], [0.5, 0.45, 0.3], 0.6, 0.6, 0.18, 0x7a1e),
        // A platform: open to the sky, a roof and a wall behind you.
        "platform" => r([6.0, 40.0, 5.0], [3.0, 20.0, 4.6], [2.0, 22.0, 1.6], [0.6, 0.5, 0.3], 0.4, 0.8, 0.12, 0x91a7),
        // A classroom: block walls, tile floor, rows of desks.
        _ => r([8.0, 9.0, 3.0], [4.0, 4.5, 2.8], [3.0, 6.0, 1.6], [0.75, 0.65, 0.4], 0.62, 0.8, 0.22, 0xc1a5),
    }
}

/// A ceiling speaker's voice (CWSIM's tunnel speakers): 85 Hz up, 7.5 kHz down, real bass,
/// a little drive. Through a wall it loses its top and most of its level.
struct Chain {
    hp: Biquad,
    lp: Biquad,
    bump: Biquad,
    presence: Biquad,
    wall: Option<Biquad>,
    bass: f32,
    drive: f32,
}

impl Chain {
    fn new(muffled: bool) -> Self {
        let s = SR as f64;
        let hp = 85.0;
        Chain {
            hp: Biquad::new_highpass(s, hp, 0.7),
            lp: Biquad::new_lowpass(s, 7500.0, 0.7),
            bump: Biquad::new_bandpass(s, (hp * 1.8).max(120.0), 0.8),
            presence: Biquad::new_bandpass(s, 2600.0, 1.0),
            wall: muffled.then(|| Biquad::new_lowpass(s, 700.0, 0.6)),
            bass: 0.7,
            drive: 1.3,
        }
    }

    fn process(&mut self, x: f32) -> f32 {
        let h = self.hp.process(x);
        let y = self.lp.process(h + self.bump.process(h) * self.bass + self.presence.process(h) * 0.35);
        let y = (y * self.drive).tanh() / self.drive;
        match &mut self.wall {
            Some(w) => w.process(y),
            None => y,
        }
    }
}

/// The amplifier's ground hum (CWSIM's synth::Buzz): 120 Hz and its harmonics from a rectified
/// 60 Hz, a little straight 60, clipped hard into a gritty rattle.
struct Buzz {
    phase: f64,
    lp: f32,
    hp: f32,
}

impl Buzz {
    fn new(phase: f64) -> Self {
        Buzz { phase, lp: 0.0, hp: 0.0 }
    }

    fn process(&mut self, edge: f32) -> f32 {
        self.phase = (self.phase + 60.0 / SR as f64).fract();
        let p = (self.phase * std::f64::consts::TAU) as f32;
        let rect = p.sin().abs() * 2.0 - 1.27;
        let raw = (rect * 0.8 + p.sin() * 0.35) * (2.5 + 8.0 * edge);
        let clipped = raw / (1.0 + raw.abs());
        // A one-pole low-pass at 5.2 kHz, and a high-pass at 30 Hz.
        let a_lp = (-std::f32::consts::TAU * 5200.0 / SR).exp();
        let a_hp = (-std::f32::consts::TAU * 30.0 / SR).exp();
        self.lp = clipped + (self.lp - clipped) * a_lp;
        self.hp = self.lp + (self.hp - self.lp) * a_hp;
        (self.lp - self.hp) * 0.75
    }
}

/// The click of the microphone's talk switch, through the speakers: a thump and a tick.
fn key_click(rng: &mut Rng, down: bool) -> Vec<f32> {
    let n = (0.03 * SR) as usize;
    let mut lp = 0.0f32;
    let a = (-std::f32::consts::TAU * if down { 900.0 } else { 1400.0 } / SR).exp();
    (0..n)
        .map(|i| {
            let t = i as f32 / SR;
            let x = rng.noise() * (-t / 0.004).exp() + (std::f32::consts::TAU * 95.0 * t).sin() * (-t / 0.012).exp() * 0.8;
            lp = x + (lp - x) * a;
            lp * if down { 0.5 } else { 0.35 }
        })
        .collect()
}

/// Say `voice` (mono, at the engine's rate) over the PA, heard through these speakers in this
/// room. Returns left and right.
pub fn say(voice: &[f32], speakers: &[Speaker], room: &Room, seed: u32) -> (Vec<f32>, Vec<f32>) {
    let mut rng = Rng::new(seed);
    // What goes down the wire: the talk switch, a breath of open mic, the voice, the switch again.
    let lead = (0.18 * SR) as usize;
    let mut feed = key_click(&mut rng, true);
    feed.resize(feed.len() + lead, 0.0);
    let talk_from = feed.len();
    feed.extend_from_slice(voice);
    let talk_to = feed.len();
    feed.resize(feed.len() + (0.12 * SR) as usize, 0.0);
    feed.extend(key_click(&mut rng, false));
    let keyed = feed.len();

    let latest = speakers.iter().map(|s| s.dist).fold(0.0f32, f32::max) / 343.0;
    let n = keyed + ((latest + room.length + 0.1) * SR) as usize;
    let (mut left, mut right) = (vec![0.0f32; n], vec![0.0f32; n]);
    let mut into_room = vec![0.0f32; n];
    for (k, spk) in speakers.iter().enumerate() {
        let mut chain = Chain::new(spk.muffled);
        let mut buzz = Buzz::new(k as f64 * 0.137);
        let delay = (spk.dist / 343.0 * SR) as usize;
        let level = (1.6 / spk.dist.max(1.6)) * if spk.muffled { 0.4 } else { 1.0 };
        let (gl, gr) = (((1.0 - spk.side) * 0.5).sqrt(), ((1.0 + spk.side) * 0.5).sqrt());
        for (i, &x) in feed.iter().enumerate() {
            let talking = if (talk_from..talk_to).contains(&i) { 1.6 } else { 1.0 };
            let y = (chain.process(x) + buzz.process(0.45) * 0.0045 * talking) * level;
            let j = i + delay;
            left[j] += y * gl;
            right[j] += y * gr;
            into_room[j] += y;
        }
    }
    let (wl, wr) = convolve(&into_room, &room_ir(room));
    for i in 0..n {
        left[i] += wl[i] * room.wet;
        right[i] += wr[i] * room.wet;
    }
    let peak = left.iter().chain(&right).fold(0.0f32, |p, s| p.max(s.abs())).max(1e-6);
    for s in left.iter_mut().chain(right.iter_mut()) {
        *s *= 0.9 / peak;
    }
    (left, right)
}

/// Mono in, stereo out, the same length as the input: the room ringing it.
fn convolve(x: &[f32], ir: &(Vec<f32>, Vec<f32>)) -> (Vec<f32>, Vec<f32>) {
    let size = (x.len() + ir.0.len()).next_power_of_two();
    let mut planner = FftPlanner::<f32>::new();
    let (fwd, inv) = (planner.plan_fft_forward(size), planner.plan_fft_inverse(size));
    let spectrum = |v: &[f32]| {
        let mut buf: Vec<Complex32> = v.iter().map(|&s| Complex32::new(s, 0.0)).collect();
        buf.resize(size, Complex32::new(0.0, 0.0));
        fwd.process(&mut buf);
        buf
    };
    let xs = spectrum(x);
    let side = |h: &[f32]| {
        let mut y: Vec<Complex32> = spectrum(h).iter().zip(&xs).map(|(a, b)| a * b).collect();
        inv.process(&mut y);
        y.iter().take(x.len()).map(|c| c.re / size as f32).collect::<Vec<f32>>()
    };
    (side(&ir.0), side(&ir.1))
}

/// CWSIM's conv::room_ir: early reflections from image sources up to the third order, then a
/// tail of noise in three bands, each dying at its own rate, growing denser. Normalised.
pub fn room_ir(room: &Room) -> (Vec<f32>, Vec<f32>) {
    let sr = SR;
    let n = (room.length * sr) as usize;
    let mut out = [vec![0.0f32; n], vec![0.0f32; n]];
    let mut rng = Rng::new(room.seed);
    let [w, l, h] = room.size;
    let s = room.src;
    let direct = dist(s, room.ears);
    for ix in -3i32..=3 {
        for iy in -3i32..=3 {
            for iz in -2i32..=2 {
                let order = ix.abs() + iy.abs() + iz.abs();
                if order == 0 || order > 3 {
                    continue;
                }
                let img = [image(s[0], w, ix), image(s[1], l, iy), image(s[2], h, iz)];
                let d = dist(img, room.ears);
                let t = (d - direct).max(0.0) / 343.0;
                let i = (t * sr) as usize + 1;
                if i >= n {
                    continue;
                }
                let g = room.reflect.powi(order) * direct.max(1.0) / d.max(1.0);
                let side = ((img[0] - room.ears[0]) / d).clamp(-1.0, 1.0);
                let (gl, gr) = (((1.0 - side) * 0.5).sqrt(), ((1.0 + side) * 0.5).sqrt());
                let sign = if rng.range(0.0, 1.0) < 0.5 { -1.0 } else { 1.0 };
                for (k, tap) in [1.0f32, 0.55, 0.2].iter().enumerate() {
                    if i + k < n {
                        out[0][i + k] += g * gl * tap * sign;
                        out[1][i + k] += g * gr * tap * sign;
                    }
                }
            }
        }
    }
    let mean_free = 4.0 * w * l * h / (2.0 * (w * l + w * h + l * h));
    let onset = (mean_free / 343.0 * 2.0).max(0.002);
    for (c, ch) in out.iter_mut().enumerate() {
        let (mut lo, mut mid) = (0.0f32, 0.0f32);
        let a_lo = (-std::f32::consts::TAU * 300.0 / sr).exp();
        let a_mid = (-std::f32::consts::TAU * 3000.0 / sr).exp();
        let mut r2 = Rng::new(room.seed.wrapping_mul(31).wrapping_add(c as u32 * 977 + 1));
        for (i, y) in ch.iter_mut().enumerate() {
            let t = i as f32 / sr;
            let x = r2.noise();
            lo = x + (lo - x) * a_lo;
            mid = x + (mid - x) * a_mid;
            let (b_lo, b_mid, b_hi) = (lo, mid - lo, x - mid);
            let env = |rt: f32| (-6.9 * t / rt.max(0.01)).exp();
            let tail = b_lo * env(room.rt60[0]) + b_mid * env(room.rt60[1]) + b_hi * env(room.rt60[2]);
            *y += tail * (t / onset).min(1.0) * 0.09;
        }
    }
    let fade = (0.05 * sr) as usize;
    for ch in &mut out {
        let len = ch.len();
        for i in 0..fade.min(len) {
            ch[len - 1 - i] *= i as f32 / fade as f32;
        }
    }
    let energy = out.iter().map(|c| c.iter().map(|s| s * s).sum::<f32>()).fold(0.0f32, f32::max).sqrt().max(1e-9);
    for ch in &mut out {
        for s in ch.iter_mut() {
            *s /= energy;
        }
    }
    let [l, r] = out;
    (l, r)
}

fn image(x: f32, size: f32, k: i32) -> f32 {
    if k % 2 == 0 {
        x + k as f32 * size
    } else {
        (k as f32 + 1.0) * size - x
    }
}

fn dist(a: [f32; 3], b: [f32; 3]) -> f32 {
    ((a[0] - b[0]).powi(2) + (a[1] - b[1]).powi(2) + (a[2] - b[2]).powi(2)).sqrt()
}

#[cfg(test)]
mod tests {
    use super::*;

    fn tone(seconds: f32) -> Vec<f32> {
        (0..(seconds * SR) as usize).map(|i| (i as f32 / SR * std::f32::consts::TAU * 300.0).sin() * 0.5).collect()
    }

    #[test]
    fn the_far_speaker_comes_late_and_the_room_rings_on() {
        let near = [Speaker { dist: 2.0, side: 0.0, muffled: false }];
        let both = [near[0], Speaker { dist: 30.0, side: 0.8, muffled: false }];
        let (a, _) = say(&tone(0.5), &near, &room("school"), 1);
        let (b, _) = say(&tone(0.5), &both, &room("school"), 1);
        assert!(b.len() > a.len() + (25.0 / 343.0 * SR) as usize, "the far one arrives later");
        let off = a.len() - ((2.0 / 343.0 + room("school").length + 0.1) * SR) as usize; // the mic's off
        let tail = &a[off + (0.2 * SR) as usize..off + (0.4 * SR) as usize];
        assert!(tail.iter().any(|s| s.abs() > 1e-3), "the hallway rings after the mic is off");
        assert!(a.iter().all(|s| s.is_finite() && s.abs() <= 0.91));
    }

    #[test]
    fn the_bathroom_hardly_echoes() {
        let one = [Speaker { dist: 2.0, side: 0.0, muffled: false }];
        let (hall, _) = say(&tone(0.3), &one, &room("school"), 1);
        let (bath, _) = say(&tone(0.3), &one, &room("bathroom"), 1);
        assert!(bath.len() < hall.len());
    }

    #[test]
    fn the_amp_hums_before_anybody_talks() {
        let (l, _) = say(&vec![0.0; (0.5 * SR) as usize], &[Speaker { dist: 2.0, side: 0.0, muffled: false }], &room("principal"), 1);
        let hum = &l[(0.1 * SR) as usize..(0.15 * SR) as usize];
        assert!(hum.iter().any(|s| s.abs() > 1e-4), "the PA's amplifier buzzes as soon as it's keyed");
    }
}
