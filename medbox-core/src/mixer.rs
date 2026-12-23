//! Devices, and the mixer that adds them up.

use std::sync::mpsc::{Receiver, Sender};
use std::sync::Arc;

use crate::atomic::{AB, AF32, AU32};
use crate::clips::{ClipCmd, ClipPlayer};
use crate::dsp::Biquad;
use crate::room::{RoomParams, RoomReverb};
use crate::space::{spot, Listener, Panner, Placement};
use crate::swim::Swim;

/// Anything that makes sound: a scanner, a monitor, a pump.
///
/// `render` runs on the audio thread, so it must not block, allocate or lock for long.
pub trait Device: Send {
    /// The device's name, as the console shows it, such as "MRI scanner".
    fn name(&self) -> &str;

    /// Write this device's sound for one block into `out`, as interleaved stereo frames
    /// (left, right, left, right...). `out` holds the previous contents: overwrite every
    /// sample. Levels are before master volume: the mixer applies that.
    fn render(&mut self, out: &mut [f32]);
}

/// The mixer's shared settings and status, read and written from the console.
pub struct Bus {
    /// Master volume for the world (devices and world sounds), 0 to 1.
    pub master: AF32,
    /// Volume of interface sounds (menu ticks and the like), 0 to 1.
    pub interface: AF32,
    /// Output peak level, 0 to 1, falling back slowly. For a level meter.
    pub level: AF32,
    /// Counts audio callbacks. If it stops moving, the sound card has gone away.
    pub heartbeat: AU32,
    /// The room you are in: its reverb on everything placed in the world.
    pub room: RoomParams,
    /// How much the world swims (see `swim`), 0 to 1. The interface never does.
    pub swim: AF32,
    /// Stops the world where it is, halfway through whatever it was saying, until this is false
    /// again. The interface still sounds.
    pub frozen: AB,
}

impl Bus {
    pub fn new() -> Self {
        Bus { master: AF32::new(0.5), interface: AF32::new(0.6), level: AF32::new(0.0), heartbeat: AU32::new(0), room: RoomParams::new(), swim: AF32::new(0.0), frozen: AB::new(false) }
    }
}

impl Default for Bus {
    fn default() -> Self {
        Self::new()
    }
}

/// The last stage before the sound card: DC removal, master volume and a soft limiter
/// that keeps the output inside full scale.
pub struct OutputStage {
    dc_block: [Biquad; 2],
}

impl OutputStage {
    pub fn new(sr: f64) -> Self {
        OutputStage { dc_block: [Biquad::new_highpass(sr, 25.0, 0.707); 2] }
    }

    /// Process interleaved stereo in place. Returns the block's peak level.
    pub fn process(&mut self, buf: &mut [f32], master: f32) -> f32 {
        self.process_with(buf, master, None)
    }

    /// As `process`, adding an interface layer at its own volume after the master volume,
    /// so the world can be turned down without losing the menus.
    pub fn process_with(&mut self, buf: &mut [f32], master: f32, interface: Option<(&[f32], f32)>) -> f32 {
        let mut peak = 0.0f32;
        match interface {
            None => {
                for frame in buf.as_chunks_mut::<2>().0 {
                    for c in 0..2 {
                        let y = self.dc_block[c].process(frame[c]) * master * 1.6;
                        let y = y.tanh() * 0.9;
                        peak = peak.max(y.abs());
                        frame[c] = y;
                    }
                }
            }
            Some((ui, vol)) => {
                for (frame, u) in buf.as_chunks_mut::<2>().0.iter_mut().zip(ui.as_chunks::<2>().0) {
                    for c in 0..2 {
                        let y = self.dc_block[c].process(frame[c]) * master * 1.6 + u[c] * vol * 1.6;
                        let y = y.tanh() * 0.9;
                        peak = peak.max(y.abs());
                        frame[c] = y;
                    }
                }
            }
        }
        peak
    }
}

/// Changes to the mixer's devices while it plays.
pub enum DeviceCmd {
    Add(Box<dyn Device>, Arc<Placement>),
    /// Take out the device with this placement.
    Remove(Arc<Placement>),
}

/// Most devices a mixer is ready for without allocating on the audio thread.
const SLOTS: usize = 256;

