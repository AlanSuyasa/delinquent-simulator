//! Sound card plumbing (cpal): the output stream that runs the mixer, and the microphone.

use std::collections::VecDeque;
use std::sync::atomic::{AtomicBool, Ordering::Relaxed};
use std::sync::{Arc, Mutex};

use cpal::traits::{DeviceTrait, HostTrait, StreamTrait};
use cpal::{FromSample, Sample, SizedSample};

use crate::atomic::{AF32, AU32};
use crate::mixer::Mixer;

/// The console microphone, shared by every device that can use it (the intercom).
pub struct Mic {
    /// Interleaved left/right frames from the input stream, oldest first.
    pub queue: Mutex<VecDeque<f32>>,
    /// The microphone's sample rate.
    pub sr: AU32,
    pub channels: AU32,
    /// Input peak level, 0 to 1, falling back slowly. For a level meter.
    pub level: AF32,
}

impl Mic {
    pub fn new() -> Self {
        Mic {
            queue: Mutex::new(VecDeque::with_capacity(96000)),
            sr: AU32::new(48000),
            channels: AU32::new(1),
            level: AF32::new(0.0),
        }
    }
}

impl Default for Mic {
    fn default() -> Self {
        Self::new()
    }
}

/// A running output stream, and the microphone once it is opened.
pub struct Audio {
    _out: cpal::Stream,
    mic_stream: Option<cpal::Stream>,
    mic: Arc<Mic>,
    pub device_name: String,
    pub sample_rate: f64,
    out_failed: Arc<AtomicBool>,
    mic_failed: Arc<AtomicBool>,
}

impl Audio {
    /// Open the default output device and start playing. `build` makes the mixer once the
    /// device's sample rate is known.
    pub fn start(mic: Arc<Mic>, build: impl FnOnce(f64) -> Mixer) -> Result<Audio, String> {
        let host = cpal::default_host();
        let device = host.default_output_device().ok_or("No audio output device found")?;
        let device_name = device.name().unwrap_or_else(|_| "default output".into());
        let supported = device.default_output_config().map_err(|e| e.to_string())?;
        let config: cpal::StreamConfig = supported.config();
        let sample_rate = config.sample_rate.0 as f64;
        let mixer = build(sample_rate);
        let out_failed = Arc::new(AtomicBool::new(false));
        let f = out_failed.clone();
        let stream = match supported.sample_format() {
            cpal::SampleFormat::F32 => build_out::<f32>(&device, &config, mixer, f),
            cpal::SampleFormat::I16 => build_out::<i16>(&device, &config, mixer, f),
            cpal::SampleFormat::U16 => build_out::<u16>(&device, &config, mixer, f),
            cpal::SampleFormat::I32 => build_out::<i32>(&device, &config, mixer, f),
            other => return Err(format!("Unsupported output sample format {other:?}")),
        }
        .map_err(|e| e.to_string())?;
        stream.play().map_err(|e| e.to_string())?;
        Ok(Audio {
            _out: stream,
            mic_stream: None,
            mic,
            device_name,
            sample_rate,
            out_failed,
            mic_failed: Arc::new(AtomicBool::new(false)),
        })
    }

    /// True once the output stream has reported an error (for example the device was unplugged).
    pub fn failed(&self) -> bool {
        self.out_failed.load(Relaxed)
    }

    /// True once the microphone stream has reported an error.
    pub fn mic_failed(&self) -> bool {
        self.mic_failed.load(Relaxed)
    }

    /// Open the microphone. Returns its name, or an empty string if it was already open.
    pub fn ensure_mic(&mut self) -> Result<String, String> {
        if self.mic_stream.is_some() {
            return Ok(String::new());
        }
        let host = cpal::default_host();
        let device = host.default_input_device().ok_or("No microphone found")?;
        let name = device.name().unwrap_or_else(|_| "default microphone".into());
        let supported = device.default_input_config().map_err(|e| e.to_string())?;
        let config: cpal::StreamConfig = supported.config();
        self.mic.sr.set(config.sample_rate.0);
        self.mic.channels.set(config.channels as u32);
        self.mic_failed.store(false, Relaxed);
        let m = self.mic.clone();
        let f = self.mic_failed.clone();
        let stream = match supported.sample_format() {
            cpal::SampleFormat::F32 => build_in::<f32>(&device, &config, m, f),
            cpal::SampleFormat::I16 => build_in::<i16>(&device, &config, m, f),
            cpal::SampleFormat::U16 => build_in::<u16>(&device, &config, m, f),
            cpal::SampleFormat::I32 => build_in::<i32>(&device, &config, m, f),
            other => return Err(format!("Unsupported microphone sample format {other:?}")),
        }
        .map_err(|e| e.to_string())?;
        stream.play().map_err(|e| e.to_string())?;
        self.mic_stream = Some(stream);
        Ok(name)
    }

    /// Close the microphone, so Windows no longer shows it as in use.
    pub fn close_mic(&mut self) {
        self.mic_stream = None;
        if let Ok(mut q) = self.mic.queue.lock() {
            q.clear();
        }
        self.mic.level.set(0.0);
    }
}

fn build_out<T>(
    device: &cpal::Device,
    config: &cpal::StreamConfig,
    mut mixer: Mixer,
    failed: Arc<AtomicBool>,
) -> Result<cpal::Stream, cpal::BuildStreamError>
where
    T: SizedSample + FromSample<f32>,
{
    let channels = config.channels as usize;
    let mut buf: Vec<f32> = Vec::with_capacity(8192);
    device.build_output_stream(
        config,
        move |data: &mut [T], _: &cpal::OutputCallbackInfo| {
            let frames = data.len() / channels;
            buf.resize(frames * 2, 0.0);
            mixer.render(&mut buf);
            for (frame, lr) in data.chunks_mut(channels).zip(buf.as_chunks::<2>().0) {
                if channels == 1 {
                    frame[0] = T::from_sample((lr[0] + lr[1]) * 0.5);
                } else {
                    frame[0] = T::from_sample(lr[0]);
                    frame[1] = T::from_sample(lr[1]);
                    for out in &mut frame[2..] {
                        *out = T::from_sample(0.0);
                    }
                }
            }
        },
        move |e| {
            eprintln!("audio output error: {e}");
            failed.store(true, Relaxed);
        },
        None,
    )
}

fn build_in<T>(
    device: &cpal::Device,
    config: &cpal::StreamConfig,
    mic: Arc<Mic>,
    failed: Arc<AtomicBool>,
) -> Result<cpal::Stream, cpal::BuildStreamError>
where
    T: SizedSample,
    f32: FromSample<T>,
{
    let channels = config.channels as usize;
    let max = config.sample_rate.0 as usize; // half a second of stereo frames
    device.build_input_stream(
        config,
        move |data: &[T], _: &cpal::InputCallbackInfo| {
            let mut peak = 0.0f32;
            if let Ok(mut q) = mic.queue.lock() {
                for frame in data.chunks(channels) {
                    let l = f32::from_sample(frame[0]);
                    let r = if channels > 1 { f32::from_sample(frame[1]) } else { l };
                    peak = peak.max(l.abs()).max(r.abs());
                    q.push_back(l);
                    q.push_back(r);
                }
                while q.len() > max {
                    q.pop_front();
                    q.pop_front();
                }
            }
            mic.level.set(peak.max(mic.level.get() * 0.8));
        },
        move |e| {
            eprintln!("microphone error: {e}");
            failed.store(true, Relaxed);
        },
        None,
    )
}
