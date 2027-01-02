//! Nobody can listen in a test, so these measure what an ear would notice: how long a sound
//! rings, how bright it is, how loud, and that no two are the same.

use std::sync::Arc;

use medbox_core::dsp::Biquad;
use medbox_core::Device;

use crate::body::{cough, Throat};
use crate::material::{find, Material, MATERIALS};
use crate::preacher::{delivery, preach};
use crate::{grownups, gym, kitchen, music, rooms, school, scuffle, sounder, street};
use crate::steps::{self, step, SHOES};
use crate::synth::{peak, Rng};
use crate::vape::{exhale_seconds, Params, Vape, BLINKER, HOLD, MAX_PULL};
use crate::{cane, SR};

fn mat(id: &str) -> &'static Material {
    find(id).unwrap()
}

fn energy(x: &[f32]) -> f32 {
    x.iter().map(|s| s * s).sum()
}

/// Seconds until 99% of the sound's energy has been heard.
fn ring_time(x: &[f32]) -> f32 {
    let total = energy(x);
    let mut sum = 0.0;
    for (i, s) in x.iter().enumerate() {
        sum += s * s;
        if sum >= 0.99 * total {
            return i as f32 / SR;
        }
    }
    x.len() as f32 / SR
}

/// The share of the energy above `hz`.
fn brightness(x: &[f32], hz: f64) -> f32 {
    let mut f = [Biquad::new_highpass(SR as f64, hz, 0.707); 2];
    let hi: Vec<f32> = x.iter().map(|s| { let y = f[0].process(*s); f[1].process(y) }).collect();
    energy(&hi) / energy(x).max(1e-12)
}

/// The average of a measurement over twenty taps.
fn over_taps(m: &Material, measure: impl Fn(&[f32]) -> f32) -> f32 {
    (0..20).map(|s| measure(&cane::tap(m, 0.5, &mut Rng::new(s)))).sum::<f32>() / 20.0
}

fn assert_sound(x: &[f32], what: &str) {
    assert!(!x.is_empty(), "{what} is empty");
    assert!(x.iter().all(|s| s.is_finite()), "{what} has bad samples");
    let p = peak(x);
    assert!(p > 0.01 && p <= 1.3, "{what} peaks at {p}");
    assert!(x.last().unwrap().abs() < 0.01, "{what} ends with a click");
    let mean = x.iter().sum::<f32>() / x.len() as f32;
    assert!(mean.abs() < 0.03, "{what} has an offset of {mean}");
}

#[test]
fn every_cane_sound_is_sound() {
    for m in &MATERIALS {
        for seed in 0..10 {
            let r = &mut Rng::new(seed);
            for strength in [0.0, 0.5, 1.0] {
                assert_sound(&cane::tap(m, strength, r), &format!("{} tap {strength}", m.id));
            }
            assert_sound(&cane::sweep(m, 0.7, r), &format!("{} sweep", m.id));
            assert_sound(&cane::hook(m, r), &format!("{} hook", m.id));
        }
    }
    assert_sound(&cane::swish(&mut Rng::new(1)), "swish");
    assert_sound(&cane::fold(true, &mut Rng::new(1)), "folding");
    assert_sound(&cane::fold(false, &mut Rng::new(1)), "unfolding");
    assert_sound(&cane::pull(4.0, &mut Rng::new(1)), "pull");
}

#[test]
fn metal_rings_and_carpet_does_not() {
    let t: Vec<(&str, f32)> = MATERIALS.iter().map(|m| (m.id, over_taps(m, ring_time))).collect();
    let get = |id: &str| t.iter().find(|x| x.0 == id).unwrap().1;
    assert!(get("ladder") > 0.15, "{t:?}");
    assert!(get("locker") > 0.1, "{t:?}");
    for dull in ["tile", "concrete", "carpet"] {
        assert!(get(dull) < 0.08, "{t:?}");
        assert!(get("locker") > 2.0 * get(dull), "{t:?}");
    }
}

#[test]
fn hard_floors_are_brighter_than_soft_ones() {
    let b: Vec<(&str, f32)> = MATERIALS.iter().map(|m| (m.id, over_taps(m, |x| brightness(x, 1500.0)))).collect();
    let get = |id: &str| b.iter().find(|x| x.0 == id).unwrap().1;
    assert!(get("tile") > 2.5 * get("wood"), "{b:?}");
    assert!(get("wood") > get("carpet"), "{b:?}");
    assert!(get("concrete") > get("wood"), "{b:?}");
}

