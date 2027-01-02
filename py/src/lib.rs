//! The delinquent simulator's sound engine as a Python module, `delinquent_engine`.
//!
//! It has the parts of `medbox_engine` that the shared window, menus and sounds use, and the
//! school's own synthesized sounds. World sounds go through the room's reverb.

use std::collections::HashMap;
use std::cell::RefCell;
use std::path::{Path, PathBuf};
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::Arc;
use std::time::{Duration, Instant, SystemTime, UNIX_EPOCH};

use pyo3::exceptions::{PyKeyError, PyValueError};
use pyo3::prelude::*;

use delinquent::body::{self, Throat};
use delinquent::grownups;
use delinquent::gym;
use delinquent::kitchen;
use delinquent::material::{self, Material};
use delinquent::music;
use delinquent::preacher;
use delinquent::rooms;
use delinquent::school;
use delinquent::scuffle;
use delinquent::sounder;
use delinquent::steps::{self, Shoe};
use delinquent::street;
use delinquent::synth::{set_peak, trim, Rng};
use delinquent::vape::{self, Vape};
use delinquent::{cane, SR};
use medbox_core::dsp::Biquad;
use medbox_core::media::{load, Media};
use medbox_core::{Audio, Bus, ClipCmd, Clips, Layer, Listener, Mic, Mixer, Placement};

type Pos = Option<(f32, f32, f32)>;

fn media(x: Vec<f32>) -> Arc<Media> {
    let mut samples = vec![0i16; 2 * x.len()];
    for (both, s) in samples.as_chunks_mut::<2>().0.iter_mut().zip(&x) {
        *both = [(s.clamp(-1.0, 1.0) * 32767.0) as i16; 2];
    }
    Arc::new(Media { name: String::new(), rate: SR as u32, samples, truncated: false })
}

/// The recorded footsteps for each floor the game walks on: which of sounds/dat's
/// <floor>step1 to 5 (the user, 2026-12-26, in place of the made ones).
const RECORDED_STEPS: [(&str, &str); 9] = [
    ("tile2", "tile2"), // upstairs
    ("stairs", "stairs"),
    ("tile", "cement1"), // the user picked it, 2026-12-26; the hard shoes get tile, below
    ("linoleum", "tile2"),
    ("wood", "hardwood"),
    ("concrete", "concrete"),
    ("asphalt", "pavement"),
    ("carpet", "carpet"),
    ("ladder", "ladder"),
];
/// The recorded doors with both an open and a close: door<n>open and door<n>close.
// Not 7: its opening squeals up and down like a horse (the user, 2026-12-26). Not 4: it has two closes.
const RECORDED_DOORS: [u32; 9] = [1, 2, 3, 5, 6, 8, 9, 10, 11];

/// A recording, and how loud its loudest moment is, so each can be played at a set level.
struct Take {
    media: Arc<Media>,
    peak: f32,
}

fn take(path: &Path) -> Option<Take> {
    let m = load(path).ok()?;
    let peak = m.samples.iter().fold(0i32, |p, s| p.max((*s as i32).abs())) as f32 / 32767.0;
    Some(Take { media: Arc::new(m), peak: peak.max(1e-4) })
}

/// `b` after `a` with `gap` seconds of quiet between, at `a`'s rate (both are stereo).
fn join(a: &Media, b: &Media, gap: f32) -> Media {
    let mut samples = a.samples.clone();
    samples.extend(std::iter::repeat_n(0i16, 2 * (gap * a.rate as f32) as usize));
    let step = b.rate as f64 / a.rate as f64;
    let frames = b.samples.len() / 2;
    let out = (frames as f64 / step) as usize;
    for i in 0..out {
        let p = i as f64 * step;
        let j = p as usize;
        let f = (p - j as f64) as f32;
        for c in 0..2 {
            let x0 = b.samples[2 * j.min(frames - 1) + c] as f32;
            let x1 = b.samples[2 * (j + 1).min(frames - 1) + c] as f32;
            samples.push((x0 + (x1 - x0) * f) as i16);
        }
    }
    Media { name: String::new(), rate: a.rate, samples, truncated: false }
}

/// A sound made ahead of time. Unlike the engine, it can be made on any thread.
#[pyclass(frozen)]
struct Sound {
    media: Arc<Media>,
}

#[pymethods]
impl Sound {
    #[getter]
    fn seconds(&self) -> f64 {
        self.media.seconds()
    }
}

/// Speak a line the way the science teacher preaches it, his fire going from one level to
/// another: 0 is reading quietly, 1 is shouting. The same seed reads it the same way.
#[pyfunction]
fn preach(py: Python<'_>, text: &str, from_fire: f32, to_fire: f32, seed: u32) -> Sound {
    let text = text.to_string();
    Sound { media: py.detach(move || media(preacher::preach(&text, from_fire, to_fire, &mut Rng::new(seed)))) }
}

/// A line from one of the adults, "principal" or "tvi". Any thread may make one.
#[pyfunction]
fn grownup(py: Python<'_>, text: &str, who: &str, seed: u32) -> PyResult<Sound> {
    let (text, id) = (text.to_string(), who.to_string());
    let x = py.detach(move || grownups::say(&id, &text, &mut Rng::new(seed)));
    Ok(Sound { media: media(x.ok_or_else(|| PyKeyError::new_err(format!("no grown-up {who:?}")))?) })
}

