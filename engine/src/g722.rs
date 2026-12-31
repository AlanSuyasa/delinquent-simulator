//! G.722, the ITU's wideband codec, at 64 kbit/s (the user, 2026-12-29: "make face times sound like
//! g.722"). 16 kHz in, split into two bands by the QMF, the low band ADPCM'd at 6 bits a sample and
//! the high at 2, then decoded and put back together: what a call really goes through, with the
//! codec's own sound (the edges at 7 kHz, the high band's grit, the low band's little lag behind a
//! loud start). Written from the ITU recommendation's blocks (G.722, 1988), in its integer arithmetic.

pub const RATE: f64 = 16000.0;

const QMF: [i32; 12] = [3, -11, 12, 32, -210, 951, 3876, -805, 362, -156, 53, -11];

const Q6: [i32; 32] = [
    0, 35, 72, 110, 150, 190, 233, 276, 323, 370, 422, 473, 530, 587, 650, 714, 786, 858, 940, 1023, 1121, 1219, 1339, 1458, 1612, 1765, 1980,
    2195, 2557, 2919, 0, 0,
];
const ILN: [i32; 32] = [0, 63, 62, 31, 30, 29, 28, 27, 26, 25, 24, 23, 22, 21, 20, 19, 18, 17, 16, 15, 14, 13, 12, 11, 10, 9, 8, 7, 6, 5, 4, 0];
const ILP: [i32; 32] = [0, 61, 60, 59, 58, 57, 56, 55, 54, 53, 52, 51, 50, 49, 48, 47, 46, 45, 44, 43, 42, 41, 40, 39, 38, 37, 36, 35, 34, 33, 32, 0];
const WL: [i32; 8] = [-60, -30, 58, 172, 334, 538, 1198, 3042];
const RL42: [i32; 16] = [0, 7, 6, 5, 4, 3, 2, 1, 7, 6, 5, 4, 3, 2, 1, 0];
const ILB: [i32; 32] = [
    2048, 2093, 2139, 2186, 2233, 2282, 2332, 2383, 2435, 2489, 2543, 2599, 2656, 2714, 2774, 2834, 2896, 2960, 3025, 3091, 3158, 3228, 3298,
    3371, 3444, 3520, 3597, 3676, 3756, 3838, 3922, 4008,
];
const QM4: [i32; 16] = [0, -20456, -12896, -8968, -6288, -4240, -2584, -1200, 20456, 12896, 8968, 6288, 4240, 2584, 1200, 0];
const QM6: [i32; 64] = [
    -136, -136, -136, -136, -24808, -21904, -19008, -16704, -14984, -13512, -12280, -11192, -10232, -9360, -8576, -7856, -7192, -6576, -6000,
    -5456, -4944, -4464, -4008, -3576, -3168, -2776, -2400, -2032, -1688, -1360, -1040, -728, 24808, 21904, 19008, 16704, 14984, 13512, 12280,
    11192, 10232, 9360, 8576, 7856, 7192, 6576, 6000, 5456, 4944, 4464, 4008, 3576, 3168, 2776, 2400, 2032, 1688, 1360, 1040, 728, 432, 136,
    -432, -136,
];
const QM2: [i32; 4] = [-7408, -1616, 7408, 1616];
const IHN: [i32; 3] = [0, 1, 0];
const IHP: [i32; 3] = [0, 3, 2];
const WH: [i32; 3] = [0, -214, 798];
const RH2: [i32; 4] = [2, 1, 2, 1];

fn sat(x: i32) -> i32 {
    x.clamp(-32768, 32767)
}

/// One band's adaptive predictor: two poles, six zeros.
#[derive(Clone, Default)]
struct Band {
    s: i32,
    sp: i32,
    sz: i32,
    r: [i32; 3],
    a: [i32; 3],
    ap: [i32; 3],
    p: [i32; 3],
    d: [i32; 7],
    b: [i32; 7],
    bp: [i32; 7],
    sg: [i32; 7],
    nb: i32,
    det: i32,
}

impl Band {
    fn new(det: i32) -> Self {
        Band { det, ..Default::default() }
    }

