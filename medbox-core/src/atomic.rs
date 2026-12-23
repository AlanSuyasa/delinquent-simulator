//! Lock-free values shared between the console and the audio thread.

use std::sync::atomic::{AtomicBool, AtomicU32, Ordering::Relaxed};


pub struct AF32(AtomicU32);
impl AF32 {
    pub fn new(v: f32) -> Self {
        Self(AtomicU32::new(v.to_bits()))
    }
    pub fn get(&self) -> f32 {
        f32::from_bits(self.0.load(Relaxed))
    }
    pub fn set(&self, v: f32) {
        self.0.store(v.to_bits(), Relaxed)
    }
}

pub struct AU32(AtomicU32);
impl AU32 {
    pub fn new(v: u32) -> Self {
        Self(AtomicU32::new(v))
    }
    pub fn get(&self) -> u32 {
        self.0.load(Relaxed)
    }
    pub fn set(&self, v: u32) {
        self.0.store(v, Relaxed)
    }
}

pub struct AB(AtomicBool);
impl AB {
    pub fn new(v: bool) -> Self {
        Self(AtomicBool::new(v))
    }
    pub fn get(&self) -> bool {
        self.0.load(Relaxed)
    }
    pub fn set(&self, v: bool) {
        self.0.store(v, Relaxed)
    }
}