/// Your friend's ping, made to be looped: `pitch` is 1 when he's level with you.
#[pyfunction]
fn ping(pitch: f32) -> Sound {
    Sound { media: media(school::ping(pitch)) }
}

/// The hum of an empty room, to loop.
#[pyfunction]
fn room_tone(py: Python<'_>, name: &str, seed: u32) -> PyResult<Sound> {
    let id = name.to_string();
    let x = py.detach(move || rooms::tone(&id, &mut Rng::new(seed)));
    Ok(Sound { media: media(x.ok_or_else(|| PyKeyError::new_err(format!("no room {name:?}")))?) })
}

/// One of the made sounds (fx) as a sound of its own, to loop: the car wash's tunnel, its dryers.
#[pyfunction]
fn made(py: Python<'_>, name: &str, seed: u32) -> PyResult<Sound> {
    let id = name.to_string();
    let x = py.detach(move || street::fx(&id, &mut Rng::new(seed)));
    Ok(Sound { media: media(x.ok_or_else(|| PyKeyError::new_err(format!("no sound {name:?}")))?) })
}

/// A sound file (your own music for the De Facto), read on any thread. Use a thread: a song
/// takes a moment.
#[pyfunction]
fn from_file(py: Python<'_>, path: &str) -> PyResult<Sound> {
    let p = PathBuf::from(path);
    let m = py.detach(move || load(&p)).map_err(|e| PyValueError::new_err(format!("{path}: {e}")))?;
    Ok(Sound { media: Arc::new(m) })
}

/// The same sound through a wall: the lows only, quieter. Use a thread.
#[pyfunction]
fn muffle(py: Python<'_>, sound: &Sound, hz: f64) -> Sound {
    let m = sound.media.clone();
    Sound {
        media: py.detach(move || {
            let sr = m.rate as f64;
            let mut f = [Biquad::new_lowpass(sr, hz, 0.7), Biquad::new_lowpass(sr, hz, 0.7), Biquad::new_lowpass(sr, hz, 0.7), Biquad::new_lowpass(sr, hz, 0.7)];
            let mut out = m.samples.clone();
            for frame in out.chunks_exact_mut(2) {
                for c in 0..2 {
                    let x = frame[c] as f32 / 32768.0;
                    let once = f[c].process(x);
                    let y = f[2 + c].process(once);
                    frame[c] = (y.clamp(-1.0, 1.0) * 32767.0) as i16;
                }
            }
            Arc::new(Media { name: m.name.clone(), rate: m.rate, samples: out, truncated: m.truncated })
        }),
    }
}

/// The same sound as a call hears it (the user, 2026-12-29: FaceTime "like g.722"): down to 16 kHz,
/// through G.722 at 64 kbit/s and back, 50 Hz to 7 kHz. Use a thread.
/// rough (0 to 1, or below 0 for none): the network too, lag, lost packets, stutter and all.
#[pyfunction]
#[pyo3(signature = (sound, rough=-1.0, seed=1))]
fn g722(py: Python<'_>, sound: &Sound, rough: f32, seed: u32) -> Sound {
    let m = sound.media.clone();
    Sound {
        media: py.detach(move || {
            let sr = m.rate as f64;
            let edge = |sr| [Biquad::new_lowpass(sr, 7000.0, 0.54), Biquad::new_lowpass(sr, 7000.0, 1.31)];
            let (mut down, mut low) = (edge(sr), Biquad::new_highpass(sr, 50.0, 0.7));
            let mono: Vec<f32> = m.samples.chunks_exact(2).map(|f| {
                let x = 0.5 * (f[0] as f32 + f[1] as f32) / 32768.0;
                down.iter_mut().fold(low.process(x), |y, b| b.process(y))
            }).collect();
            let step = sr / delinquent::g722::RATE;
            let n = (mono.len() as f64 / step) as usize;
            let at = |v: &[f32], t: f64| {
                let i = t as usize;
                let f = (t - i as f64) as f32;
                let a = v.get(i).copied().unwrap_or(0.0);
                a + (v.get(i + 1).copied().unwrap_or(0.0) - a) * f
            };
            let wide: Vec<i16> = (0..n).map(|k| (at(&mono, k as f64 * step) * 0.9 * 32767.0).clamp(-32768.0, 32767.0) as i16).collect();
            let mut coded = delinquent::g722::round_trip(&wide);
            if rough >= 0.0 {
                coded = delinquent::g722::network(&coded, rough, &mut Rng::new(seed));
            }
            let heard: Vec<f32> = coded.iter().map(|&v| v as f32 / 32768.0 / 0.9).collect();
            let mut up = edge(sr);
            let long = (heard.len() as f64 * step) as usize;
            let mut out = Vec::with_capacity(2 * long);
            for k in 0..long {
                let y = up.iter_mut().fold(at(&heard, k as f64 / step), |y, b| b.process(y));
                let v = (y.clamp(-1.0, 1.0) * 32767.0) as i16;
                out.push(v);
                out.push(v);
            }
            Arc::new(Media { name: m.name.clone(), rate: m.rate, samples: out, truncated: m.truncated })
        }),
    }
}

/// Eight bars in the style of the "west" or "east" coast. Use a thread.
#[pyfunction]
fn beat(py: Python<'_>, kind: &str, seed: u32) -> PyResult<Sound> {
    let id = kind.to_string();
    let x = py.detach(move || kitchen::beat(&id, &mut Rng::new(seed)));
    Ok(Sound { media: media(x.ok_or_else(|| PyKeyError::new_err(format!("no beat {kind:?}")))?) })
}

