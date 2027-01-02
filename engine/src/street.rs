//! The walk home, the back room of braille club, and your own room: traffic, a dog, a fence, a
//! shopping cart, a money counter, a phone, a lighter. Everything is hits and resonances.

use crate::material::drive;
use crate::synth::{center, chatter, contact, mix, set_peak, trim, Rng};

/// Seconds from the start of a car until it's right in front of you.
pub const CAR_PASS: f32 = 4.0;
const CAR_LONG: f32 = 6.5;

/// A car going by on the road. You hear its engine fire, higher coming and lower going, and both
/// its axles thump over a joint as it passes.
pub fn car(rng: &mut Rng) -> Vec<f32> {
    let speed = rng.range(12.0, 17.0);
    let firing = rng.range(52.0, 88.0);
    let far = |t: f32| (9.0 + (speed * (t - CAR_PASS)).powi(2)).sqrt();
    let near = |t: f32| 3.0 / far(t);
    // How much the pitch is raised by its coming towards you.
    let shift = |t: f32| 1.0 / (1.0 + speed * speed * (t - CAR_PASS) / far(t) / 343.0);
    let mut engine = Vec::new();
    let (mut t, mut k) = (0.0, 0);
    while t < CAR_LONG {
        let fade = (t / 0.5).min(1.0) * ((CAR_LONG - t) / 0.6).min(1.0);
        // One cylinder is always weaker, which is what makes it an engine and not a tone.
        let cylinder = [1.0, 0.8, 0.95, 0.6][k % 4];
        contact(&mut engine, t, 0.0045 - 0.0025 * near(t), cylinder * near(t).powf(0.8) * fade * rng.range(0.85, 1.0));
        t += 1.0 / (firing * shift(t));
        k += 1;
    }
    let pipe = [(58.0, 0.03, 1.0), (117.0, 0.024, 1.0), (196.0, 0.016, 0.8), (330.0, 0.01, 0.6), (560.0, 0.006, 0.4), (980.0, 0.003, 0.25)];
    let mut out = drive(&pipe, &engine, CAR_LONG);
    set_peak(&mut out, 0.75);
    // The tread, slapping the road.
    let tread = chatter(rng, CAR_LONG, 0.0012, |_| 330.0, |t| near(t).powi(2) * ((CAR_LONG - t) / 0.6).min(1.0));
    let mut tires = drive(&[(310.0, 0.005, 1.0), (640.0, 0.003, 0.7), (1150.0, 0.0015, 0.4)], &tread, CAR_LONG);
    set_peak(&mut tires, 0.22);
    mix(&mut out, &tires, 0.0, 1.0);
    let mut joint = Vec::new();
    contact(&mut joint, 0.0, 0.004, 1.0);
    contact(&mut joint, 2.6 / speed, 0.004, 0.8);
    let mut thump = drive(&[(74.0, 0.05, 1.0), (143.0, 0.03, 0.8), (290.0, 0.015, 0.4)], &joint, 0.6);
    set_peak(&mut thump, 0.5);
    mix(&mut out, &thump, CAR_PASS, 1.0);
    set_peak(&mut out, 0.85);
    trim(&mut out);
    out
}

/// A steady buzz of `hz`: a reed or a string, as a train of equal pushes.
pub fn buzz_train(hz: f32, seconds: f32, touch: f32, swell: impl Fn(f32) -> f32) -> Vec<f32> {
    let mut force = Vec::new();
    let mut t = 0.0;
    while t < seconds {
        contact(&mut force, t, touch, swell(t / seconds));
        t += 1.0 / hz;
    }
    force
}

/// A car horn: two steel reeds a third apart.
pub fn horn(rng: &mut Rng) -> Vec<f32> {
    let long = rng.range(0.35, 0.6);
    let mut out = Vec::new();
    for hz in [415.0, 522.0] {
        let force = buzz_train(hz * rng.range(0.99, 1.01), long, 0.0004, |u| (u * 20.0).min(1.0) * ((1.0 - u) * 14.0).min(1.0));
        let x = drive(&[(hz * 2.0, 0.003, 0.8), (1850.0, 0.0018, 1.0), (2900.0, 0.0012, 0.7)], &force, long + 0.1);
        mix(&mut out, &x, 0.0, 1.0);
    }
    set_peak(&mut out, 0.6);
    trim(&mut out);
    out
}

