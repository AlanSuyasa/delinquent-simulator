//! Music for the patient: decode an audio file into memory for the engine to play.

use std::fs::File;
use std::path::Path;

use symphonia::core::codecs::audio::AudioDecoderOptions;
use symphonia::core::errors::Error;
use symphonia::core::formats::probe::Hint;
use symphonia::core::formats::{FormatOptions, TrackType};
use symphonia::core::io::MediaSourceStream;
use symphonia::core::meta::MetadataOptions;

/// Longest stretch of a file kept in memory (about 200 MB at 48 kHz stereo).
const MAX_SECONDS: usize = 20 * 60;

/// Decoded audio: interleaved stereo, 16-bit to halve the memory a long file needs.
pub struct Media {
    pub name: String,
    pub rate: u32,
    pub samples: Vec<i16>,
    /// True when the file was longer than MAX_SECONDS and only its start was kept.
    pub truncated: bool,
}

impl Media {
    pub fn frames(&self) -> usize {
        self.samples.len() / 2
    }
    pub fn seconds(&self) -> f64 {
        self.frames() as f64 / self.rate.max(1) as f64
    }
    /// One stereo frame, as f32 in -1..1. `i` must be < frames().
    #[inline]
    pub fn frame(&self, i: usize) -> [f32; 2] {
        const S: f32 = 1.0 / 32768.0;
        [self.samples[2 * i] as f32 * S, self.samples[2 * i + 1] as f32 * S]
    }
}

/// Decode a whole file (mp3, wav, flac, ogg, m4a/aac, aiff, mkv/webm, caf).
pub fn load(path: &Path) -> Result<Media, String> {
    let name = path.file_name().map(|n| n.to_string_lossy().into_owned()).unwrap_or_default();
    let file = File::open(path).map_err(|e| format!("could not open the file: {e}"))?;
    let mss = MediaSourceStream::new(Box::new(file), Default::default());
    let mut hint = Hint::new();
    if let Some(ext) = path.extension().and_then(|e| e.to_str()) {
        hint.with_extension(ext);
    }
    let mut format = symphonia::default::get_probe()
        .probe(&hint, mss, FormatOptions::default(), MetadataOptions::default())
        .map_err(|_| "this is not an audio file the console can play".to_string())?;
    let track = format.default_track(TrackType::Audio).ok_or("the file has no audio track")?;
    let track_id = track.id;
    let params = track
        .codec_params
        .as_ref()
        .and_then(|c| c.audio())
        .ok_or("the file's audio format is not supported")?;
    let mut decoder = symphonia::default::get_codecs()
        .make_audio_decoder(params, &AudioDecoderOptions::default())
        .map_err(|_| "the file's audio codec is not supported".to_string())?;

    let mut rate = 0u32;
    let mut samples: Vec<i16> = Vec::new();
    let mut tmp: Vec<f32> = Vec::new();
    let mut truncated = false;
    loop {
        let packet = match format.next_packet() {
            Ok(Some(p)) => p,
            Ok(None) => break,
            Err(Error::DecodeError(_)) => continue,
            Err(_) => break, // end of stream or an unreadable tail: keep what we have
        };
        if packet.track_id != track_id {
            continue;
        }
        let buf = match decoder.decode(&packet) {
            Ok(b) => b,
            Err(Error::DecodeError(_)) => continue,
            Err(e) => return Err(format!("decoding failed: {e}")),
        };
        let spec = buf.spec();
        rate = spec.rate();
        let ch = spec.channels().count().max(1);
        tmp.resize(buf.samples_interleaved(), 0.0);
        buf.copy_to_slice_interleaved(&mut tmp);
        for frame in tmp.chunks_exact(ch) {
            // Mono plays on both sides; more than two channels keep front left and right.
            let (l, r) = if ch == 1 { (frame[0], frame[0]) } else { (frame[0], frame[1]) };
            samples.push((l.clamp(-1.0, 1.0) * 32767.0) as i16);
            samples.push((r.clamp(-1.0, 1.0) * 32767.0) as i16);
        }
        if rate > 0 && samples.len() / 2 >= MAX_SECONDS * rate as usize {
            samples.truncate(MAX_SECONDS * rate as usize * 2);
            truncated = true;
            break;
        }
    }
    if samples.is_empty() || rate == 0 {
        return Err("the file contains no audio".into());
    }
    Ok(Media { name, rate, samples, truncated })
}
