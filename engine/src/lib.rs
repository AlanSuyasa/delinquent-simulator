//! The sounds of the high school delinquent simulator. Nothing here is recorded.
//!
//! One-shot sounds (a cane tap, a footstep, a cough) are functions that return a whole mono
//! sound at [`SR`], different every time. The vape lasts as long as a key is held, so it is
//! a live `medbox_core::Device`.

pub mod body;
pub mod cane;
pub mod cars;
pub mod club;
pub mod dj;
pub mod grownups;
pub mod gun;
pub mod gym;
pub mod kitchen;
pub mod material;
pub mod music;
pub mod pa;
pub mod preacher;
pub mod rooms;
pub mod school;
pub mod scuffle;
pub mod sounder;
pub mod steps;
pub mod street;
pub mod strip;
pub mod synth;
pub mod tube;
pub mod g722;
pub mod vape;

#[cfg(test)]
mod tests;

/// Sample rate of the one-shot sounds.
pub const SR: f32 = 48_000.0;