/// A big dog behind a fence, once or twice.
pub fn bark(rng: &mut Rng) -> Vec<f32> {
    let mut out = Vec::new();
    let mut at = 0.0;
    for _ in 0..if rng.chance(0.5) { 2 } else { 1 } {
        let long = rng.range(0.11, 0.17);
        let top = rng.range(330.0, 400.0);
        let mut force = Vec::new();
        let mut t = 0.0;
        while t < long {
            let u = t / long;
            contact(&mut force, t, 0.0007, (std::f32::consts::PI * u.powf(0.6)).sin() * rng.range(0.7, 1.0));
            t += rng.range(0.93, 1.07) / (top * (0.62 + 0.38 * (std::f32::consts::PI * (u * 0.8 + 0.1)).sin()));
        }
        let throat = [(430.0, 0.006, 1.0), (920.0, 0.004, 1.0), (1650.0, 0.0025, 0.6), (2700.0, 0.0015, 0.3)];
        let mut x = drive(&throat, &force, long + 0.08);
        set_peak(&mut x, rng.range(0.6, 0.8));
        mix(&mut out, &x, at, 1.0);
        at += long + rng.range(0.12, 0.2);
    }
    trim(&mut out);
    out
}

/// Something heavy running into a chain-link fence: hundreds of steel links, all loose.
pub fn fence(rng: &mut Rng) -> Vec<f32> {
    let force = chatter(rng, 0.8, 0.0003, |t| 150.0 * (-t / 0.3).exp(), |t| (-t / 0.22).exp());
    let links: Vec<_> = (0..14).map(|_| (rng.range(1100.0, 5600.0), rng.range(0.012, 0.045), rng.range(0.4, 1.0))).collect();
    let mut out = drive(&links, &force, 1.2);
    set_peak(&mut out, 0.45);
    let mut post = Vec::new();
    contact(&mut post, 0.0, 0.0012, 1.0);
    let mut pole = drive(&[(212.0, 0.12, 1.0), (585.0, 0.09, 0.7), (1146.0, 0.06, 0.4)], &post, 0.9);
    set_peak(&mut pole, 0.35);
    mix(&mut out, &pole, 0.0, 1.0);
    trim(&mut out);
    out
}

/// A shopping cart shoved along a sidewalk: the cage shakes, and one wheel is bad.
pub fn cart(rng: &mut Rng) -> Vec<f32> {
    let long = rng.range(0.6, 0.9);
    let force = chatter(rng, long, 0.0005, |t| 25.0 + 40.0 * (std::f32::consts::PI * t / long).sin(), |t| (std::f32::consts::PI * t / long).sin());
    let cage: Vec<_> = [410.0, 730.0, 1120.0, 1580.0, 2230.0, 3050.0, 4200.0].iter().map(|f| (f * rng.range(0.96, 1.04), 0.028, rng.range(0.4, 1.0))).collect();
    let mut out = drive(&cage, &force, long + 0.3);
    set_peak(&mut out, 0.4);
    let mut wheel = Vec::new();
    let mut t = 0.03;
    while t < long {
        contact(&mut wheel, t, 0.002, 1.0);
        contact(&mut wheel, t + 0.03, 0.0015, 0.5);
        t += 0.13;
    }
    let mut knock = drive(&[(190.0, 0.012, 1.0), (420.0, 0.008, 0.6)], &wheel, long + 0.1);
    set_peak(&mut knock, 0.25);
    mix(&mut out, &knock, 0.0, 1.0);
    trim(&mut out);
    out
}

/// A money counter running through a stack of bills, and its clack when it's done.
pub fn counter(rng: &mut Rng) -> Vec<f32> {
    let long = rng.range(0.9, 1.3);
    let (mut bills, mut motor, mut stop) = (Vec::new(), Vec::new(), Vec::new());
    let mut t = 0.0;
    while t < long {
        contact(&mut bills, t, 0.0006, rng.range(0.7, 1.0));
        t += rng.range(0.031, 0.034);
    }
    let mut t = 0.0;
    while t < long + 0.08 {
        contact(&mut motor, t, 0.0025, 1.0);
        t += 1.0 / 118.0;
    }
    contact(&mut stop, 0.0, 0.0007, 1.0);
    contact(&mut stop, 0.05, 0.0006, 0.5);
    let mut out = drive(&[(720.0, 0.003, 1.0), (1240.0, 0.002, 1.0), (2300.0, 0.0012, 0.8)], &bills, long + 0.05);
    set_peak(&mut out, 0.45);
    let mut hum = drive(&[(118.0, 0.02, 1.0), (354.0, 0.01, 0.5)], &motor, long + 0.2);
    set_peak(&mut hum, 0.14);
    mix(&mut out, &hum, 0.0, 1.0);
    let mut clack = drive(&[(310.0, 0.02, 1.0), (890.0, 0.012, 0.8), (2100.0, 0.007, 0.6)], &stop, 0.25);
    set_peak(&mut clack, 0.6);
    mix(&mut out, &clack, long + 0.05, 1.0);
    trim(&mut out);
    out
}

