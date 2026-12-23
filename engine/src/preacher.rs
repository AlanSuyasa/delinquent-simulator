//! A preacher's delivery, on Klattara's voice.
//!
//! Klattara plans speech as a track of frames, each with its own pitch, loudness and tone.
//! This takes that track and preaches with it: the louder he gets, the higher and wilder his
//! pitch, and now and then a stressed word leaps up, never the same words twice. The pitch
//! bends inside the words, because the frames are only a few milliseconds apart.
//!
//! How worked up he is is his fire: 0 is reading quietly, 1 is shouting.

use klattara::{find_voice, text_frames, Frame, Synth, Voice, VoiceSettings};

use crate::synth::{peak, samples, Rng};
use crate::SR;

/// A stressed word leaping up, or now and then dropping to a growl.
struct Leap {
    at: f32,
    half: f32,
    by: f32,
}

/// The fire at each moment of a line that goes from one level to another. He holds back,
/// then lets go near the end.
pub fn fire_at(from: f32, to: f32, u: f32) -> f32 {
    from + (to - from) * u.clamp(0.0, 1.0).powf(1.4)
}

/// How loud he is at this much fire, 0 to 1.
pub fn loudness(fire: f32) -> f32 {
    0.2 + 0.8 * fire.clamp(0.0, 1.0).powf(1.3)
}

fn voice(fire: f32) -> Voice {
    let mut v = Voice::from(find_voice("Steve").expect("Klattara has Steve"));
    let f = fire as f64;
    v.pitch = 104.0;
    v.head_size = 105.0;
    v.inflection = 1.05 + 0.75 * f;
    v.pitch_shape.stress_rise *= 1.0 + 0.9 * f;
    v.pitch_shape.hat_rise *= 1.0 + 0.6 * f;
    // Slow and weighty, and slower still when he's thundering.
    v.rate = 0.92 - 0.12 * f;
    v.roughness = 2.0 + 14.0 * f;
    v
}

/// The planned speech, with the preaching in it: frames with their times in milliseconds.
pub fn delivery(text: &str, from: f32, to: f32, rng: &mut Rng) -> Vec<(f64, Frame)> {
    let mut frames = text_frames(text, &voice((from + to) / 2.0));
    let total = frames.last().map_or(0.0, |f| f.0) as f32;
    let mut leaps: Vec<Leap> = Vec::new();
    // A peak in the pitch is a stressed word: those are what he can leap on.
    let mut last = -1000.0f32;
    for i in 1..frames.len().saturating_sub(1) {
        let (t, f) = (frames[i].0 as f32, &frames[i].1);
        let top = f.av > 30.0 && f.f0 > frames[i - 1].1.f0 && f.f0 >= frames[i + 1].1.f0;
        if !top || t - last < 260.0 {
            continue;
        }
        last = t;
        let fire = fire_at(from, to, t / total);
        if rng.chance(0.12 + 0.5 * fire) {
            let by = if rng.chance(0.15) { -rng.range(0.08, 0.2) } else { rng.range(0.08, 0.2) + rng.range(0.1, 0.5) * fire };
            leaps.push(Leap { at: t, half: rng.range(130.0, 330.0), by });
        }
    }
    for (t, f) in &mut frames {
        let t = *t as f32;
        let fire = fire_at(from, to, t / total.max(1.0));
        let leap: f32 = leaps
            .iter()
            .map(|l| {
                let u = ((t - l.at) / l.half).clamp(-1.0, 1.0);
                l.by * 0.5 * (1.0 + (std::f32::consts::PI * u).cos())
            })
            .sum::<f32>()
            .clamp(-0.25, 0.75);
        if f.f0 > 0.0 {
            f.f0 = (f.f0 * (1.0 + 0.7 * fire + leap) as f64).clamp(60.0, 420.0);
        }
        if f.av > 0.0 {
            f.av += (5.0 * leap) as f64;
            // A shout is pressed and bright; a murmur is soft.
            f.oq = (f.oq - 0.14 * fire as f64).clamp(0.25, 0.9);
            f.tl = (f.tl + 5.0 - 6.0 * fire as f64).max(0.0);
        }
    }
    frames
}

/// Speak `text`, going from one level of fire to another.
pub fn preach(text: &str, from: f32, to: f32, rng: &mut Rng) -> Vec<f32> {
    let (from, to) = (from.clamp(0.0, 1.0), to.clamp(0.0, 1.0));
    let frames = delivery(text, from, to, rng);
    let Some((_, first)) = frames.first() else { return Vec::new() };
    let v = voice((from + to) / 2.0);
    let mut synth = Synth::new(SR as u32);
    synth.set_settings(VoiceSettings {
        flutter: v.flutter,
        volume: v.level,
        roughness: v.roughness / 100.0,
        vibrato_speed: v.vibrato_speed,
    });
    synth.jump_to(first);
    let mut out: Vec<f32> = Vec::new();
    for (t, frame) in &frames[1..] {
        let start = out.len();
        let end = samples(*t as f32 / 1000.0).max(start);
        out.resize(end, 0.0);
        synth.render(frame, &mut out[start..]);
    }
    let level = 0.9 / peak(&out).max(1e-6);
    let n = out.len().max(1) as f32;
    for (i, s) in out.iter_mut().enumerate() {
        *s *= level * loudness(fire_at(from, to, i as f32 / n));
    }
    out
}