struct Slot {
    device: Box<dyn Device>,
    place: Option<Arc<Placement>>,
    panner: Panner,
}

impl Slot {
    fn spatial(&self) -> bool {
        self.place.as_ref().is_some_and(|p| p.spatial.get())
    }
}

/// Adds every device's sound and the game's sound files, and sends the sum through the
/// output stage.
pub struct Mixer {
    slots: Vec<Slot>,
    scratch: Vec<f32>,
    interface: Vec<f32>,
    /// Everything placed in the world, before it is added to the output: the reverb's input.
    world: Vec<f32>,
    room: RoomReverb,
    swim: Swim,
    /// Whether the last block left the world stopped.
    stopped: bool,
    stage: OutputStage,
    bus: Arc<Bus>,
    listener: Arc<Listener>,
    clips: Option<ClipPlayer>,
    commands: Option<Receiver<DeviceCmd>>,
    /// Removed devices go back to the console thread to be dropped there.
    trash: Option<Sender<Box<dyn Device>>>,
    sr: f64,
}

impl Mixer {
    pub fn new(sr: f64, bus: Arc<Bus>) -> Self {
        Mixer {
            slots: Vec::with_capacity(SLOTS),
            scratch: Vec::with_capacity(16384),
            interface: Vec::with_capacity(16384),
            world: Vec::with_capacity(16384),
            room: RoomReverb::new(sr),
            swim: Swim::new(sr),
            stopped: false,
            stage: OutputStage::new(sr),
            bus,
            listener: Arc::new(Listener::new()),
            clips: None,
            commands: None,
            trash: None,
            sr,
        }
    }

    /// Take devices added and removed through this channel while playing. Removed devices
    /// are sent to `trash`, so they are freed off the audio thread.
    pub fn with_commands(mut self, rx: Receiver<DeviceCmd>, trash: Sender<Box<dyn Device>>) -> Self {
        self.commands = Some(rx);
        self.trash = Some(trash);
        self
    }

    pub fn len(&self) -> usize {
        self.slots.len()
    }

    pub fn is_empty(&self) -> bool {
        self.slots.is_empty()
    }

    /// Follow this listener for placed devices and sounds.
    pub fn with_listener(mut self, listener: Arc<Listener>) -> Self {
        self.listener = listener;
        self
    }

    /// Play the game's sound files sent down this channel (see `Clips::new`).
    pub fn with_clips(mut self, rx: Receiver<ClipCmd>) -> Self {
        self.clips = Some(ClipPlayer::new(self.sr, rx));
        self
    }

    /// Add a device that is always heard as it renders itself.
    pub fn add(&mut self, device: Box<dyn Device>) {
        self.slots.push(Slot { device, place: None, panner: Panner::new() });
    }

    /// Add a device that can be placed in the world.
    pub fn add_placed(&mut self, device: Box<dyn Device>, place: Arc<Placement>) {
        self.slots.push(Slot { device, place: Some(place), panner: Panner::new() });
    }