/// Dr. McMillan's band, to loop. It takes a while to make: use a thread.
#[pyfunction]
fn combo(py: Python<'_>, seed: u32) -> Sound {
    Sound { media: py.detach(move || media(music::combo(&mut Rng::new(seed)))) }
}

/// The braille embosser working for this long. It takes a moment to make: use a thread.
#[pyfunction]
fn embosser(py: Python<'_>, seconds: f32, seed: u32) -> Sound {
    Sound { media: py.detach(move || media(school::embosser(seconds, &mut Rng::new(seed)))) }
}

/// The morning news sounder. The numbers pick from `sounder_parts`, and `notes` are eight steps up
/// a minor scale, or -1 for a rest. `pa` is through the school's speakers. Use a thread.
#[pyfunction]
#[pyo3(signature = (beat, bass, lead, notes, bpm, ending, cough=false, pa=false, seed=1))]
#[allow(clippy::too_many_arguments)]
fn make_sounder(py: Python<'_>, beat: usize, bass: usize, lead: usize, notes: Vec<i32>, bpm: f32, ending: usize, cough: bool, pa: bool, seed: u32) -> Sound {
    let song = sounder::Song { beat, bass, lead, notes, bpm, ending, cough };
    Sound { media: py.detach(move || media(sounder::sounder(&song, pa, &mut Rng::new(seed)))) }
}

/// The names of the beats, basses, leads and endings a sounder can have.
#[pyfunction]
fn sounder_parts() -> [Vec<&'static str>; 4] {
    [sounder::BEATS.iter().map(|b| b.0).collect(), sounder::BASSES.to_vec(), sounder::LEADS.to_vec(), sounder::ENDINGS.to_vec()]
}

/// Whether the classmates' voices, ReLoq C, were built in.
#[pyfunction]
fn has_classmates() -> bool {
    classmates::available()
}

/// A line from one of the kids in the class. `breath` goes from 0, talking, to 100, a whisper;
/// at a `speed` of 50 they talk normally. The seed moves their pitch a little. It starts with
/// the first sound, with no silence before it, so several can speak together. `excited` is 1
/// for someone who is losing it.
#[pyfunction]
#[pyo3(signature = (text, who, breath, speed, seed, excited=0))]
fn classmate(py: Python<'_>, text: &str, who: usize, breath: i32, speed: i32, seed: u32, excited: i32) -> Sound {
    let text = text.to_string();
    Sound {
        media: py.detach(move || {
            let excited = excited.clamp(0, 1);
            let pitch = Rng::new(seed).range(-3.0, 4.0) as i32 + 12 * excited;
            let (speed, lift) = (speed + 12 * excited, 38 * excited);
            let mut x = classmates::say(&text, who, classmates::Manner { breath, speed, pitch, lift });
            set_peak(&mut x, 0.9);
            let start = x.iter().position(|s| s.abs() > 0.01).unwrap_or(0);
            x.drain(..start);
            trim(&mut x);
            media(x)
        }),
    }
}

/// A line some other synth made (Cerence, from the user's own NVDA add-on): mono 16-bit samples
/// at `rate`, brought to the engine's rate and to `peak`, with the silence trimmed off.
#[pyfunction]
fn from_pcm(py: Python<'_>, pcm: Vec<u8>, rate: u32, peak: f32) -> Sound {
    Sound {
        media: py.detach(move || {
            let x: Vec<f32> = pcm.chunks_exact(2).map(|b| i16::from_le_bytes([b[0], b[1]]) as f32 / 32768.0).collect();
            let step = rate as f32 / SR;
            let n = if x.is_empty() { 0 } else { ((x.len() - 1) as f32 / step) as usize };
            let mut y: Vec<f32> = (0..n)
                .map(|k| {
                    let t = k as f32 * step;
                    let (j, f) = (t as usize, t.fract());
                    x[j] + (x[(j + 1).min(x.len() - 1)] - x[j]) * f
                })
                .collect();
            set_peak(&mut y, peak);
            let start = y.iter().position(|s| s.abs() > 0.01).unwrap_or(0);
            y.drain(..start);
            trim(&mut y);
            media(y)
        }),
    }
}

/// Say a line over the school's PA (engine/src/pa.rs, the car wash simulator's loudspeakers):
/// `voice` is the line, `room` the room you're in, `speakers` each (metres away, side -1 to 1,
/// through a wall). Stereo, to play unplaced.
/// The record under the needle (delinquent::dj::scratch): `sound` is the record, `start` where
/// the needle is in seconds, `moves` (seconds, speed from, speed to), `open` when the crossfader
/// lets it through.
#[pyfunction]
fn scratch(py: Python<'_>, sound: &Sound, start: f32, moves: Vec<(f32, f32, f32)>, open: Vec<(f32, f32)>, seed: u32) -> Sound {
    let src = sound.media.clone();
    Sound {
        media: py.detach(move || {
            let step = src.rate as f32 / SR;
            let frames = src.samples.len() / 2;
            let n = (frames as f32 / step) as usize;
            let mono: Vec<f32> = (0..n)
                .map(|k| {
                    let j = ((k as f32 * step) as usize).min(frames.saturating_sub(1));
                    (src.samples[2 * j] as f32 + src.samples[2 * j + 1] as f32) / 65536.0
                })
                .collect();
            media(delinquent::dj::scratch(&mono, start, &moves, &open, &mut Rng::new(seed)))
        }),
    }
}

