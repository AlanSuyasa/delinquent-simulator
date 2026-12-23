//! medbox's real-time audio engine.
//!
//! Devices (the MRI scanner, and later the monitor, ventilator and CT) each render a block
//! of stereo sound. The [`Mixer`] adds them together and puts the sum through one output
//! stage: master volume and a soft limiter. The [`host`] module connects the mixer to the
//! sound card and the microphone.
//!
//! This crate knows nothing about windows or buttons, so the console and, later, a game can
//! both drive it.

pub mod atomic;
pub mod clips;
pub mod control;
pub mod dsp;
pub mod host;
pub mod media;
mod mixer;
pub mod room;
pub mod space;
pub mod swim;

pub use atomic::{AB, AF32, AU32};
pub use host::{Audio, Mic};
pub use clips::{ClipCmd, Clips, Layer};
pub use control::{ActionInfo, ControlInfo, ControlKind, Panel};
pub use mixer::{Bus, Device, DeviceCmd, Mixer, OutputStage};
pub use room::{RoomParams, RoomReverb};
pub use space::{Listener, Placement};