#[test]
fn no_two_taps_are_the_same_but_the_same_seed_is() {
    let m = mat("locker");
    let a = cane::tap(m, 0.5, &mut Rng::new(1));
    let b = cane::tap(m, 0.5, &mut Rng::new(2));
    let diff: f32 = a.iter().zip(&b).map(|(x, y)| (x - y).powi(2)).sum();
    assert!(diff > 0.2 * energy(&a), "too alike: {diff} of {}", energy(&a));
    assert_eq!(a, cane::tap(m, 0.5, &mut Rng::new(1)));
}

#[test]
fn harder_taps_are_louder() {
    for m in &MATERIALS {
        let soft = peak(&cane::tap(m, 0.1, &mut Rng::new(3)));
        let hard = peak(&cane::tap(m, 1.0, &mut Rng::new(3)));
        assert!(hard > 1.8 * soft, "{}: {soft} {hard}", m.id);
    }
}

#[test]
fn steps_sound_in_every_shoe_and_sneaking_is_quieter() {
    for m in MATERIALS.iter().filter(|m| m.walk) {
        for shoe in &SHOES {
            for seed in 0..10 {
                let x = step(m, shoe, 0.5, &mut Rng::new(seed));
                assert_sound(&x, &format!("{} on {}", shoe.id, m.id));
                assert!(x.len() < steps::longest());
            }
            let sneak = peak(&step(m, shoe, 0.15, &mut Rng::new(5)));
            let run = peak(&step(m, shoe, 1.0, &mut Rng::new(5)));
            assert!(run > 2.0 * sneak, "{} on {}: {sneak} {run}", shoe.id, m.id);
        }
    }
    assert!(steps::pace(1.0) < steps::pace(0.15));
}

#[test]
fn hard_shoes_click_and_sneakers_thud() {
    // At the same loudest sample, how much of each is click.
    let click = |id: &str| -> f32 {
        let shoe = steps::find(id).unwrap();
        let one = |s| {
            let x = step(mat("tile"), shoe, 0.5, &mut Rng::new(s));
            brightness(&x, 1500.0) * energy(&x) / peak(&x).powi(2)
        };
        // The middle one of twenty.
        let mut all: Vec<f32> = (0..20).map(one).collect();
        all.sort_by(f32::total_cmp);
        all[10]
    };
    let (dress, sneakers) = (click("dress"), click("sneakers"));
    assert!(dress > 2.0 * sneakers, "dress {dress} sneakers {sneakers}");
}

#[test]
fn coughs_get_worse_and_holding_one_in_is_quieter() {
    for seed in 0..20 {
        for k in [0.0, 0.5, 1.0] {
            assert_sound(&cough(Throat::default(), k, false, &mut Rng::new(seed)), "cough");
            assert_sound(&cough(Throat::default(), k, true, &mut Rng::new(seed)), "held-in cough");
        }
        let small = cough(Throat::default(), 0.1, false, &mut Rng::new(seed));
        let big = cough(Throat::default(), 1.0, false, &mut Rng::new(seed));
        let held = cough(Throat::default(), 1.0, true, &mut Rng::new(seed));
        assert!(big.len() > 2 * small.len());
        assert!(energy(&held) < 0.3 * energy(&big));
    }
}

#[test]
fn somebody_else_hitting_one_lasts_as_long_as_it_should() {
    for (id, long) in [("geekbar", 1.5), ("yart", 6.8), ("blunt", 3.0)] {
        let x = crate::vape::puff(id, long, 7).unwrap();
        let want = long + HOLD + exhale_seconds(long);
        assert!((x.len() as f32 / SR - want).abs() < 0.1, "{id}: {} not {want}", x.len() as f32 / SR);
        let peak = peak(&x);
        assert!(peak > 0.01 && peak < 0.9, "{id} peak {peak}");
    }
    assert!(crate::vape::puff("cigar", 1.0, 7).is_none());
}

/// Run a vape for a while; returns the left side.
fn run(v: &mut Vape, seconds: f32) -> Vec<f32> {
    let mut out = Vec::new();
    let mut buf = vec![0.0f32; 960];
    for _ in 0..(seconds * SR / 480.0) as usize {
        v.render(&mut buf);
        out.extend(buf.as_chunks::<2>().0.iter().map(|f| f[0]));
    }
    out
}