    /// Fill `out` with interleaved stereo frames.
    pub fn render(&mut self, out: &mut [f32]) {
        let bus = &self.bus;
        bus.heartbeat.set(bus.heartbeat.get().wrapping_add(1));
        let frozen = bus.frozen.get();
        if frozen && self.stopped {
            out.fill(0.0);
            let mut interface_used = false;
            if let Some(clips) = self.clips.as_mut() {
                self.interface.clear();
                self.interface.resize(out.len(), 0.0);
                interface_used = clips.render_interface(&mut self.interface);
            }
            let ui = interface_used.then(|| (&self.interface[..], bus.interface.get()));
            let peak = self.stage.process_with(out, bus.master.get(), ui);
            bus.level.set(peak.max(bus.level.get() * 0.85));
            return;
        }
        let l = &self.listener;
        let listener = [l.x.get(), l.y.get(), l.z.get(), l.yaw.get()];
        let sr = self.sr as f32;
        if let Some(rx) = &self.commands {
            while let Ok(cmd) = rx.try_recv() {
                match cmd {
                    DeviceCmd::Add(device, place) => {
                        self.slots.push(Slot { device, place: Some(place), panner: Panner::new() })
                    }
                    DeviceCmd::Remove(place) => {
                        if let Some(i) = self.slots.iter().position(|s| s.place.as_ref().is_some_and(|p| Arc::ptr_eq(p, &place))) {
                            let slot = self.slots.remove(i);
                            if let Some(t) = &self.trash {
                                let _ = t.send(slot.device);
                            }
                        }
                    }
                }
            }
        }

        // An unplaced first device writes straight into the output; the rest are added.
        let direct = matches!(self.slots.first(), Some(s) if !s.spatial() && s.place.as_ref().is_none_or(|p| p.gain.get() >= 1.0));
        if direct {
            self.slots[0].device.render(out);
        } else {
            out.fill(0.0);
        }
        self.world.clear();
        self.world.resize(out.len(), 0.0);
        for slot in self.slots.iter_mut().skip(direct as usize) {
            self.scratch.resize(out.len(), 0.0);
            slot.device.render(&mut self.scratch);
            let gain = slot.place.as_ref().map_or(1.0, |p| p.gain.get());
            match slot.place.as_ref().filter(|p| p.spatial.get()) {
                Some(p) => {
                    let target = spot(listener, [p.x.get(), p.y.get(), p.z.get()], sr);
                    let mono = self.scratch.as_chunks::<2>().0.iter().map(|f| (f[0] + f[1]) * 0.5 * gain);
                    slot.panner.add(mono, &mut self.world, target);
                }
                None => {
                    for (o, s) in out.iter_mut().zip(&self.scratch) {
                        *o += s * gain;
                    }
                }
            }
        }

        let mut interface_used = false;
        if let Some(clips) = self.clips.as_mut() {
            self.interface.clear();
            self.interface.resize(out.len(), 0.0);
            interface_used = clips.render(&mut self.world, &mut self.interface, listener);
        }
        for (o, w) in out.iter_mut().zip(&self.world) {
            *o += w;
        }
        self.room.process(&self.world, out, &bus.room);
        self.swim.process(out, bus.swim.get());
        if frozen != self.stopped {
            // One block to fade out or back in, so that it doesn't click.
            let n = (out.len() / 2).max(1) as f32;
            for (i, frame) in out.as_chunks_mut::<2>().0.iter_mut().enumerate() {
                let up = (i as f32 + 0.5) / n;
                let g = if frozen { 1.0 - up } else { up };
                frame[0] *= g;
                frame[1] *= g;
            }
            self.stopped = frozen;
        }
        let ui = interface_used.then(|| (&self.interface[..], bus.interface.get()));
        let peak = self.stage.process_with(out, bus.master.get(), ui);
        bus.level.set(peak.max(bus.level.get() * 0.85));
    }
}
#[cfg(test)]
mod tests {
    use super::*;

    /// A test device: a sine wave, different on each side.
    struct Tone {
        phase: f64,
        f: f64,
        amp: f32,
    }

    impl Device for Tone {
        fn name(&self) -> &str {
            "tone"
        }
        fn render(&mut self, out: &mut [f32]) {
            for frame in out.as_chunks_mut::<2>().0 {
                self.phase += self.f / 48_000.0;
                let v = (self.phase * std::f64::consts::TAU).sin() as f32 * self.amp;
                frame[0] = v;
                frame[1] = -0.5 * v;
            }
        }
    }

    fn tone(f: f64, amp: f32) -> Box<dyn Device> {
        Box::new(Tone { phase: 0.0, f, amp })
    }

    #[test]
    fn one_device_through_the_mixer_is_exactly_the_device_through_the_output_stage() {
        let bus = Arc::new(Bus::new());
        bus.master.set(0.8);
        let mut mixer = Mixer::new(48_000.0, bus.clone());
        mixer.add(tone(440.0, 0.7));
        let mut alone = tone(440.0, 0.7);
        let mut stage = OutputStage::new(48_000.0);
        let (mut a, mut b) = (vec![0.0f32; 960], vec![0.0f32; 960]);
        for _ in 0..50 {
            mixer.render(&mut a);
            alone.render(&mut b);
            stage.process(&mut b, 0.8);
            assert!(a.iter().zip(&b).all(|(x, y)| x.to_bits() == y.to_bits()));
        }
        assert_eq!(bus.heartbeat.get(), 50);
        assert!(bus.level.get() > 0.3, "level meter {}", bus.level.get());
    }

