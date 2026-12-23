//! Plays the game's sound files: footsteps, menu sounds, doors. The game decides what to
//! play and where; the files live in the game's folders, not here.
//!
//! The game sends commands down a channel. The audio thread picks them up at the start of
//! each block, so nothing waits on a lock.

use std::sync::mpsc::{channel, Receiver, Sender};
use std::sync::Arc;

use crate::media::Media;
use crate::space::{spot, Panner};

/// Which volume a sound follows.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Layer {
    /// Part of the world, like a footstep or a door: master volume, and placed in 3D if it
    /// has a position.
    World,
    /// The interface, like a menu tick: its own volume, never placed.
    Interface,
}

pub enum ClipCmd {
    Play { id: u32, sound: Arc<Media>, gain: f32, pos: Option<[f32; 3]>, looping: bool, layer: Layer },
    Stop { id: u32 },
    Move { id: u32, pos: [f32; 3] },
    Gain { id: u32, gain: f32 },
    StopAll { layer: Layer },
}

/// The game's end of the channel.
#[derive(Clone)]
pub struct Clips {
    tx: Sender<ClipCmd>,
}

impl Clips {
    /// A new channel: the sending end for the game, the receiving end for a mixer.
    pub fn new() -> (Clips, Receiver<ClipCmd>) {
        let (tx, rx) = channel();
        (Clips { tx }, rx)
    }

    pub fn send(&self, cmd: ClipCmd) {
        // If the mixer is gone (the sound card went away) the command is simply dropped.
        let _ = self.tx.send(cmd);
    }
}

struct Voice {
    id: u32,
    sound: Arc<Media>,
    pos: f64,
    gain: f32,
    place: Option<[f32; 3]>,
    looping: bool,
    layer: Layer,
    panner: Panner,
}

/// The audio thread's end: the voices that are playing.
pub struct ClipPlayer {
    rx: Receiver<ClipCmd>,
    voices: Vec<Voice>,
    sr: f64,
    mono: Vec<f32>,
}

/// More voices than this at once and the oldest is dropped.
const MAX_VOICES: usize = 96;

impl ClipPlayer {
    pub fn new(sr: f64, rx: Receiver<ClipCmd>) -> Self {
        ClipPlayer { rx, voices: Vec::with_capacity(MAX_VOICES), sr, mono: Vec::with_capacity(8192) }
    }

    fn take_commands(&mut self) {
        while let Ok(cmd) = self.rx.try_recv() {
            match cmd {
                ClipCmd::Play { id, sound, gain, pos, looping, layer } => {
                    if self.voices.len() >= MAX_VOICES {
                        self.voices.remove(0);
                    }
                    let place = if layer == Layer::World { pos } else { None };
                    self.voices.push(Voice { id, sound, pos: 0.0, gain, place, looping, layer, panner: Panner::new() });
                }
                ClipCmd::Stop { id } => self.voices.retain(|v| v.id != id),
                ClipCmd::Move { id, pos } => {
                    for v in self.voices.iter_mut().filter(|v| v.id == id && v.layer == Layer::World) {
                        v.place = Some(pos);
                    }
                }
                ClipCmd::Gain { id, gain } => {
                    for v in self.voices.iter_mut().filter(|v| v.id == id) {
                        v.gain = gain;
                    }
                }
                ClipCmd::StopAll { layer } => self.voices.retain(|v| v.layer != layer),
            }
        }
    }

    /// Add one block of every voice into `world` and `interface` (interleaved stereo, the
    /// same length). Returns true if anything played on the interface layer.
    pub fn render(&mut self, world: &mut [f32], interface: &mut [f32], listener: [f32; 4]) -> bool {
        self.render_layers(Some(world), interface, listener)
    }

    /// Only the interface, with every world sound left waiting where it is.
    pub fn render_interface(&mut self, interface: &mut [f32]) -> bool {
        self.render_layers(None, interface, [0.0; 4])
    }

    fn render_layers(&mut self, mut world: Option<&mut [f32]>, interface: &mut [f32], listener: [f32; 4]) -> bool {
        self.take_commands();
        let frames = interface.len() / 2;
        let mut interface_used = false;
        let sr = self.sr;
        let mut i = 0;
        while i < self.voices.len() {
            let v = &mut self.voices[i];
            let m = &v.sound;
            let n = m.frames();
            let ratio = m.rate as f64 / sr;
            let mut ended = n < 2;
            let out = match (v.layer, world.as_deref_mut()) {
                (Layer::Interface, _) => &mut *interface,
                (Layer::World, Some(world)) => world,
                (Layer::World, None) => {
                    i += 1;
                    continue;
                }
            };
            if v.layer == Layer::Interface {
                interface_used = true;
            }
            match v.place {
                None => {
                    for frame in out.as_chunks_mut::<2>().0.iter_mut().take(frames) {
                        if ended {
                            break;
                        }
                        let s = frame_at(m, v.pos);
                        frame[0] += s[0] * v.gain;
                        frame[1] += s[1] * v.gain;
                        v.pos += ratio;
                        if v.pos as usize + 1 >= n {
                            if v.looping {
                                v.pos = 0.0;
                            } else {
                                ended = true;
                            }
                        }
                    }
                }
                Some(p) => {
                    self.mono.clear();
                    for _ in 0..frames {
                        if ended {
                            self.mono.push(0.0);
                            continue;
                        }
                        let s = frame_at(m, v.pos);
                        self.mono.push((s[0] + s[1]) * 0.5 * v.gain);
                        v.pos += ratio;
                        if v.pos as usize + 1 >= n {
                            if v.looping {
                                v.pos = 0.0;
                            } else {
                                ended = true;
                            }
                        }
                    }
                    let target = spot(listener, p, sr as f32);
                    v.panner.add(self.mono.iter().copied(), out, target);
                }
            }
            if ended {
                self.voices.swap_remove(i);
            } else {
                i += 1;
            }
        }
        interface_used
    }
}

#[inline]
fn frame_at(m: &Media, pos: f64) -> [f32; 2] {
    let i = pos as usize;
    let fr = pos.fract() as f32;
    let a = m.frame(i);
    let b = m.frame((i + 1).min(m.frames() - 1));
    [a[0] + (b[0] - a[0]) * fr, a[1] + (b[1] - a[1]) * fr]
}