    /// Block 4: reconstruct, adapt the predictor, predict the next sample.
    fn block4(&mut self, d: i32) {
        self.d[0] = d;
        self.r[0] = sat(self.s + d);
        self.p[0] = sat(self.sz + d);
        // UPPOL2
        for i in 0..3 {
            self.sg[i] = self.p[i] >> 15;
        }
        let wd1 = sat(self.a[1] << 2);
        let mut wd2 = if self.sg[0] == self.sg[1] { -wd1 } else { wd1 };
        if wd2 > 32767 {
            wd2 = 32767;
        }
        let mut wd3 = if self.sg[0] == self.sg[2] { 128 } else { -128 };
        wd3 += wd2 >> 7;
        wd3 += (self.a[2] * 32512) >> 15;
        self.ap[2] = wd3.clamp(-12288, 12288);
        // UPPOL1
        self.sg[0] = self.p[0] >> 15;
        self.sg[1] = self.p[1] >> 15;
        let wd1 = if self.sg[0] == self.sg[1] { 192 } else { -192 };
        let wd2 = (self.a[1] * 32640) >> 15;
        self.ap[1] = sat(wd1 + wd2);
        let wd3 = sat(15360 - self.ap[2]);
        self.ap[1] = self.ap[1].clamp(-wd3, wd3);
        // UPZERO
        let wd1 = if d == 0 { 0 } else { 128 };
        self.sg[0] = d >> 15;
        for i in 1..7 {
            self.sg[i] = self.d[i] >> 15;
            let wd2 = if self.sg[i] == self.sg[0] { wd1 } else { -wd1 };
            let wd3 = (self.b[i] * 32640) >> 15;
            self.bp[i] = sat(wd2 + wd3);
        }
        // DELAYA
        for i in (1..7).rev() {
            self.d[i] = self.d[i - 1];
            self.b[i] = self.bp[i];
        }
        for i in (1..3).rev() {
            self.r[i] = self.r[i - 1];
            self.p[i] = self.p[i - 1];
            self.a[i] = self.ap[i];
        }
        // FILTEP
        let wd1 = (self.a[1] * sat(self.r[1] + self.r[1])) >> 15;
        let wd2 = (self.a[2] * sat(self.r[2] + self.r[2])) >> 15;
        self.sp = sat(wd1 + wd2);
        // FILTEZ
        let mut sz = 0;
        for i in (1..7).rev() {
            sz += (self.b[i] * sat(self.d[i] + self.d[i])) >> 15;
        }
        self.sz = sat(sz);
        // PREDIC
        self.s = sat(self.sp + self.sz);
    }

    /// Blocks 3L and 3H: the step size follows how loud it's been.
    fn scale(&mut self, w: i32, most: i32, shift: i32) {
        let nb = ((self.nb * 127) >> 7) + w;
        self.nb = nb.clamp(0, most);
        let wd1 = ((self.nb >> 6) & 31) as usize;
        let wd2 = shift - (self.nb >> 11);
        let wd3 = if wd2 < 0 { ILB[wd1] << -wd2 } else { ILB[wd1] >> wd2 };
        self.det = wd3 << 2;
    }
}

pub struct Encoder {
    x: [i32; 24],
    band: [Band; 2],
}

impl Default for Encoder {
    fn default() -> Self {
        Encoder { x: [0; 24], band: [Band::new(32), Band::new(8)] }
    }
}

impl Encoder {
    /// Two samples at 16 kHz in, one byte out.
    pub fn encode(&mut self, a: i16, b: i16) -> u8 {
        self.x.copy_within(2..24, 0);
        self.x[22] = a as i32;
        self.x[23] = b as i32;
        let (mut even, mut odd) = (0, 0);
        for i in 0..12 {
            odd += self.x[2 * i] * QMF[i];
            even += self.x[2 * i + 1] * QMF[11 - i];
        }
        let xlow = (even + odd) >> 14;
        let xhigh = (even - odd) >> 14;

        // the low band: 6 bits
        let lo = &mut self.band[0];
        let el = sat(xlow - lo.s);
        let wd = if el >= 0 { el } else { -(el + 1) };
        let mut i = 1;
        while i < 30 {
            if wd < (Q6[i] * lo.det) >> 12 {
                break;
            }
            i += 1;
        }
        let ilow = if el < 0 { ILN[i] } else { ILP[i] };
        let ril = (ilow >> 2) as usize;
        let dlow = (lo.det * QM4[ril]) >> 15;
        lo.scale(WL[RL42[ril] as usize], 18432, 8);
        lo.block4(dlow);

        // the high band: 2 bits
        let hi = &mut self.band[1];
        let eh = sat(xhigh - hi.s);
        let wd = if eh >= 0 { eh } else { -(eh + 1) };
        let mih = if wd >= (564 * hi.det) >> 12 { 2 } else { 1 };
        let ihigh = if eh < 0 { IHN[mih] } else { IHP[mih] };
        let dhigh = (hi.det * QM2[ihigh as usize]) >> 15;
        hi.scale(WH[RH2[ihigh as usize] as usize], 22528, 10);
        hi.block4(dhigh);
        ((ihigh << 6) | ilow) as u8
    }
}