fn rms(x: &[f32]) -> f32 {
    (energy(x) / x.len().max(1) as f32).sqrt()
}

#[test]
fn a_pull_goes_in_is_held_comes_out_and_stops() {
    let mut loud = Vec::new();
    for kind in 0..2 {
        let p = Arc::new(Params::new());
        p.kind.set(kind);
        let mut v = Vape::new(SR as f64, p.clone());
        assert!(run(&mut v, 0.2).iter().all(|&s| s == 0.0));
        p.press();
        let pull = run(&mut v, 2.0);
        assert!(p.phase.get() == 1 && (p.pulled.get() - 2.0).abs() < 0.05, "{}", p.pulled.get());
        let held = p.release();
        assert!((held - 2.0).abs() < 0.05);
        let hold = run(&mut v, HOLD);
        let out = run(&mut v, exhale_seconds(held) * 0.6);
        assert!(p.phase.get() == 3);
        let hush = rms(&hold[hold.len() / 2..]);
        assert!(rms(&pull) > 0.004 && rms(&out) > 0.004, "{kind}: pull {} out {}", rms(&pull), rms(&out));
        assert!(hush < 0.3 * rms(&pull), "{kind}: the breath is held: {hush} after {}", rms(&pull));
        assert!(peak(&pull) < 1.0 && peak(&out) < 1.0);
        loud.push(rms(&pull));
        run(&mut v, 3.0);
        assert_eq!(p.phase.get(), 0);
        assert!(run(&mut v, 0.2).iter().all(|&s| s == 0.0), "it stops");
    }
    assert!(loud[0] < loud[1], "the Geek Bar is the quiet one: {loud:?}");
}

/// When each bubble starts: the low band's level jumping well above where it was.
fn bubbles(x: &[f32]) -> Vec<f32> {
    let mut f = [Biquad::new_lowpass(SR as f64, 550.0, 0.707); 2];
    let low: Vec<f32> = x.iter().map(|s| { let y = f[0].process(*s); f[1].process(y) }).collect();
    let level: Vec<f32> = low.chunks(480).map(peak).collect(); // every 10 ms
    let line = 0.35 * level.iter().copied().fold(0.0, f32::max);
    (1..level.len()).filter(|&i| level[i] >= line && level[i - 1] < line).map(|i| i as f32 * 0.01).collect()
}

#[test]
fn it_bubbles_now_and_then_until_the_blinker() {
    for kind in 0..2 {
        let p = Arc::new(Params::new());
        p.kind.set(kind);
        let mut v = Vape::new(SR as f64, p.clone());
        p.press();
        let normal = bubbles(&run(&mut v, BLINKER)[4800..]); // after the button's click
        let blinker = bubbles(&run(&mut v, 3.0));
        assert!((2..=10).contains(&normal.len()), "{kind}: now and then: {normal:?}");
        assert!((24..=36).contains(&blinker.len()), "{kind}: about ten a second: {} in 3 s", blinker.len());
    }
}

#[test]
fn nobody_can_pull_forever_or_start_again_without_letting_go() {
    let p = Arc::new(Params::new());
    let mut v = Vape::new(SR as f64, p.clone());
    p.press();
    run(&mut v, MAX_PULL + 6.0);
    assert_eq!(p.phase.get(), 0, "still holding the key, but done");
    assert!((p.release() - MAX_PULL).abs() < 0.05);
    run(&mut v, 0.1);
    p.press();
    run(&mut v, 0.5);
    assert_eq!(p.phase.get(), 1);
}

const VERSE: &str = "And God said, Let there be light: and there was light. And God saw the light, that it was good.";

/// The voiced pitch of a line, averaged over ten readings: how high it is, and how far it
/// moves about, both in Hz.
fn pitch(from: f32, to: f32) -> (f64, f64) {
    let all: Vec<f64> = (0..10)
        .flat_map(|s| delivery(VERSE, from, to, &mut Rng::new(s)))
        .filter(|(_, f)| f.av > 30.0 && f.f0 > 0.0)
        .map(|(_, f)| f.f0)
        .collect();
    let mean = all.iter().sum::<f64>() / all.len() as f64;
    (mean, (all.iter().map(|f| (f - mean).powi(2)).sum::<f64>() / all.len() as f64).sqrt())
}

