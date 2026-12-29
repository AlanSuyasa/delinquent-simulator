//! The students, spoken by ReLoq C. (The adults speak with Klattara.) They mostly whisper: at full breathiness
//! ReLoq's voices have no vocal cords in them at all, only breath, which is what a whisper is.

/// Sample rate of the speech.
pub const RATE: u32 = 48_000;

/// How a line is said.
#[derive(Clone, Copy, Debug)]
pub struct Manner {
    /// 0 is the full voice, 100 is a whisper.
    pub breath: i32,
    /// ReLoq's own scale: 50 is ordinary, 250 the fastest.
    pub speed: i32,
    /// Added to the kid's own pitch, on ReLoq's scale of 0 to 100.
    pub pitch: i32,
    /// Added to how far their pitch swings: 0 is normal, 40 is beside themselves.
    pub lift: i32,
}

/// Someone in the class: a throat and a way of talking.
pub struct Kid {
    /// 0 is the longer throat, 1 the shorter.
    pub throat: i32,
    pub head: i32,
    pub pitch: i32,
    pub inflection: i32,
    pub rough: i32,
}

const fn kid(throat: i32, head: i32, pitch: i32, inflection: i32, rough: i32) -> Kid {
    Kid { throat, head, pitch, inflection, rough }
}

/// The class. They start from ReLoq's own presets, made younger and moved apart.
pub const KIDS: [Kid; 24] = [
    kid(0, 45, 70, 30, 0),
    kid(1, 50, 80, 32, 0),
    kid(0, 62, 62, 42, 4),
    kid(1, 34, 88, 36, 0),
    kid(0, 44, 70, 40, 3),  // was Lil Mike's in the anime (now 21): new for whoever has 4 in the game
    kid(1, 58, 84, 40, 0),
    kid(0, 72, 58, 26, 8),
    kid(1, 46, 70, 24, 2),  // was Dre's (now 22)
    // The flutes. Nothing about them is calm.
    kid(1, 30, 92, 52, 0),
    kid(1, 46, 86, 58, 0),
    kid(1, 42, 93, 52, 1),  // was Quan's (now 23)
    // Classmates you can get to know (2026-12-26): Marcus, Aaliyah, Ethan, Jordan and Nate.
    kid(0, 54, 66, 48, 2),
    kid(1, 36, 90, 50, 0),
    kid(0, 66, 60, 22, 3),
    kid(0, 48, 64, 38, 6),
    kid(1, 52, 72, 24, 0),
    // Paige (2026-12-26): kid 5 a little higher, as in the anime (kid=5, pitch=4).
    kid(1, 58, 88, 40, 0),
    // Alena, your friend from the TVI's office, who was the girlfriend's voice 5 before.
    kid(1, 46, 78, 30, 2),
    // The story (2026-12-28). Jackson, the hall monitor: the fiend's voice (3) with its pitch at 40,
    // and nothing else changed (the user).
    kid(1, 34, 40, 36, 0),
    // Henley, who speaks with Cerence's Daniel: this is him when Cerence isn't here.
    kid(0, 58, 60, 34, 5),
    // Kiara, Samantha pro in Cerence: this is her when it isn't here.
    kid(1, 50, 82, 44, 0),
    // The story's friends, with their voices from the anime (the user): Lil Mike, Dre and Quan were
    // kids 4, 7 and 10 there. Those numbers sound different in the game now, so these are only theirs.
    kid(0, 38, 74, 36, 0),
    kid(1, 42, 76, 28, 5),
    kid(1, 38, 97, 46, 3),
];

/// The kids a crowd can be made of: not the story's people, who are only ever themselves.
pub const CROWD: usize = 18;

/// Whether the voices were built in.
pub const fn available() -> bool {
    cfg!(reloq)
}

/// Say `text`, mono at [`RATE`]. It is empty if the voices weren't built in. Any thread may
/// call this; only one speaks at a time.
pub fn say(text: &str, who: usize, how: Manner) -> Vec<f32> {
    #[cfg(reloq)]
    return reloq::say(text, &KIDS[who % KIDS.len()], how);
    #[cfg(not(reloq))]
    {
        let _ = (text, who, how);
        Vec::new()
    }
}

#[cfg(reloq)]
mod reloq {
    use std::ffi::{c_int, c_void};
    use std::sync::Mutex;

    use super::{Kid, Manner};

    type Hand = *mut c_void;
    type Callback = extern "system" fn(Hand, c_int, c_int, *mut c_void) -> c_int;

    extern "system" {
        fn eciNewEx(language: c_int) -> Hand;
        fn eciDelete(h: Hand) -> Hand;
        fn eciSetParam(h: Hand, param: c_int, value: c_int) -> c_int;
        fn eciRegisterCallback(h: Hand, cb: Callback, data: *mut c_void);
        fn eciSetOutputBuffer(h: Hand, samples: c_int, buffer: *mut i16) -> c_int;
        fn eciAddTextUtf8(h: Hand, text: *const c_void, bytes: usize, character_mode: c_int) -> c_int;
        fn eciSynthesize(h: Hand) -> c_int;
        fn eciSynchronize(h: Hand) -> c_int;
    }

    // From include/reloq_eci.h.
    const AMERICAN_ENGLISH: c_int = 0x10000;
    const SAMPLE_RATE: c_int = 5;
    const RATE_48K: c_int = 6;
    const SPEED: c_int = 0x1007;
    const PITCH: c_int = 0x1008;
    const INFLECTION: c_int = 0x1009;
    const HEAD_SIZE: c_int = 0x100d;
    const ROUGHNESS: c_int = 0x100e;
    const BREATHINESS: c_int = 0x100f;
    const GENDER: c_int = 0x1010;
    const WAVEFORM: c_int = 0;
    const PROCESSED: c_int = 1;