/// A phone buzzing itself across a table, twice.
pub fn phone(rng: &mut Rng) -> Vec<f32> {
    let mut force = Vec::new();
    for burst in [0.0, 0.42] {
        let mut t = 0.0;
        let mut k = 0;
        while t < 0.28 {
            // It bounces, so every other knock is weaker.
            contact(&mut force, burst + t, 0.0013, if k % 2 == 0 { 1.0 } else { 0.45 } * rng.range(0.85, 1.0));
            t += 1.0 / 168.0;
            k += 1;
        }
    }
    let table = [(168.0, 0.012, 1.0), (335.0, 0.012, 0.9), (610.0, 0.007, 0.7), (1240.0, 0.004, 0.5)];
    let mut out = drive(&table, &force, 0.85);
    set_peak(&mut out, 0.5);
    trim(&mut out);
    out
}

/// A steel lighter: the lid, the wheel, the lid.
pub fn lighter(rng: &mut Rng) -> Vec<f32> {
    let mut lid = Vec::new();
    contact(&mut lid, 0.0, 0.0003, 0.8);
    contact(&mut lid, rng.range(0.8, 0.95), 0.0004, 1.0);
    let mut out = drive(&[(2480.0, 0.05, 1.0), (3910.0, 0.04, 0.8), (6050.0, 0.025, 0.5), (1310.0, 0.012, 0.6)], &lid, 1.2);
    set_peak(&mut out, 0.4);
    let flint = chatter(rng, 0.07, 0.0002, |_| 700.0, |t| 1.0 - t / 0.09);
    let mut wheel = drive(&[(3300.0, 0.002, 1.0), (5200.0, 0.0015, 0.8), (1700.0, 0.002, 0.5)], &flint, 0.1);
    set_peak(&mut wheel, 0.35);
    mix(&mut out, &wheel, rng.range(0.25, 0.35), 1.0);
    trim(&mut out);
    out
}

/// Half a turn of a steel grinder: its teeth going past each other.
pub fn grind(rng: &mut Rng) -> Vec<f32> {
    let long = rng.range(0.12, 0.17);
    let teeth = chatter(rng, long, 0.0008, |_| 95.0, |t| 1.0 - 0.6 * t / long);
    let mut out = drive(&[(820.0, 0.008, 0.8), (1540.0, 0.01, 1.0), (2720.0, 0.007, 0.6), (240.0, 0.006, 0.8)], &teeth, long + 0.06);
    set_peak(&mut out, 0.45);
    trim(&mut out);
    out
}

/// An old window sash going up, or down, and stopping.
pub fn sash(rng: &mut Rng) -> Vec<f32> {
    let long = rng.range(0.5, 0.7);
    let rub = chatter(rng, long, 0.0016, |t| 60.0 + 90.0 * t / long, |t| 0.4 + 0.6 * t / long);
    let mut out = drive(&[(230.0, 0.01, 1.0), (470.0, 0.007, 0.8), (905.0, 0.004, 0.5)], &rub, long + 0.05);
    set_peak(&mut out, 0.3);
    let mut end = Vec::new();
    contact(&mut end, 0.0, 0.002, 1.0);
    let mut thunk = drive(&[(135.0, 0.04, 1.0), (290.0, 0.025, 0.8), (640.0, 0.03, 0.4), (1720.0, 0.05, 0.25)], &end, 0.5);
    set_peak(&mut thunk, 0.55);
    mix(&mut out, &thunk, long, 1.0);
    trim(&mut out);
    out
}

/// A swallow: the back of the throat shutting, and opening again a little higher.
pub fn gulp(rng: &mut Rng) -> Vec<f32> {
    let up = rng.range(0.95, 1.08);
    let mut shut = Vec::new();
    contact(&mut shut, 0.0, 0.006, 1.0);
    let mut out = drive(&[(150.0 * up, 0.02, 1.0), (310.0 * up, 0.012, 0.7), (720.0 * up, 0.004, 0.25)], &shut, 0.2);
    set_peak(&mut out, 0.5);
    let mut open = Vec::new();
    contact(&mut open, 0.0, 0.003, 1.0);
    let mut click = drive(&[(260.0 * up, 0.016, 1.0), (540.0 * up, 0.01, 0.8), (1300.0 * up, 0.003, 0.4)], &open, 0.15);
    set_peak(&mut click, 0.38);
    mix(&mut out, &click, rng.range(0.1, 0.13), 1.0);
    trim(&mut out);
    out
}