#[test]
fn he_gets_higher_and_wilder_as_he_gets_louder() {
    let (calm, shout) = (pitch(0.0, 0.0), pitch(1.0, 1.0));
    println!("calm {calm:?} shouting {shout:?}");
    assert!(shout.0 > 1.4 * calm.0 && shout.0 < 280.0, "calm {calm:?} shouting {shout:?}");
    assert!(shout.1 > 1.8 * calm.1, "calm {calm:?} shouting {shout:?}");
}

#[test]
fn he_never_reads_a_line_the_same_way_twice() {
    let f0 = |seed| -> Vec<f64> { delivery(VERSE, 0.5, 1.0, &mut Rng::new(seed)).iter().map(|f| f.1.f0).collect() };
    let (a, b) = (f0(1), f0(2));
    let far = a.iter().zip(&b).map(|(x, y)| (x - y).abs()).fold(0.0, f64::max);
    assert!(far > 25.0, "at most {far} Hz apart");
}

#[test]
fn a_line_that_builds_ends_louder_than_it_starts() {
    let x = preach(VERSE, 0.0, 1.0, &mut Rng::new(1));
    let part = x.len() / 4;
    assert!(rms(&x[3 * part..]) > 2.0 * rms(&x[..part]));
    for (a, b) in [(0.0, 0.0), (0.0, 1.0), (1.0, 1.0)] {
        let x = preach(VERSE, a, b, &mut Rng::new(3));
        assert!(x.iter().all(|s| s.is_finite()) && peak(&x) <= 1.0 && peak(&x) > 0.1);
    }
    assert!(preach("", 0.0, 1.0, &mut Rng::new(1)).iter().all(|s| *s == 0.0), "nothing to say");
}

#[test]
fn the_bell_and_the_pages_are_sound() {
    for seed in 0..10 {
        assert_sound(&school::bell(2.0, &mut Rng::new(seed)), "bell");
        assert_sound(&school::page(&mut Rng::new(seed)), "page");
        assert_sound(&school::door(&mut Rng::new(seed)), "door");
        let (cell, line) = (school::perkins(false, &mut Rng::new(seed)), school::perkins(true, &mut Rng::new(seed)));
        assert_sound(&cell, "a cell");
        assert_sound(&line, "the end of a line");
        assert!(ring_time(&cell) < 0.3 && ring_time(&line) > 0.4, "only the end of a line rings");
    }
}

#[test]
fn your_friend_pings_every_175_milliseconds() {
    for pitch in [0.75, 1.0, 1.5] {
        let x = school::ping(pitch);
        assert_eq!(x.len(), (0.175 * SR) as usize);
        assert_sound(&x, "ping");
        let part = x.len() / 4;
        assert!(energy(&x[..part]) > 20.0 * energy(&x[2 * part..]), "each ping is over before the next");
    }
}

#[test]
fn lunch_and_math_make_sound() {
    for seed in 0..10 {
        let r = &mut Rng::new(seed);
        assert_sound(&scuffle::thud(0.8, r), "thud");
        assert_sound(&scuffle::chalk(r), "chalk");
        assert_sound(&scuffle::munch(r), "munch");
        assert_sound(&scuffle::crash(r), "crash");
    }
}

#[test]
fn the_street_and_home_make_sound_without_hiss() {
    for seed in 0..10 {
        for (name, _) in street::FX {
            let x = street::fx(name, &mut Rng::new(seed)).unwrap();
            assert_sound(&x, name);
            println!("{name}: {:.0} dB", spikiness(&x));
            if !["car", "horn", "bark", "phone", "siren", "gear0", "gear4", "key60", "pin2"].contains(&name) {  // these have a pitch
                assert!(spikiness(&x) > 12.5, "{name} is fuzzy: {} dB", spikiness(&x));
            }
        }
    }
    assert!(street::fx("nothing", &mut Rng::new(1)).is_none());
}

#[test]
fn the_weekend_makes_sound_without_hiss() {
    for seed in 0..6 {
        for (name, _) in kitchen::FX {
            let x = street::fx(name, &mut Rng::new(seed)).unwrap();
            assert_sound(&x, name);
            println!("{name}: {:.0} dB", spikiness(&x));
            // Frying is separate pops, however many there are.
            if ["butter", "sear", "lid", "cutlery", "clove"].contains(&name) {
                assert!(spikiness(&x) > 12.5, "{name} is fuzzy: {} dB", spikiness(&x));
            }
        }
    }
    for kind in ["west", "east"] {
        let x = kitchen::beat(kind, &mut Rng::new(1)).unwrap();
        assert!(peak(&x) > 0.5 && peak(&x) < 1.0 && rms(&x) > 0.05 && x.iter().all(|s| s.is_finite()), "{kind}");
        assert!(x.len() as f32 / SR > 19.0);
    }
}