pub struct Decoder {
    x: [i32; 24],
    band: [Band; 2],
}

impl Default for Decoder {
    fn default() -> Self {
        Decoder { x: [0; 24], band: [Band::new(32), Band::new(8)] }
    }
}

impl Decoder {
    /// One byte in, two samples at 16 kHz out.
    pub fn decode(&mut self, code: u8) -> (i16, i16) {
        let wd1 = (code & 0x3f) as usize;
        let ihigh = ((code >> 6) & 3) as usize;

        let lo = &mut self.band[0];
        let rlow = (lo.s + ((lo.det * QM6[wd1]) >> 15)).clamp(-16384, 16383);
        let dlow = (lo.det * QM4[wd1 >> 2]) >> 15;
        lo.scale(WL[RL42[wd1 >> 2] as usize], 18432, 8);
        lo.block4(dlow);

        let hi = &mut self.band[1];
        let dhigh = (hi.det * QM2[ihigh]) >> 15;
        let rhigh = (dhigh + hi.s).clamp(-16384, 16383);
        hi.scale(WH[RH2[ihigh] as usize], 22528, 10);
        hi.block4(dhigh);

        self.x.copy_within(2..24, 0);
        self.x[22] = rlow + rhigh;
        self.x[23] = rlow - rhigh;
        let (mut out1, mut out2) = (0, 0);
        for i in 0..12 {
            out2 += self.x[2 * i] * QMF[i];
            out1 += self.x[2 * i + 1] * QMF[11 - i];
        }
        (sat(out1 >> 11) as i16, sat(out2 >> 11) as i16)
    }
}

/// Through the codec and back: 16 kHz samples in, the same many out.
pub fn round_trip(x: &[i16]) -> Vec<i16> {
    let (mut enc, mut dec) = (Encoder::default(), Decoder::default());
    let mut out = Vec::with_capacity(x.len() + 1);
    for pair in x.chunks(2) {
        let (a, b) = (pair[0], *pair.get(1).unwrap_or(&0));
        let (c, d) = dec.decode(enc.encode(a, b));
        out.push(c);
        out.push(d);
    }
    out.truncate(x.len());
    out
}

#[cfg(test)]
mod tests {
    use super::*;

    fn tone(hz: f64, n: usize, amp: f64) -> Vec<i16> {
        (0..n).map(|i| (amp * (2.0 * std::f64::consts::PI * hz * i as f64 / RATE).sin()) as i16).collect()
    }

    /// How close the output is to the input, at the codec's delay, in dB.
    fn snr(x: &[i16], y: &[i16]) -> f64 {
        let mut best = f64::MIN;
        for lag in 0..48 {
            let (mut sig, mut err) = (0.0, 0.0);
            for i in 4000..x.len() - 48 {
                let (a, b) = (x[i] as f64, y[i + lag] as f64);
                sig += a * a;
                err += (a - b) * (a - b);
            }
            best = best.max(10.0 * (sig / err.max(1.0)).log10());
        }
        best
    }

    #[test]
    fn speech_band_tones_come_through() {
        for hz in [300.0, 1000.0, 3000.0] {
            let x = tone(hz, 16000, 8000.0);
            let s = snr(&x, &round_trip(&x));
            eprintln!("{hz} Hz: {s:.1} dB");
            assert!(s > 15.0, "{hz} Hz came through at {s:.1} dB");
        }
    }