    const CHUNK: usize = 4096;

    /// ReLoq fills some shared tables the first time they're needed, without a lock.
    static ONE_AT_A_TIME: Mutex<()> = Mutex::new(());

    struct Sink {
        chunk: [i16; CHUNK],
        out: Vec<f32>,
    }

    extern "system" fn receive(_: Hand, message: c_int, n: c_int, data: *mut c_void) -> c_int {
        if message == WAVEFORM && !data.is_null() {
            // SAFETY: `data` is the Sink in `say`, which outlives the engine, and the engine
            // calls back only inside eciSynthesize, on the same thread.
            let sink = unsafe { &mut *(data as *mut Sink) };
            let n = (n.max(0) as usize).min(CHUNK);
            let Sink { chunk, out } = sink;
            out.extend(chunk[..n].iter().map(|&s| s as f32 / 32768.0));
        }
        PROCESSED
    }

    pub fn say(text: &str, kid: &Kid, how: Manner) -> Vec<f32> {
        let _turn = ONE_AT_A_TIME.lock().unwrap_or_else(|e| e.into_inner());
        let sink = Box::into_raw(Box::new(Sink { chunk: [0; CHUNK], out: Vec::new() }));
        // SAFETY: plain C calls on an engine made, used and deleted here. The sink is freed
        // once the engine that points at it is gone.
        unsafe {
            let h = eciNewEx(AMERICAN_ENGLISH);
            if !h.is_null() {
                for (param, value, most) in [
                    (SAMPLE_RATE, RATE_48K, 6),
                    (GENDER, kid.throat, 1),
                    (HEAD_SIZE, kid.head, 100),
                    (PITCH, kid.pitch + how.pitch, 100),
                    (INFLECTION, kid.inflection + how.lift, 100),
                    (ROUGHNESS, kid.rough, 100),
                    (BREATHINESS, how.breath, 100),
                    (SPEED, how.speed, 250),
                ] {
                    eciSetParam(h, param, value.clamp(0, most));
                }
                eciRegisterCallback(h, receive, sink as *mut c_void);
                eciSetOutputBuffer(h, CHUNK as c_int, std::ptr::addr_of_mut!((*sink).chunk) as *mut i16);
                if eciAddTextUtf8(h, text.as_ptr() as *const c_void, text.len(), 0) != 0 && eciSynthesize(h) != 0 {
                    eciSynchronize(h);
                }
                eciDelete(h);
            }
            Box::from_raw(sink).out
        }
    }
}

#[cfg(all(test, reloq))]
mod tests {
    use super::*;

    const LINE: &str = "Bro, he's gonna see you.";

    fn how(breath: i32) -> Manner {
        Manner { breath, speed: 55, pitch: 0, lift: 0 }
    }

    /// How strongly the sound repeats at the pitch of a voice, 0 to 1: the average over its
    /// louder moments.
    fn voiced(x: &[f32]) -> f32 {
        let size = 2400;
        let energy = |c: &[f32]| c.iter().map(|s| s * s).sum::<f32>();
        let top = x.chunks(size).map(energy).fold(0.0, f32::max);
        let mut all = Vec::new();
        for c in x.chunks_exact(size).filter(|c| energy(c) > 0.1 * top) {
            let best = (120..640)
                .map(|lag| {
                    let (a, b) = (&c[..size - lag], &c[lag..]);
                    let dot: f32 = a.iter().zip(b).map(|(p, q)| p * q).sum();
                    dot / (energy(a) * energy(b)).sqrt().max(1e-9)
                })
                .fold(0.0, f32::max);
            all.push(best);
        }
        all.iter().sum::<f32>() / all.len().max(1) as f32
    }

    #[test]
    fn a_whisper_has_no_voice_in_it() {
        for who in 0..KIDS.len() {
            let (aloud, whisper) = (say(LINE, who, how(0)), say(LINE, who, how(100)));
            for x in [&aloud, &whisper] {
                let seconds = x.len() as f32 / RATE as f32;
                assert!((0.6..4.0).contains(&seconds), "kid {who}: {seconds} s");
            }
            let (a, w) = (voiced(&aloud), voiced(&whisper));
            println!("kid {who}: aloud {a:.2}, whispered {w:.2}, {:.2} s", whisper.len() as f32 / RATE as f32);
            // Jackson (18) is pitch 40, the user's: a voice that low measures less voiced here.
            let margin = if who == 18 { 0.1 } else { 0.2 };
            assert!(a > w + margin, "kid {who}: aloud {a}, whispered {w}");
        }
    }

    #[test]
    fn everyone_sounds_different() {
        let all: Vec<_> = (0..KIDS.len()).map(|k| say("Amen.", k, how(30))).collect();
        for i in 0..all.len() {
            assert!(!all[i].is_empty());
            for j in 0..i {
                assert_ne!(all[i], all[j], "kids {i} and {j}");
            }
        }
    }

    #[test]
    fn many_threads_can_ask_at_once() {
        let alone = say(LINE, 1, how(100));
        let all: Vec<_> = (0..6).map(|_| std::thread::spawn(|| say(LINE, 1, how(100)))).collect();
        for t in all {
            assert_eq!(t.join().unwrap().len(), alone.len());
        }
    }

    #[test]
    fn nothing_to_say_is_silence() {
        assert!(say("", 0, how(100)).iter().all(|s| s.abs() < 0.01));
    }
}