/// The door of a bathroom stall: a sheet of steel swinging to, and the bolt.
pub fn stall(rng: &mut Rng) -> Vec<f32> {
    let mut force = Vec::new();
    contact(&mut force, 0.0, 0.0022, 1.0);
    contact(&mut force, rng.range(0.05, 0.07), 0.0018, 0.4);
    contact(&mut force, rng.range(0.1, 0.13), 0.0016, 0.15);
    let mut out = drive(&[(96.0, 0.09, 1.0), (173.0, 0.07, 0.9), (318.0, 0.06, 0.7), (560.0, 0.05, 0.45), (1040.0, 0.04, 0.3)], &force, 0.7);
    set_peak(&mut out, 0.5);
    let mut bolt = Vec::new();
    contact(&mut bolt, 0.0, 0.0005, 0.35);
    contact(&mut bolt, rng.range(0.06, 0.08), 0.0004, 1.0);
    let mut clack = drive(&[(1250.0, 0.018, 1.0), (2380.0, 0.014, 0.8), (3900.0, 0.008, 0.4), (420.0, 0.02, 0.5)], &bolt, 0.25);
    set_peak(&mut clack, 0.4);
    mix(&mut out, &clack, 0.34, 1.0);
    trim(&mut out);
    out
}

/// A police siren, one long wail up and down: a horn driven by pushes of air.
pub fn siren(rng: &mut Rng) -> Vec<f32> {
    let long = 3.2;
    let top = rng.range(1050.0, 1150.0);
    let mut force = Vec::new();
    let mut t = 0.0;
    while t < long {
        let u = t / long;
        contact(&mut force, t, 0.0005, (u * 12.0).min(1.0) * ((1.0 - u) * 6.0).min(1.0));
        t += 1.0 / (520.0 + (top - 520.0) * (std::f32::consts::PI * u).sin().powf(0.7));
    }
    let mut out = drive(&[(780.0, 0.002, 0.8), (1500.0, 0.0015, 1.0), (2600.0, 0.001, 0.5)], &force, long + 0.1);
    set_peak(&mut out, 0.55);
    trim(&mut out);
    out
}

/// The old made shot: a plate on a frying pan (the user). The pistol is gun.rs now.
#[allow(dead_code)]
pub fn shot(rng: &mut Rng) -> Vec<f32> {
    let mut force = Vec::new();
    contact(&mut force, 0.0, 0.00025, 1.0);
    contact(&mut force, 0.0012, 0.004, 0.8);
    let body = [(88.0, 0.05, 1.0), (170.0, 0.035, 1.0), (410.0, 0.015, 0.9), (1150.0, 0.006, 0.8), (2900.0, 0.003, 0.7)];
    let mut out = drive(&body, &force, 0.6);
    set_peak(&mut out, 1.0);
    let mut echo = Vec::new();
    for (at, loud) in [(0.11, 0.4), (0.19, 0.28), (0.34, 0.2), (0.52, 0.12), (0.8, 0.06)] {
        contact(&mut echo, at * rng.range(0.92, 1.08), 0.0015, loud);
    }
    let mut back = drive(&[(120.0, 0.05, 1.0), (260.0, 0.03, 0.9), (620.0, 0.015, 0.5)], &echo, 1.3);
    set_peak(&mut back, 0.35);
    mix(&mut out, &back, 0.0, 1.0);
    set_peak(&mut out, 0.95);
    trim(&mut out);
    out
}

/// A hammer falling on nothing.
pub fn click(rng: &mut Rng) -> Vec<f32> {
    let mut force = Vec::new();
    contact(&mut force, 0.0, 0.0004, 0.4);
    contact(&mut force, rng.range(0.05, 0.07), 0.0003, 1.0);
    let mut out = drive(&[(1900.0, 0.01, 1.0), (3400.0, 0.008, 0.7), (720.0, 0.008, 0.6)], &force, 0.2);
    set_peak(&mut out, 0.45);
    trim(&mut out);
    out
}

/// You, asleep in class: the back of your throat flapping as you breathe in, then letting go.
pub fn snore(rng: &mut Rng) -> Vec<f32> {
    let long = rng.range(0.9, 1.2);
    let mut force = Vec::new();
    let mut t = 0.0;
    while t < long {
        let u = t / long;
        contact(&mut force, t, 0.0028, (std::f32::consts::PI * u.powf(1.4)).sin() * rng.range(0.6, 1.0));
        t += rng.range(0.85, 1.15) / (24.0 + 16.0 * u);
    }
    let throat = [(120.0, 0.012, 1.0), (265.0, 0.009, 0.9), (540.0, 0.005, 0.6), (1150.0, 0.0025, 0.3)];
    let mut out = drive(&throat, &force, long + 0.15);
    set_peak(&mut out, 0.55);
    trim(&mut out);
    out
}