#[test]
fn every_room_hums_and_goes_round_without_a_click() {
    for name in rooms::NAMES {
        let x = rooms::tone(name, &mut Rng::new(2)).unwrap();
        assert_eq!(x.len(), (rooms::LONG * SR) as usize, "{name}");
        assert!(x.iter().all(|s| s.is_finite()) && peak(&x) > 0.6, "{name}");
        // The step from the last sample to the first is no bigger than others in there.
        let most = x.windows(2).map(|w| (w[1] - w[0]).abs()).fold(0.0, f32::max);
        assert!((x[0] - x[x.len() - 1]).abs() <= most, "{name} clicks");
        // It's a steady hum, all the way through.
        let (a, b) = (rms(&x[..SR as usize]), rms(&x[x.len() / 2..x.len() / 2 + SR as usize]));
        assert!(a / b < 2.5 && b / a < 2.5, "{name} comes and goes: {a} {b}");
        println!("{name}: rms {:.3}, {:.0}% above 1300 Hz", rms(&x), 100.0 * brightness(&x, 1300.0));
    }
    assert!(rooms::tone("nowhere", &mut Rng::new(1)).is_none());
}

#[test]
fn the_piano_is_in_tune_and_the_band_goes_round() {
    for midi in [48, 60, 69, 76] {
        let x = music::piano(midi, 0.6, 1.0, &mut Rng::new(1));
        let f = 440.0 * 2f32.powf((midi - 69) as f32 / 12.0);
        // As much of the note's own pitch as of anything a semitone either side.
        let near = |k: f32| {
            let w = std::f32::consts::TAU * f * 2f32.powf(k / 12.0) / SR;
            let (mut a, mut b) = (0.0, 0.0);
            for (i, s) in x.iter().take(SR as usize / 2).enumerate() {
                a += s * (w * i as f32).cos();
                b += s * (w * i as f32).sin();
            }
            (a * a + b * b).sqrt()
        };
        assert!(near(0.0) > 4.0 * near(1.0) && near(0.0) > 4.0 * near(-1.0), "{midi}");
    }
    let x = music::combo(&mut Rng::new(3));
    // It never ends, so it needn't end quietly.
    assert!(x.iter().all(|s| s.is_finite()) && peak(&x) > 0.5 && peak(&x) < 1.0);
    assert!((x.len() as f32 / SR - 96.0 * 60.0 / 138.0).abs() < 0.01);
    let jump = (x[0] - x[x.len() - 1]).abs();
    assert!(jump < 0.05, "it clicks when it goes round: {jump}");
    assert!(rms(&x[..SR as usize]) > 0.02 && rms(&x[x.len() - SR as usize..]) > 0.02);
    println!("combo: {:.0} dB", spikiness(&x));
    assert!(street::fx("key999", &mut Rng::new(1)).is_none());
}

#[test]
fn everything_on_the_strip_plays() {
    let mut names: Vec<String> = crate::strip::FX.iter().map(|(n, _)| n.to_string()).collect();
    names.extend((0..4).map(|k| format!("arc_tone{k}")));
    names.extend((0..3).flat_map(|k| [format!("arc_pop{k}"), format!("arc_duck{k}")]));
    for n in ["arc_buzz", "arc_start", "arc_lose", "arc_miss", "arc_tick", "arc_jackpot", "arc_prize", "arc_attract"] {
        names.push(n.to_string());
    }
    for seed in 0..3 {
        for name in &names {
            assert_sound(&street::fx(name, &mut Rng::new(seed)).unwrap(), name);
        }
    }
}