#[pyfunction]
fn pa(py: Python<'_>, voice: &Sound, room: &str, speakers: Vec<(f32, f32, bool)>, seed: u32) -> Sound {
    let (src, name) = (voice.media.clone(), room.to_string());
    Sound {
        media: py.detach(move || {
            let step = src.rate as f32 / SR;
            let frames = src.samples.len() / 2;
            let n = (frames as f32 / step) as usize;
            let mono: Vec<f32> = (0..n)
                .map(|k| {
                    let j = ((k as f32 * step) as usize).min(frames.saturating_sub(1));
                    (src.samples[2 * j] as f32 + src.samples[2 * j + 1] as f32) / 65536.0
                })
                .collect();
            let spk: Vec<delinquent::pa::Speaker> = speakers.iter().map(|&(dist, side, muffled)| delinquent::pa::Speaker { dist, side, muffled }).collect();
            let (l, r) = delinquent::pa::say(&mono, &spk, &delinquent::pa::room(&name), seed);
            let mut samples = Vec::with_capacity(2 * l.len());
            for (a, b) in l.iter().zip(&r) {
                samples.push((a.clamp(-1.0, 1.0) * 32767.0) as i16);
                samples.push((b.clamp(-1.0, 1.0) * 32767.0) as i16);
            }
            Arc::new(Media { name: String::new(), rate: SR as u32, samples, truncated: false })
        }),
    }
}

/// Somebody else hitting a vape for this long, behind a stall door, and breathing it out.
#[pyfunction]
fn puff(py: Python<'_>, id: &str, seconds: f32, seed: u32) -> PyResult<Sound> {
    let kind = id.to_string();
    let x = py.detach(move || vape::puff(&kind, seconds, seed));
    Ok(Sound { media: media(x.ok_or_else(|| PyKeyError::new_err(format!("no vape {id:?}")))?) })
}

/// Whether the game is closing, and nobody needs the crowd any more.
static CLOSING: AtomicBool = AtomicBool::new(false);

/// Give up on any crowd still being made, so that closing the game doesn't wait for it.
#[pyfunction]
fn stop_crowd() {
    CLOSING.store(true, Ordering::Relaxed);
}

/// A room full of kids all talking at once, `seconds` long and made to be looped. Each line
/// is somebody, somewhere to one side and some way off. It takes seconds to make: use a thread.
#[pyfunction]
fn crowd(py: Python<'_>, lines: Vec<String>, seconds: f32, seed: u32) -> Sound {
    let made = py.detach(move || {
        let r = &mut Rng::new(seed);
        let n = (seconds.clamp(2.0, 60.0) * SR) as usize;
        let mut out = vec![0.0f32; 2 * n];
        for line in &lines {
            if CLOSING.load(Ordering::Relaxed) {
                break;
            }
            let who = r.range(0.0, classmates::CROWD as f32) as usize;
            let manner = classmates::Manner { breath: r.range(0.0, 25.0) as i32, speed: r.range(64.0, 86.0) as i32, pitch: r.range(-5.0, 6.0) as i32, lift: 0 };
            let mut x = classmates::say(line, who, manner);
            // The further off, the fainter and duller.
            let near = r.range(0.0, 1.0);
            set_peak(&mut x, 0.12 + 0.38 * near * near);
            let mut dull = Biquad::new_lowpass(SR as f64, 1500.0 + 4500.0 * near as f64, 0.6);
            let pan = r.range(0.0, std::f32::consts::FRAC_PI_2);
            let late = ((pan / std::f32::consts::FRAC_PI_4 - 1.0) * 28.0) as i32;
            let start = r.range(0.0, n as f32) as usize;
            for (i, s) in x.iter().enumerate() {
                let y = dull.process(*s);
                let at = start + i + 32;
                // Round the end and back to the beginning, so the loop has no seam.
                out[2 * ((at as i32 + late.max(0)) as usize % n)] += y * pan.cos();
                out[2 * ((at as i32 - late.min(0)) as usize % n) + 1] += y * pan.sin();
            }
        }
        set_peak(&mut out, 0.6);
        let samples = out.iter().map(|s| (s * 32767.0) as i16).collect();
        Arc::new(Media { name: String::new(), rate: SR as u32, samples, truncated: false })
    });
    Sound { media: made }
}

#[pyclass(unsendable)]
struct Engine {
    audio: Option<Audio>,
    bus: Arc<Bus>,
    mic: Arc<Mic>,
    listener: Arc<Listener>,
    clips: Clips,
    vape: Arc<vape::Params>,
    vape_place: Arc<Placement>,
    sounds: HashMap<String, Arc<Media>>,
    /// sounds/dat, once the game has said where it is, and what's been read from it.
    recordings: Option<PathBuf>,
    /// Whether steps are the recordings (the main menu's Real steps), or the made ones.
    real_steps: bool,
    takes: RefCell<HashMap<String, Option<Arc<Take>>>>,
    last_take: HashMap<String, u32>,
    /// Everything that might be playing, so that it's freed here and never on the audio thread.
    playing: Vec<Arc<Media>>,
    rng: Rng,
    next_voice: u32,
    last_beat: u32,
    last_beat_at: Instant,
    last_try: Instant,
    error: String,
}