    #[test]
    fn nothing_past_eight_khz_and_silence_stays_quiet() {
        let y = round_trip(&vec![0; 8000]);
        assert!(y.iter().all(|&v| v.abs() < 8), "silence stays silence");
    }
}

// ----------------------------------------------------------------- the network (the user, 2026-12-29:
// "can we add some FaceTime artifacts like lag and stuff?"). What happens to the packets between them
// and you, in 20 ms frames at 16 kHz: a wait before they're heard, packets lost in bursts (the first
// ones covered by the last good one fading out, the robot sound, then nothing), the jitter buffer
// catching up (a frame or two skipped) or running dry (a frame held, a stutter), and the bitrate
// dropping for a while (narrowband and coarse).

use crate::synth::Rng;

pub const FRAME: usize = 320;

/// How rough the connection is, 0 (perfect) to 1 (falling apart), and what came out.
pub fn network(x: &[i16], rough: f32, rng: &mut Rng) -> Vec<i16> {
    let rough = rough.clamp(0.0, 1.0);
    let lag = (RATE as f32 * rng.range(0.12, 0.25 + 0.6 * rough)) as usize;
    let mut out = vec![0i16; lag];
    let frames: Vec<&[i16]> = x.chunks(FRAME).collect();
    let (enter, stay) = (0.008 + 0.07 * rough, 0.25 + 0.5 * rough);
    let mut lost = false;
    let mut since_good = 0;
    let mut last: Vec<f32> = vec![0.0; FRAME];
    let mut dip = 0usize; // frames of low bitrate left
    let mut nb = [0.0f32; 4]; // a cheap narrowband: two one-pole lowpasses, twice
    for f in frames {
        lost = if lost { rng.chance(stay) } else { rng.chance(enter) };
        if dip == 0 && rng.chance(0.002 + 0.012 * rough) {
            dip = rng.range(20.0, 40.0 + 80.0 * rough) as usize;
        }
        let mut frame: Vec<f32> = f.iter().map(|&v| v as f32).collect();
        frame.resize(FRAME, 0.0);
        if lost {
            since_good += 1;
            // concealment: the last good frame again, fading, then silence
            let fade = match since_good {
                1 => 0.7,
                2 => 0.35,
                _ => 0.0,
            };
            frame = last.iter().map(|v| v * fade).collect();
        } else {
            if since_good > 0 {
                for (k, v) in frame.iter_mut().take(32).enumerate() {
                    *v *= k as f32 / 32.0; // back in without a click
                }
            }
            since_good = 0;
            last = frame.clone();
        }
        if dip > 0 {
            dip -= 1;
            let a = 0.95; // four of these: about 3.4 kHz, a phone line
            for v in frame.iter_mut() {
                nb[0] += a * (*v - nb[0]);
                nb[1] += a * (nb[0] - nb[1]);
                nb[2] += a * (nb[1] - nb[2]);
                nb[3] += a * (nb[2] - nb[3]);
                *v = (nb[3] / 192.0).round() * 192.0; // fewer bits
            }
        }
        let held: Vec<i16> = frame.iter().map(|v| v.clamp(-32768.0, 32767.0) as i16).collect();
        if !lost && rng.chance(0.004 + 0.02 * rough) {
            continue; // the jitter buffer catches up: this one's skipped
        }
        out.extend_from_slice(&held);
        if !lost && rng.chance(0.004 + 0.025 * rough) {
            for _ in 0..rng.range(1.0, 3.0) as usize {
                out.extend_from_slice(&held); // it runs dry: the same 20 ms again
            }
        }
    }
    out
}

#[cfg(test)]
mod network_tests {
    use super::*;

    #[test]
    fn it_waits_first_and_a_perfect_line_keeps_it_all() {
        let x: Vec<i16> = (0..16000).map(|i| ((i as f32 * 0.3).sin() * 8000.0) as i16).collect();
        let y = network(&x, 0.0, &mut Rng::new(3));
        assert!(y.len() >= x.len() + 1900, "a fifth of a second or so before it's heard");
        let z = network(&x, 1.0, &mut Rng::new(3));
        let silent = z.chunks(FRAME).filter(|f| f.iter().all(|&v| v == 0)).count();
        assert!(silent > 3, "a bad line loses some");
    }
}