#[test]
fn everything_in_the_gym_and_the_band_hall_plays() {
    for seed in 0..4 {
        for (name, _) in gym::FX {
            assert_sound(&street::fx(name, &mut Rng::new(seed)).unwrap(), name);
        }
        for beat in 0..gym::MARCH {
            assert_sound(&street::fx(&format!("band{beat}"), &mut Rng::new(seed)).unwrap(), "a beat of the band");
        }
        for name in ["rattle", "dribble"] {
            assert_sound(&street::fx(name, &mut Rng::new(seed)).unwrap(), name);
        }
    }
    assert!(street::fx("flute9", &mut Rng::new(1)).is_none() && street::fx("band16", &mut Rng::new(1)).is_none());
    // They're made while the game waits, so none of them can take long.
    for name in ["band0", "serenade", "wet tuba", "boom", "whistle"] {
        let start = std::time::Instant::now();
        street::fx(name, &mut Rng::new(1));
        println!("{name}: {:.1} ms", start.elapsed().as_secs_f32() * 1000.0);
    }
}

#[test]
fn a_car_is_loudest_when_it_is_in_front_of_you() {
    for seed in 0..10 {
        let x = street::fx("car", &mut Rng::new(seed)).unwrap();
        let at = |t: f32| rms(&x[((t - 0.25) * SR) as usize..((t + 0.25) * SR) as usize]);
        let pass = at(street::CAR_PASS);
        assert!(pass > 2.0 * at(2.0) && at(2.0) > 0.01, "{} {pass}", at(2.0));
        assert!(pass > 2.0 * at(5.8));
    }
}

#[test]
fn a_blunt_crackles_and_does_not_bubble() {
    let p = Arc::new(Params::new());
    p.kind.set(2);
    let mut v = Vape::new(SR as f64, p.clone());
    p.press();
    let x = run(&mut v, 3.0);
    assert!(brightness(&x, 1300.0) > 0.03, "{}", brightness(&x, 1300.0));
    assert!(peak(&x) > 0.02 && peak(&x) < 0.6, "{}", peak(&x));
}

#[test]
fn every_sounder_plays_and_the_choices_matter() {
    let song = |beat, bass, lead, ending, cough| sounder::Song { beat, bass, lead, notes: vec![0, -1, 2, 4, 7, -1, 6, 4], bpm: 100.0, ending, cough };
    let make = |s: &sounder::Song, pa| sounder::sounder(s, pa, &mut Rng::new(1));
    let plain = make(&song(1, 1, 0, 0, false), false);
    for (_, steps) in sounder::BEATS {
        assert_eq!(steps.len(), sounder::STEPS);
    }
    for beat in 0..sounder::BEATS.len() {
        for k in 0..4 {
            let x = make(&song(beat, k, k, k, k == 1), k == 2);
            assert_sound(&x, "a sounder");
            assert!((4.0..9.0).contains(&(x.len() as f32 / SR)), "{}", x.len() as f32 / SR);
        }
    }
    assert_ne!(plain, make(&song(1, 1, 0, 0, true), false), "the cough is in there");
    let silent = sounder::Song { notes: vec![-1; 8], ..song(0, 0, 0, 0, false) };
    assert!(peak(&make(&silent, true)) < 1e-3, "nothing in, nothing out");
}

#[test]
fn the_grown_ups_talk() {
    for who in grownups::ids() {
        let x = grownups::say(who, "I'll take that.", &mut Rng::new(1)).unwrap();
        assert_sound(&x, who);
        assert!((0.4..3.0).contains(&(x.len() as f32 / SR)), "{who}");
    }
    assert!(grownups::say("nobody", "Hello.", &mut Rng::new(1)).is_none());
}

#[test]
fn the_embosser_hammers_and_does_not_hiss() {
    let x = school::embosser(6.0, &mut Rng::new(1));
    assert_sound(&x, "embosser");
    assert!((5.0..6.1).contains(&(x.len() as f32 / SR)));
    assert!(spikiness(&x) > 13.0, "{} dB", spikiness(&x));
}

/// The loudest sample against the average level, in decibels. Steady noise is about 12:
/// anything made of separate hits is well above it.
fn spikiness(x: &[f32]) -> f32 {
    20.0 * (peak(x) / rms(x)).log10()
}

#[test]
fn a_sweep_is_hits_not_hiss() {
    for m in &MATERIALS {
        let s = (0..10).map(|k| spikiness(&cane::sweep(m, 0.7, &mut Rng::new(k)))).sum::<f32>() / 10.0;
        assert!(s > 15.0, "{} is fuzzy: {s} dB", m.id);
    }
}