fn material(id: &str) -> PyResult<&'static Material> {
    material::find(id).ok_or_else(|| PyKeyError::new_err(format!("no material {id:?}")))
}

fn shoe(id: &str) -> PyResult<&'static Shoe> {
    steps::find(id).ok_or_else(|| PyKeyError::new_err(format!("no shoe {id:?}")))
}

impl Engine {
    fn start_audio(&mut self) -> Result<(), String> {
        let (clips, rx) = Clips::new();
        let (bus, listener) = (self.bus.clone(), self.listener.clone());
        let (params, place) = (self.vape.clone(), self.vape_place.clone());
        params.pulling.set(false);
        let audio = Audio::start(self.mic.clone(), move |sr| {
            let mut mixer = Mixer::new(sr, bus).with_listener(listener).with_clips(rx);
            mixer.add_placed(Box::new(Vape::new(sr, params)), place);
            mixer
        })?;
        self.clips = clips;
        self.audio = Some(audio);
        self.last_beat_at = Instant::now();
        Ok(())
    }

    /// One of the recordings in sounds/dat by name (without .ogg), read once.
    fn recorded(&self, name: &str) -> Option<Arc<Take>> {
        let dir = self.recordings.as_ref()?;
        let mut takes = self.takes.borrow_mut();
        takes.entry(name.to_string()).or_insert_with(|| take(&dir.join(format!("{name}.ogg"))).map(Arc::new)).clone()
    }

    /// One of 1 to `n`, never the same as last time for `what`.
    fn fresh(&mut self, what: &str, n: u32) -> u32 {
        let last = self.last_take.get(what).copied().unwrap_or(0);
        let mut k = 1 + (self.rng.range(0.0, n as f32 - 0.001) as u32).min(n - 1);
        if k == last && n > 1 {
            k = k % n + 1;
        }
        self.last_take.insert(what.to_string(), k);
        k
    }

    fn send(&mut self, sound: Arc<Media>, gain: f32, pos: Pos, looping: bool, layer: Layer) -> u32 {
        let id = self.next_voice;
        self.next_voice = self.next_voice.wrapping_add(1).max(1);
        self.playing.push(sound.clone());
        self.clips.send(ClipCmd::Play { id, sound, gain, pos: pos.map(|p| [p.0, p.1, p.2]), looping, layer });
        id
    }

    /// Play a sound just made. Returns its length in seconds.
    fn emit(&mut self, x: Vec<f32>, gain: f32, pos: Pos) -> f32 {
        let seconds = x.len() as f32 / SR;
        self.send(media(x), gain, pos, false, Layer::World);
        seconds
    }
}

#[pymethods]
impl Engine {
    #[new]
    fn new() -> Self {
        let seed = SystemTime::now().duration_since(UNIX_EPOCH).map_or(1, |d| d.subsec_nanos() ^ d.as_secs() as u32);
        let place = Placement::new();
        // The vape is at your lips.
        place.y.set(0.2);
        place.z.set(1.6);
        place.spatial.set(true);
        let mut e = Engine {
            audio: None,
            bus: Arc::new(Bus::new()),
            mic: Arc::new(Mic::new()),
            listener: Arc::new(Listener::new()),
            clips: Clips::new().0,
            vape: Arc::new(vape::Params::new()),
            vape_place: Arc::new(place),
            sounds: HashMap::new(),
            recordings: None,
            real_steps: true,
            takes: RefCell::new(HashMap::new()),
            last_take: HashMap::new(),
            playing: Vec::new(),
            rng: Rng::new(seed),
            next_voice: 1,
            last_beat: u32::MAX,
            last_beat_at: Instant::now(),
            last_try: Instant::now(),
            error: String::new(),
        };
        if let Err(err) = e.start_audio() {
            e.error = err;
        }
        e
    }

    // ----------------------------------------------------------------- what the shared game code uses

    fn output_name(&self) -> Option<String> {
        self.audio.as_ref().map(|a| a.device_name.clone())
    }
    /// Why the sound card could not start, or an empty string.
    fn error(&self) -> String {
        self.error.clone()
    }
    /// Call a few times a second: reconnects a lost sound card. Returns what to say.
    fn check(&mut self) -> Option<String> {
        self.playing.retain(|s| Arc::strong_count(s) > 1);
        let beat = self.bus.heartbeat.get();
        if beat != self.last_beat {
            self.last_beat = beat;
            self.last_beat_at = Instant::now();
        }
        let mut said = None;
        if self.audio.as_ref().is_some_and(|a| a.failed() || self.last_beat_at.elapsed() > Duration::from_secs(2)) {
            self.audio = None;
            self.last_try = Instant::now() - Duration::from_secs(10);
            said = Some("Sound output lost. Reconnecting.".to_string());
        }
        if self.audio.is_none() && self.last_try.elapsed() > Duration::from_secs(2) {
            self.last_try = Instant::now();
            if self.start_audio().is_ok() {
                said = Some(format!("Sound output reconnected: {}.", self.output_name().unwrap_or_default()));
            }
        }
        said
    }
    /// There are no medbox devices here; the shared main loop asks.
    fn devices(&self) -> Vec<String> {
        Vec::new()
    }