    #[test]
    fn devices_add_up_and_the_limiter_holds_full_scale() {
        let bus = Arc::new(Bus::new());
        bus.master.set(1.0);
        let mut mixer = Mixer::new(48_000.0, bus.clone());
        for f in [220.0, 330.0, 440.0, 550.0] {
            mixer.add(tone(f, 0.9));
        }
        let mut buf = vec![0.0f32; 960];
        let mut peak = 0.0f32;
        for _ in 0..100 {
            mixer.render(&mut buf);
            peak = buf.iter().fold(peak, |m, s| m.max(s.abs()));
        }
        assert!(peak > 0.8 && peak <= 0.9, "peak {peak}");
    }

    #[test]
    fn an_empty_mixer_is_silent() {
        let mut mixer = Mixer::new(48_000.0, Arc::new(Bus::new()));
        let mut buf = vec![0.3f32; 960];
        mixer.render(&mut buf);
        assert!(buf.iter().all(|&s| s == 0.0));
    }

    fn beep_file() -> Arc<crate::media::Media> {
        let samples: Vec<i16> = (0..48_000).flat_map(|i| {
            let v = ((i as f64 * 0.06).sin() * 20000.0) as i16;
            [v, v]
        }).collect();
        Arc::new(crate::media::Media { name: "beep".into(), rate: 48_000, samples, truncated: false })
    }

    fn sides(buf: &[f32]) -> (f32, f32) {
        let f = buf.as_chunks::<2>().0;
        let l = f.iter().map(|x| x[0] * x[0]).sum::<f32>().sqrt();
        let r = f.iter().map(|x| x[1] * x[1]).sum::<f32>().sqrt();
        (l, r)
    }

    #[test]
    fn frozen_it_is_silent_and_then_it_carries_on_from_the_same_place() {
        let run = |freeze: bool| {
            let bus = Arc::new(Bus::new());
            let mut mixer = Mixer::new(48_000.0, bus.clone());
            mixer.add(tone(440.0, 0.4));
            let mut out = vec![0.0f32; 960];
            for _ in 0..4 {
                mixer.render(&mut out);
            }
            if freeze {
                bus.frozen.set(true);
                mixer.render(&mut out);
                assert!(out[958].abs() < 0.01, "it fades");
                for _ in 0..50 {
                    mixer.render(&mut out);
                }
                assert!(out.iter().all(|x| x.abs() < 1e-3));
                bus.frozen.set(false);
            } else {
                mixer.render(&mut out);
            }
            for _ in 0..20 {
                mixer.render(&mut out);
            }
            out
        };
        for (a, b) in run(true).iter().zip(&run(false)) {
            assert!((a - b).abs() < 0.01, "{a} {b}");
        }
    }

    #[test]
    fn interface_sounds_follow_their_own_volume_not_master() {
        let bus = Arc::new(Bus::new());
        bus.master.set(0.0);
        bus.interface.set(0.8);
        let (clips, rx) = crate::clips::Clips::new();
        let mut mixer = Mixer::new(48_000.0, bus.clone()).with_clips(rx);
        clips.send(ClipCmd::Play { id: 1, sound: beep_file(), gain: 1.0, pos: None, looping: false, layer: crate::clips::Layer::Interface });
        let mut buf = vec![0.0f32; 960];
        mixer.render(&mut buf);
        let (l, r) = sides(&buf);
        assert!(l > 1.0 && (l - r).abs() < 1e-3, "l {l} r {r}");
        bus.interface.set(0.0);
        mixer.render(&mut buf);
        assert!(buf.iter().all(|s| s.abs() < 1e-6));
    }

    #[test]
    fn a_world_sound_to_the_right_is_heard_on_the_right() {
        let bus = Arc::new(Bus::new());
        let (clips, rx) = crate::clips::Clips::new();
        let mut mixer = Mixer::new(48_000.0, bus).with_clips(rx);
        clips.send(ClipCmd::Play { id: 1, sound: beep_file(), gain: 1.0, pos: Some([4.0, 0.0, 1.6]), looping: true, layer: crate::clips::Layer::World });
        let mut buf = vec![0.0f32; 960];
        for _ in 0..3 {
            mixer.render(&mut buf);
        }
        let (l, r) = sides(&buf);
        assert!(r > 3.0 * l && r > 0.5, "l {l} r {r}");
        clips.send(ClipCmd::Stop { id: 1 });
        mixer.render(&mut buf);
        mixer.render(&mut buf);
        let (l, r) = sides(&buf);
        assert!(l + r < 0.05, "still playing: {l} {r}");
    }