/// Only meaningful in a release build.
#[test]
#[ignore]
fn a_tap_is_ready_at_once() {
    for m in &MATERIALS {
        let r = &mut Rng::new(1);
        let time = |f: &mut dyn FnMut()| {
            (0..5).map(|_| { let t = std::time::Instant::now(); f(); t.elapsed().as_secs_f64() * 1000.0 }).fold(f64::MAX, f64::min)
        };
        let tap = time(&mut || drop(cane::tap(m, 0.5, r)));
        let sweep = time(&mut || drop(cane::sweep(m, 0.7, r)));
        println!("{}: tap {tap:.1} ms, sweep {sweep:.1} ms", m.id);
        assert!(tap < 25.0 && sweep < 50.0, "{}: tap {tap} ms, sweep {sweep} ms", m.id);
    }
}

/// Every sound's length, loudest sample, and loudness with the lows taken out, to compare
/// their balance: `cargo test --release -p delinquent -- --ignored --nocapture`
#[test]
#[ignore]
fn print_the_balance() {
    let show = |name: &str, x: &[f32]| {
        let mut f = Biquad::new_highpass(SR as f64, 300.0, 0.707);
        let heard: Vec<f32> = x.iter().map(|s| f.process(*s)).collect();
        // The loudest 50 milliseconds.
        let loud = heard.chunks(2400).map(|c| (energy(c) / 2400.0).sqrt()).fold(0.0, f32::max);
        println!("{name:28} {:5.0} ms  rings {:4.0} ms  peak {:.2}  heard {:5.1} dB  above 1.5k {:3.0}%",
            x.len() as f32 / SR * 1000.0, ring_time(x) * 1000.0, peak(x), 20.0 * loud.max(1e-6).log10(),
            100.0 * brightness(x, 1500.0));
    };
    let r = &mut Rng::new(7);
    for m in &MATERIALS {
        show(&format!("tap {}", m.id), &cane::tap(m, 0.5, r));
        show(&format!("sweep {}", m.id), &cane::sweep(m, 0.7, r));
    }
    show("swish", &cane::swish(r));
    show("hook tile", &cane::hook(mat("tile"), r));
    show("pull", &cane::pull(3.0, r));
    for m in MATERIALS.iter().filter(|m| m.walk) {
        for s in &SHOES {
            show(&format!("step {} {}", s.id, m.id), &step(m, s, 0.5, r));
        }
    }
    for k in [0.1, 0.5, 1.0] {
        show(&format!("cough {k}"), &cough(Throat::default(), k, false, r));
    }
    show("cough held in", &cough(Throat::default(), 0.7, true, r));
    for kind in 0..2 {
        let p = Arc::new(Params::new());
        p.kind.set(kind);
        let mut v = Vape::new(SR as f64, p.clone());
        p.press();
        show(&format!("vape {kind} pull"), &run(&mut v, 2.0));
        p.release();
        run(&mut v, HOLD);
        show(&format!("vape {kind} exhale"), &run(&mut v, 1.4));
    }
}

/// The plain way to ring modes, one at a time and in double precision.
fn drive_slowly(modes: &[(f32, f32, f32)], force: &[f32], seconds: f32) -> Vec<f32> {
    let mut out = vec![0.0f64; ((seconds * SR) as usize).max(force.len())];
    for &(f, d, gain) in modes.iter().filter(|m| m.0 < SR * 0.45) {
        let w = std::f64::consts::TAU * f as f64 / SR as f64;
        let shrink = (-1.0 / (d.max(1e-4) as f64 * SR as f64)).exp();
        let (c, s) = (w.cos() * shrink, w.sin() * shrink);
        let (mut x, mut y) = (0.0, 0.0);
        for (i, o) in out.iter_mut().enumerate() {
            (x, y) = (c * x - s * y + force.get(i).copied().unwrap_or(0.0) as f64 * gain as f64, s * x + c * y);
            *o += y;
        }
    }
    out.iter().map(|s| *s as f32).collect()
}