    #[getter]
    fn get_master(&self) -> f32 {
        self.bus.master.get()
    }
    #[setter]
    fn set_master(&self, v: f32) {
        self.bus.master.set(v.clamp(0.0, 1.0));
    }
    #[getter]
    fn get_interface(&self) -> f32 {
        self.bus.interface.get()
    }
    #[setter]
    fn set_interface(&self, v: f32) {
        self.bus.interface.set(v.clamp(0.0, 1.0));
    }
    /// How much the world swims, 0 to 1.
    #[getter]
    fn get_swim(&self) -> f32 {
        self.bus.swim.get()
    }
    #[setter]
    fn set_swim(&self, v: f32) {
        self.bus.swim.set(v.clamp(0.0, 1.0));
    }
    /// Whether the world is stopped where it is. Menus still sound.
    #[getter]
    fn get_frozen(&self) -> bool {
        self.bus.frozen.get()
    }
    #[setter]
    fn set_frozen(&self, v: bool) {
        self.bus.frozen.set(v);
    }
    /// Output peak level, 0 to 1.
    fn level(&self) -> f32 {
        self.bus.level.get()
    }

    /// Decode a sound file once and keep it. Returns its key for `play`.
    fn load(&mut self, path: &str) -> PyResult<String> {
        if !self.sounds.contains_key(path) {
            let m = load(Path::new(path)).map_err(|e| PyValueError::new_err(format!("{path}: {e}")))?;
            self.sounds.insert(path.to_string(), Arc::new(m));
        }
        Ok(path.to_string())
    }
    #[pyo3(signature = (key, gain=1.0, pos=None, interface=false, looping=false))]
    fn play(&mut self, key: &str, gain: f32, pos: Pos, interface: bool, looping: bool) -> PyResult<u32> {
        let sound = self.sounds.get(key).cloned().ok_or_else(|| PyKeyError::new_err(format!("not loaded: {key}")))?;
        Ok(self.send(sound, gain, pos, looping, if interface { Layer::Interface } else { Layer::World }))
    }
    /// Play a sound made ahead of time. Returns an id for `stop` and `move_sound`.
    #[pyo3(signature = (sound, gain=1.0, pos=None, looping=false))]
    fn play_made(&mut self, sound: &Sound, gain: f32, pos: Pos, looping: bool) -> u32 {
        self.send(sound.media.clone(), gain, pos, looping, Layer::World)
    }
    /// Change how loud a sound that is playing is.
    fn sound_gain(&self, id: u32, gain: f32) {
        self.clips.send(ClipCmd::Gain { id, gain });
    }
    /// Move a sound that is playing, and change how loud it is.
    fn move_sound(&self, id: u32, gain: f32, pos: (f32, f32, f32)) {
        self.clips.send(ClipCmd::Move { id, pos: [pos.0, pos.1, pos.2] });
        self.clips.send(ClipCmd::Gain { id, gain });
    }
    fn stop(&self, id: u32) {
        self.clips.send(ClipCmd::Stop { id });
    }
    /// Stop every world sound.
    fn hush(&self) {
        self.clips.send(ClipCmd::StopAll { layer: Layer::World });
    }

    /// The room you are in, as in `medbox_engine`.
    #[pyo3(signature = (size=1.0, decay=0.8, damp=0.4, wet=0.0, predelay_ms=10.0))]
    fn room(&self, size: f32, decay: f32, damp: f32, wet: f32, predelay_ms: f32) {
        let r = &self.bus.room;
        r.size.set(size);
        r.decay.set(decay);
        r.damp.set(damp);
        r.wet.set(wet);
        r.predelay_ms.set(predelay_ms);
    }

    /// Where you are, in metres: `x` along the scene and `height` up it. The listener is
    /// `back` metres away from the scene, always facing it, so left is always left. Your vape
    /// stays at your lips.
    fn stand(&self, x: f32, height: f32, back: f32) {
        self.listener.set(x, -back, height + 1.6, 0.0);
        self.vape_place.x.set(x);
        self.vape_place.y.set(0.2 - back);
        self.vape_place.z.set(height + 1.6);
    }

    // ----------------------------------------------------------------- the school's sounds
    // Each makes a new sound, plays it, and returns its length in seconds.

    /// (id, name, whether you can walk on it)
    fn materials(&self) -> Vec<(String, String, bool)> {
        material::MATERIALS.iter().map(|m| (m.id.into(), m.name.into(), m.walk)).collect()
    }
    /// (id, name)
    fn shoes(&self) -> Vec<(String, String)> {
        steps::SHOES.iter().map(|s| (s.id.into(), s.name.into())).collect()
    }