/// How long each piece of the car's engine lasts, and how much of it fades into the next.
const RUNNING: f32 = 0.6;
const OVERLAP: f32 = 0.15;

/// A moment of the car you're in, at one of six speeds. Played one after another they join up.
pub fn running(gear: usize, rng: &mut Rng) -> Vec<f32> {
    let firing = [26.0, 40.0, 56.0, 74.0, 94.0, 116.0][gear.min(5)];
    let mut force = Vec::new();
    let (mut t, mut k) = (0.0, 0);
    while t < RUNNING {
        let fade = (t / OVERLAP).min(1.0) * ((RUNNING - t) / OVERLAP).min(1.0);
        contact(&mut force, t, 0.0035, [1.0, 0.75, 0.95, 0.6][k % 4] * fade * rng.range(0.88, 1.0));
        t += 1.0 / firing;
        k += 1;
    }
    let cabin = [(52.0, 0.03, 1.0), (104.0, 0.022, 1.0), (185.0, 0.014, 0.7), (340.0, 0.008, 0.45), (720.0, 0.004, 0.2)];
    let mut out = drive(&cabin, &force, RUNNING + 0.05);
    set_peak(&mut out, 0.5);
    out // not trimmed: the pieces have to line up
}

/// Any of these by name, ready to play.
pub fn fx(name: &str, rng: &mut Rng) -> Option<Vec<f32>> {
    if let Some(x) = crate::club::looped(name, rng) {
        return Some(x);
    }
    if let Some(x) = crate::dj::looped(name, rng) {
        return Some(x);
    }
    if let Some(x) = crate::tube::fx(name, rng) {
        return Some(x);  // loops and all: not trimmed
    }
    let mut x = match name {
        "car" => crate::cars::passby(2.0 * CAR_PASS, rng),
        "horn" => horn(rng),
        "bark" => bark(rng),
        "fence" => fence(rng),
        "cart" => cart(rng),
        "counter" => counter(rng),
        "phone" => phone(rng),
        "lighter" => lighter(rng),
        "grind" => grind(rng),
        "sash" => sash(rng),
        "stall" => stall(rng),
        "gulp" => gulp(rng),
        "siren" => siren(rng),
        "shot" => crate::gun::pistol(rng),
        "click" => click(rng),
        "snore" => snore(rng),
        "gear0" => crate::cars::inside(RUNNING, 0.0 / 5.0, OVERLAP, rng),
        "gear1" => crate::cars::inside(RUNNING, 1.0 / 5.0, OVERLAP, rng),
        "gear2" => crate::cars::inside(RUNNING, 2.0 / 5.0, OVERLAP, rng),
        "gear3" => crate::cars::inside(RUNNING, 3.0 / 5.0, OVERLAP, rng),
        "gear4" => crate::cars::inside(RUNNING, 4.0 / 5.0, OVERLAP, rng),
        "gear5" => crate::cars::inside(RUNNING, 5.0 / 5.0, OVERLAP, rng),
        _ => match crate::music::fx(name, rng) {
            Some(x) => x,
            None => crate::kitchen::fx(name, rng).or_else(|| crate::gym::fx(name, rng)).or_else(|| crate::strip::fx(name, rng)).or_else(|| crate::club::fx(name, rng)).or_else(|| crate::dj::fx(name, rng))?,
        },
    };
    center(&mut x);
    trim(&mut x);
    Some(x)
}

/// (name, what it is), for the sound bench.
pub const FX: [(&str, &str); 21] = [
    ("car", "A car going by"),
    ("horn", "A car horn"),
    ("bark", "The dog"),
    ("fence", "The dog hitting the fence"),
    ("cart", "A shopping cart"),
    ("counter", "The money counter"),
    ("phone", "A phone on the table"),
    ("lighter", "Your lighter"),
    ("grind", "The grinder"),
    ("sash", "Your window"),
    ("stall", "A bathroom stall, shut and bolted"),
    ("gulp", "You, swallowing a cough"),
    ("siren", "A police siren"),
    ("shot", "The pistol"),
    ("click", "An empty gun"),
    ("snore", "You, asleep in class"),
    ("gear0", "The car you're in, idling"),
    ("gear4", "The car you're in, going fast"),
    ("key60", "Dr. McMillan's piano"),
    ("pin2", "The pins of the print feeler"),
    ("scan", "The reading machine"),
];