#[test]
fn ringing_many_modes_at_once_sounds_the_same_as_one_at_a_time() {
    let r = &mut Rng::new(5);
    let mut force = Vec::new();
    crate::synth::contact(&mut force, 0.0, 0.0006, 1.0);
    crate::synth::contact(&mut force, 0.05, 0.0004, 0.5);
    for n in [1, 3, 8, 9, 16, 17, 32, 33, 40, 41, 100, 300] {
        let modes: Vec<_> = (0..n).map(|_| (r.range(40.0, 9000.0), r.range(0.002, 0.3), r.range(-1.0, 1.0))).collect();
        let (fast, slow) = (crate::material::drive(&modes, &force, 1.0), drive_slowly(&modes, &force, 1.0));
        assert_eq!(fast.len(), slow.len());
        let top = crate::synth::peak(&slow);
        let off = fast.iter().zip(&slow).map(|(a, b)| (a - b).abs()).fold(0.0, f32::max);
        assert!(off < 1e-3 * top, "{n} modes: off by {off}, of {top}");
    }
}

#[test]
fn the_club_and_the_guitars_play() {
    for seed in 0..3 {
        for (name, _) in crate::club::FX {
            if !name.starts_with("defacto") {
                assert_sound(&street::fx(name, &mut Rng::new(seed)).unwrap(), name);
            }
        }
        for m in [40, 52, 64, 76] {
            for kind in ["gtr", "egtr", "pwr"] {
                assert_sound(&street::fx(&format!("{kind}{m}"), &mut Rng::new(seed)).unwrap(), kind);
            }
        }
    }
    assert!(street::fx("gtr999", &mut Rng::new(1)).is_none());
    for name in ["defacto", "defacto_out"] {
        let x = street::fx(name, &mut Rng::new(2)).unwrap();
        assert!(x.iter().all(|s| s.is_finite()) && peak(&x) > 0.5 && peak(&x) < 1.0, "{name}");
        let long = crate::club::BARS as f32 * 4.0 * 60.0 / crate::club::TEMPO;
        assert!((x.len() as f32 / SR - long).abs() < 0.01, "{name} is {} s", x.len() as f32 / SR);
        let jump = (x[0] - x[x.len() - 1]).abs();
        assert!(jump < 0.05, "{name} clicks when it goes round: {jump}");
    }
}

#[test]
fn a_plucked_string_is_in_tune() {
    for midi in [40.0f32, 52.0, 64.0] {
        let x = crate::club::pluck(midi, 1.0, 0.2, 3.0, &mut Rng::new(1));
        let f0 = 440.0 * 2f32.powf((midi - 69.0) / 12.0);
        let near = |cents: f32| {
            let w = std::f32::consts::TAU * f0 * 2f32.powf(cents / 1200.0) / SR;
            let (mut a, mut b) = (0.0, 0.0);
            for (i, s) in x.iter().take(SR as usize / 2).enumerate() {
                a += s * (w * i as f32).cos();
                b += s * (w * i as f32).sin();
            }
            (a * a + b * b).sqrt()
        };
        assert!(near(0.0) > 2.0 * near(60.0) && near(0.0) > 2.0 * near(-60.0), "{midi}");
    }
}

#[test]
fn the_decks_play_and_scratch() {
    let ahh = street::fx("dj_ahh", &mut Rng::new(1)).unwrap();
    assert_sound(&ahh, "dj_ahh");
    let x = street::fx("dj_beat", &mut Rng::new(2)).unwrap();
    let long = crate::dj::BARS as f32 * 4.0 * 60.0 / crate::dj::TEMPO;
    assert!((x.len() as f32 / SR - long).abs() < 0.01, "the beat is {} s", x.len() as f32 / SR);
    assert!(x.iter().all(|s| s.is_finite()) && peak(&x) > 0.5 && peak(&x) < 1.0);
    // Forward then back, the fader open: something comes out, about as long as the moves.
    let push = crate::dj::scratch(&ahh, 0.02, &[(0.09, 0.3, 2.0), (0.09, 2.0, 0.2)], &[], &mut Rng::new(3));
    assert!((push.len() as f32 / SR - 0.19).abs() < 0.02 && peak(&push) > 0.2);
    let pull = crate::dj::scratch(&ahh, 0.23, &[(0.09, -0.3, -2.0), (0.09, -2.0, -0.2)], &[], &mut Rng::new(3));
    assert!(peak(&pull) > 0.2 && pull.iter().all(|s| s.is_finite()));
    // The fader shut after 0.05 s: silence after that.
    let cut = crate::dj::scratch(&ahh, 0.02, &[(0.2, 1.0, 1.0)], &[(0.0, 0.05)], &mut Rng::new(3));
    assert!(peak(&cut[crate::synth::samples(0.06)..]) < 1e-6);
}