    #[pyo3(signature = (material_id, strength=0.5, gain=1.0, pos=None))]
    fn tap(&mut self, material_id: &str, strength: f32, gain: f32, pos: Pos) -> PyResult<f32> {
        let x = cane::tap(material(material_id)?, strength, &mut self.rng);
        Ok(self.emit(x, gain, pos))
    }
    #[pyo3(signature = (material_id, seconds=0.7, gain=1.0, pos=None))]
    fn sweep(&mut self, material_id: &str, seconds: f32, gain: f32, pos: Pos) -> PyResult<f32> {
        let x = cane::sweep(material(material_id)?, seconds, &mut self.rng);
        Ok(self.emit(x, gain, pos))
    }
    #[pyo3(signature = (gain=1.0, pos=None))]
    fn swish(&mut self, gain: f32, pos: Pos) -> f32 {
        let x = cane::swish(&mut self.rng);
        self.emit(x, gain, pos)
    }
    #[pyo3(signature = (material_id, gain=1.0, pos=None))]
    fn hook(&mut self, material_id: &str, gain: f32, pos: Pos) -> PyResult<f32> {
        let x = cane::hook(material(material_id)?, &mut self.rng);
        Ok(self.emit(x, gain, pos))
    }
    #[pyo3(signature = (metres=3.0, gain=1.0, pos=None))]
    fn pull_across(&mut self, metres: f32, gain: f32, pos: Pos) -> f32 {
        let x = cane::pull(metres, &mut self.rng);
        self.emit(x, gain, pos)
    }
    /// Fold the cane up, or shake it out.
    fn fold(&mut self, up: bool) -> f32 {
        let x = cane::fold(up, &mut self.rng);
        self.emit(x, 1.0, None)
    }
    /// One footstep. `effort` is about 0.15 sneaking, 0.5 walking and 1 running.
    #[pyo3(signature = (material_id, shoe_id="sneakers", effort=0.5, gain=1.0, pos=None))]
    fn step(&mut self, material_id: &str, shoe_id: &str, effort: f32, gain: f32, pos: Pos) -> PyResult<f32> {
        let m = material(material_id)?;
        let shoe = shoe(shoe_id)?;
        // On tile the principal's hard shoes are the tile recording, as in the anime's episode 7,
        // and everybody else cement1 (the user, 2026-12-26).
        let recorded = if shoe.id == "dress" && material_id == "tile" {
            Some("tile")
        } else {
            RECORDED_STEPS.iter().find(|(id, _)| *id == material_id).map(|&(_, floor)| floor)
        };
        if let Some(floor) = recorded.filter(|_| self.real_steps) {
            let k = self.fresh(floor, 5);
            if let Some(t) = self.recorded(&format!("{floor}step{k}")) {
                // As loud as the made steps were: quieter sneaking, quieter floors, but never silent.
                let e = effort.clamp(0.05, 1.0);
                let hard = if shoe.id == "sneakers" { 1.0 } else { 1.15 };
                let level = ((0.12 + 0.6 * e) * (0.45 + 0.75 * m.level) * self.rng.range(0.88, 1.05) * hard).min(0.95);
                let seconds = t.media.samples.len() as f32 / 2.0 / t.media.rate as f32;
                self.send(t.media.clone(), gain * level / t.peak, pos, false, Layer::World);
                return Ok(seconds);
            }
        }
        let x = steps::step(m, shoe, effort, &mut self.rng);
        Ok(self.emit(x, gain, pos))
    }
    /// Seconds between footsteps at this effort.
    fn pace(&self, effort: f32) -> f32 {
        steps::pace(effort)
    }
    #[pyo3(signature = (strength=0.5, held_in=false, pitch=135.0, size=1.06, gain=1.0, pos=None))]
    fn cough(&mut self, strength: f32, held_in: bool, pitch: f32, size: f32, gain: f32, pos: Pos) -> f32 {
        let throat = Throat { pitch: pitch.clamp(60.0, 400.0), size: size.clamp(0.8, 1.5) };
        let x = body::cough(throat, strength, held_in, &mut self.rng);
        self.emit(x, gain, pos)
    }

    #[pyo3(signature = (seconds=2.0, gain=1.0, pos=None))]
    fn bell(&mut self, seconds: f32, gain: f32, pos: Pos) -> f32 {
        let x = school::bell(seconds, &mut self.rng);
        self.emit(x, gain, pos)
    }
    #[pyo3(signature = (gain=1.0, pos=None))]
    fn page(&mut self, gain: f32, pos: Pos) -> f32 {
        let x = school::page(&mut self.rng);
        self.emit(x, gain, pos)
    }

    #[pyo3(signature = (strength=0.7, gain=1.0, pos=None))]
    fn thud(&mut self, strength: f32, gain: f32, pos: Pos) -> f32 {
        let x = scuffle::thud(strength, &mut self.rng);
        self.emit(x, gain, pos)
    }
    /// One stroke of chalk on the board.
    #[pyo3(signature = (gain=1.0, pos=None))]
    fn chalk(&mut self, gain: f32, pos: Pos) -> f32 {
        let x = scuffle::chalk(&mut self.rng);
        self.emit(x, gain, pos)
    }
    #[pyo3(signature = (gain=1.0, pos=None))]
    fn munch(&mut self, gain: f32, pos: Pos) -> f32 {
        let x = scuffle::munch(&mut self.rng);
        self.emit(x, gain, pos)
    }
    /// A dropped lunch tray.
    #[pyo3(signature = (gain=1.0, pos=None))]
    fn crash(&mut self, gain: f32, pos: Pos) -> f32 {
        let x = scuffle::crash(&mut self.rng);
        self.emit(x, gain, pos)
    }
    /// One press on a Perkins brailler, or the last one on a line, with its bell.
    #[pyo3(signature = (end=false, gain=1.0, pos=None))]
    fn perkins(&mut self, end: bool, gain: f32, pos: Pos) -> f32 {
        let x = school::perkins(end, &mut self.rng);
        self.emit(x, gain, pos)
    }
    #[pyo3(signature = (gain=1.0, pos=None))]
    fn door(&mut self, gain: f32, pos: Pos) -> f32 {
        // A real door, opened and let go (the user, 2026-12-26: better door sounds).
        let k = RECORDED_DOORS[self.fresh("door", RECORDED_DOORS.len() as u32) as usize - 1];
        if let (Some(open), Some(close)) = (self.recorded(&format!("door{k}open")), self.recorded(&format!("door{k}close"))) {
            let gap = self.rng.range(0.5, 1.1);
            let both = join(&open.media, &close.media, gap);
            let seconds = both.samples.len() as f32 / 2.0 / both.rate as f32;
            let peak = open.peak.max(close.peak);
            self.send(Arc::new(both), gain * 0.8 / peak, pos, false, Layer::World);
            return seconds;
        }
        let x = school::door(&mut self.rng);
        self.emit(x, gain, pos)
    }