    #[test]
    fn world_sounds_ring_in_the_room_but_interface_sounds_stay_dry() {
        let short = || {
            let samples: Vec<i16> = (0..960).flat_map(|i| {
                let v = ((i as f64 * 0.3).sin() * 20000.0) as i16;
                [v, v]
            }).collect();
            Arc::new(crate::media::Media { name: "tick".into(), rate: 48_000, samples, truncated: false })
        };
        let tail_after = |layer: crate::clips::Layer, wet: f32| {
            let bus = Arc::new(Bus::new());
            bus.room.wet.set(wet);
            bus.room.decay.set(1.0);
            let (clips, rx) = crate::clips::Clips::new();
            let mut mixer = Mixer::new(48_000.0, bus).with_clips(rx);
            clips.send(ClipCmd::Play { id: 1, sound: short(), gain: 1.0, pos: Some([0.0, 2.0, 1.6]), looping: false, layer });
            let mut buf = vec![0.0f32; 960];
            for _ in 0..3 {
                mixer.render(&mut buf); // the sound itself, 960 frames in blocks of 480
            }
            let mut e = 0.0;
            for _ in 0..10 {
                mixer.render(&mut buf);
                e += buf.iter().map(|s| s * s).sum::<f32>();
            }
            e
        };
        // Without a room there is only the output stage's DC filter settling.
        let room = tail_after(crate::clips::Layer::World, 0.5);
        let none = tail_after(crate::clips::Layer::World, 0.0);
        let menu = tail_after(crate::clips::Layer::Interface, 0.5);
        assert!(room > 1e-3 && room > 100.0 * none, "a footstep rings on: room {room}, none {none}");
        assert!(room > 100.0 * menu, "menu sounds stay dry: room {room}, menu {menu}");
    }

    #[test]
    fn devices_come_and_go_while_playing() {
        let bus = Arc::new(Bus::new());
        let (tx, rx) = std::sync::mpsc::channel();
        let (trash_tx, trash) = std::sync::mpsc::channel();
        let mut mixer = Mixer::new(48_000.0, bus).with_commands(rx, trash_tx);
        let mut buf = vec![0.0f32; 960];
        mixer.render(&mut buf);
        assert!(buf.iter().all(|&s| s == 0.0));
        let place = Arc::new(Placement::new());
        tx.send(DeviceCmd::Add(tone(300.0, 0.5), place.clone())).unwrap();
        mixer.render(&mut buf);
        assert_eq!(mixer.len(), 1);
        assert!(sides(&buf).0 > 1.0);
        tx.send(DeviceCmd::Remove(place)).unwrap();
        mixer.render(&mut buf);
        assert!(mixer.is_empty());
        assert!(trash.try_recv().is_ok(), "the removed device comes back to be dropped");
    }

    #[test]
    fn a_placed_device_moves_with_its_position_and_the_listener() {
        let bus = Arc::new(Bus::new());
        let listener = Arc::new(Listener::new());
        let place = Arc::new(Placement::new());
        place.spatial.set(true);
        place.x.set(-3.0);
        place.y.set(0.0);
        place.z.set(1.6);
        let mut mixer = Mixer::new(48_000.0, bus).with_listener(listener.clone());
        mixer.add_placed(tone(300.0, 0.5), place.clone());
        let mut buf = vec![0.0f32; 960];
        for _ in 0..3 {
            mixer.render(&mut buf);
        }
        let (l, r) = sides(&buf);
        assert!(l > 3.0 * r, "left of you: l {l} r {r}");
        // Turn round: now it is on the right.
        listener.yaw.set(std::f32::consts::PI);
        for _ in 0..3 {
            mixer.render(&mut buf);
        }
        let (l, r) = sides(&buf);
        assert!(r > 3.0 * l, "after turning: l {l} r {r}");
    }
}