    /// Where the recordings are (the game's sounds/dat). Until then the made sounds play.
    fn set_recordings(&mut self, folder: &str) {
        self.recordings = Some(PathBuf::from(folder));
        self.takes.borrow_mut().clear();
    }

    /// Real steps on or off: the recordings, or the made steps.
    fn set_real_steps(&mut self, on: bool) {
        self.real_steps = on;
    }

    /// One of the sounds of the street, the back room or your house, by name.
    #[pyo3(signature = (name, gain=1.0, pos=None))]
    fn fx(&mut self, name: &str, gain: f32, pos: Pos) -> PyResult<f32> {
        let x = street::fx(name, &mut self.rng).ok_or_else(|| PyKeyError::new_err(format!("no sound {name:?}")))?;
        Ok(self.emit(x, gain, pos))
    }
    /// (name, what it is)
    fn fx_names(&self) -> Vec<(&'static str, &'static str)> {
        street::FX.iter().chain(kitchen::FX.iter()).chain(gym::FX.iter()).chain(delinquent::strip::FX.iter()).chain(delinquent::club::FX.iter()).chain(delinquent::dj::FX.iter()).chain(delinquent::tube::FX.iter()).copied().collect()
    }
    /// Seconds from the start of the "car" sound until it's in front of you.
    fn car_pass(&self) -> f32 {
        street::CAR_PASS
    }

    /// (id, name)
    fn vapes(&self) -> Vec<(String, String)> {
        vape::KINDS[..vape::VAPES].iter().map(|k| (k.id.into(), k.name.into())).collect()
    }
    /// Start pulling on a vape. It goes on until `vape_release`, or until you run out of lungs.
    fn vape_press(&self, id: &str) -> PyResult<()> {
        let i = vape::KINDS.iter().position(|k| k.id == id).ok_or_else(|| PyKeyError::new_err(format!("no vape {id:?}")))?;
        self.vape.kind.set(i as u32);
        self.vape.press();
        Ok(())
    }
    /// Let go. Returns how long the pull was; the breath out follows by itself.
    fn vape_release(&self) -> f32 {
        self.vape.release()
    }
    /// Change how long a pull can be and how long it's held in, in seconds. With neither, back to normal.
    #[pyo3(signature = (longest=vape::MAX_PULL, hold=vape::HOLD))]
    fn vape_limits(&self, longest: f32, hold: f32) {
        self.vape.longest.set(longest);
        self.vape.hold.set(hold);
    }
    /// "", "pulling", "holding" or "exhaling".
    fn vape_phase(&self) -> &'static str {
        ["", "pulling", "holding", "exhaling"][(self.vape.phase.get() as usize).min(3)]
    }
    /// A pull longer than this many seconds is a blinker.
    fn blinker_seconds(&self) -> f32 {
        vape::BLINKER
    }
    /// Seconds from letting go until the breath is all out.
    fn breath_seconds(&self, pull: f32) -> f32 {
        vape::HOLD + vape::exhale_seconds(pull)
    }
}

#[pymodule]
fn delinquent_engine(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_class::<Engine>()?;
    m.add_class::<Sound>()?;
    m.add_function(wrap_pyfunction!(preach, m)?)?;
    m.add_function(wrap_pyfunction!(has_classmates, m)?)?;
    m.add_function(wrap_pyfunction!(ping, m)?)?;
    m.add_function(wrap_pyfunction!(grownup, m)?)?;
    m.add_function(wrap_pyfunction!(crowd, m)?)?;
    m.add_function(wrap_pyfunction!(puff, m)?)?;
    m.add_function(wrap_pyfunction!(stop_crowd, m)?)?;
    m.add_function(wrap_pyfunction!(make_sounder, m)?)?;
    m.add_function(wrap_pyfunction!(sounder_parts, m)?)?;
    m.add_function(wrap_pyfunction!(embosser, m)?)?;
    m.add_function(wrap_pyfunction!(combo, m)?)?;
    m.add_function(wrap_pyfunction!(room_tone, m)?)?;
    m.add_function(wrap_pyfunction!(made, m)?)?;
    m.add_function(wrap_pyfunction!(beat, m)?)?;
    m.add_function(wrap_pyfunction!(classmate, m)?)?;
    m.add_function(wrap_pyfunction!(from_pcm, m)?)?;
    m.add_function(wrap_pyfunction!(from_file, m)?)?;
    m.add_function(wrap_pyfunction!(muffle, m)?)?;
    m.add_function(wrap_pyfunction!(g722, m)?)?;
    m.add_function(wrap_pyfunction!(pa, m)?)?;
    m.add_function(wrap_pyfunction!(scratch, m)?)?;
    Ok(())
}
