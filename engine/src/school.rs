//! Things around the school: the bell, the doors, the pages of a big book, the embosser, and
//! your friend's ping.

use crate::material::{decay, drive};
use crate::synth::{chatter, contact, mix, samples, set_peak, trim, Rng};

/// The class bell: an electric hammer battering a steel gong about seventeen times a second,
/// and the gong ringing on when it stops.
pub fn bell(seconds: f32, rng: &mut Rng) -> Vec<f32> {
    let mut force = Vec::new();
    let mut t = 0.0;
    while t < seconds.clamp(0.2, 8.0) {
        contact(&mut force, t, 0.0003, rng.range(0.8, 1.0));
        // The hammer springs back and just touches again.
        contact(&mut force, t + 0.008, 0.0004, rng.range(0.1, 0.25));
        t += rng.range(0.056, 0.061);
    }
    let base = 735.0;
    let gong: Vec<_> = [1.0, 1.006, 1.71, 2.58, 3.67, 4.93, 6.4, 8.2]
        .iter()
        .map(|r| (base * r, decay(base * r, 0.0008, 0.5), rng.range(0.5, 1.0) / f32::sqrt(*r)))
        .collect();
    let mut out = drive(&gong, &force, seconds + 2.5);
    set_peak(&mut out, 1.0);
    // The clack of the hammer's own armature, in its box.
    let armature: Vec<_> = [210.0, 470.0, 940.0].iter().map(|&f| (f, 0.006, 1.0)).collect();
    let mut clack = drive(&armature, &force, seconds + 0.1);
    set_peak(&mut clack, 1.0);
    mix(&mut out, &clack, 0.0, 0.25);
    set_peak(&mut out, 0.6);
    trim(&mut out);
    out
}

/// Turning a page of a big old Bible: stiff paper crackling over, then flopping down.
pub fn page(rng: &mut Rng) -> Vec<f32> {
    let long = rng.range(0.22, 0.34);
    let hump = |t: f32| (std::f32::consts::PI * (t / long).min(1.0)).sin();
    let crackle = chatter(rng, long, 0.0004, |t| 40.0 + 210.0 * hump(t), hump);
    let sheet: Vec<_> = [640.0, 980.0, 1450.0, 2100.0, 3050.0].iter().map(|f| (f * rng.range(0.9, 1.1), 0.0014, 1.0)).collect();
    let mut out = drive(&sheet, &crackle, long + 0.03);
    set_peak(&mut out, 0.16);
    let mut flop = Vec::new();
    contact(&mut flop, 0.0, 0.004, 1.0);
    let book = [(150.0, 0.014, 1.0), (265.0, 0.01, 0.8), (430.0, 0.006, 0.5)];
    let mut thump = drive(&book, &flop, 0.12);
    set_peak(&mut thump, 0.2);
    mix(&mut out, &thump, long * 0.95, 1.0);
    trim(&mut out);
    out
}

/// Seconds from one of your friend's pings to the next.
pub const PING_GAP: f32 = 0.175;

/// One ping, exactly as long as the gap, so that looping it pings on forever: a small steel
/// bar, struck. `pitch` is 1 when he's level with you, higher when he's upstairs.
pub fn ping(pitch: f32) -> Vec<f32> {
    let mut force = Vec::new();
    contact(&mut force, 0.0, 0.0003, 1.0);
    let f = 1180.0 * pitch.clamp(0.4, 2.5);
    let modes = [(f, 0.03, 1.0), (f * 1.004, 0.028, 0.5), (f * 2.757, 0.012, 0.5), (f * 5.404, 0.005, 0.3)];
    let mut out = drive(&modes, &force, PING_GAP);
    let n = samples(PING_GAP);
    out.resize(n, 0.0);
    // It has to meet its own beginning without a click.
    let fade = 480;
    for (i, s) in out[n - fade..].iter_mut().enumerate() {
        *s *= 1.0 - (i + 1) as f32 / fade as f32;
    }
    set_peak(&mut out, 0.5);
    out
}

/// A classroom door: the lever goes down, the latch lets go, and the closer slams it home.
pub fn door(rng: &mut Rng) -> Vec<f32> {
    let mut latch = Vec::new();
    for (at, amp) in [(0.0, 0.5), (0.045, 0.9), (0.052, 0.4)] {
        contact(&mut latch, at * rng.range(0.9, 1.1), 0.0004, amp);
    }
    let shut = rng.range(0.42, 0.52);
    contact(&mut latch, shut + 0.012, 0.0004, 1.0);
    let steel: Vec<_> = [720.0, 1260.0, 2150.0, 3340.0, 4900.0].iter().map(|f| (f * rng.range(0.95, 1.05), 0.013, 1.0)).collect();
    let mut out = drive(&steel, &latch, shut + 0.2);
    set_peak(&mut out, 0.3);
    let mut slam = Vec::new();
    contact(&mut slam, 0.0, 0.0035, 1.0);
    contact(&mut slam, rng.range(0.02, 0.03), 0.003, 0.25);
    let slab: Vec<_> = [(72.0, 0.07), (118.0, 0.06), (187.0, 0.045), (296.0, 0.03), (430.0, 0.02), (690.0, 0.01)]
        .iter()
        .map(|&(f, d)| (f * rng.range(0.95, 1.05), d, rng.range(0.6, 1.0)))
        .collect();
    let mut thump = drive(&slab, &slam, 0.5);
    set_peak(&mut thump, 0.6);
    mix(&mut out, &thump, shut, 1.0);
    trim(&mut out);
    out
}

/// One press on a Perkins brailler, a cast metal box of levers: the keys go down together, the
/// pins hit the paper, and the carriage drops one notch along when you let go. At the end of the
/// line its bell dings and the carriage is hauled back, ratcheting, into its stop.
pub fn perkins(end: bool, rng: &mut Rng) -> Vec<f32> {
    let (mut keys, mut teeth) = (Vec::new(), Vec::new());
    // Fingers never land quite together.
    for _ in 0..3 {
        contact(&mut keys, rng.range(0.0, 0.012), 0.0014, rng.range(0.2, 0.4));
    }
    contact(&mut keys, rng.range(0.03, 0.04), 0.0009, 1.0);
    let up = rng.range(0.1, 0.13);
    contact(&mut keys, up, 0.0012, 0.45);
    contact(&mut teeth, up + 0.012, 0.0005, 0.8);
    let mut long = 0.4;
    if end {
        let mut t = 0.45;
        for _ in 0..26 {
            contact(&mut teeth, t, 0.0004, rng.range(0.3, 0.6));
            t += rng.range(0.011, 0.015);
        }
        contact(&mut keys, t, 0.0018, 1.3);
        long = t + 0.4;
    }
    let case: Vec<_> = [(128.0, 0.03), (243.0, 0.026), (415.0, 0.02), (760.0, 0.014), (1310.0, 0.01), (2240.0, 0.007)]
        .iter()
        .map(|&(f, d)| (f * rng.range(0.98, 1.02), d, rng.range(0.6, 1.0)))
        .collect();
    let mut out = drive(&case, &keys, long);
    set_peak(&mut out, 0.6);
    let mut pawl = drive(&[(1180.0, 0.008, 1.0), (2370.0, 0.006, 0.8), (3900.0, 0.004, 0.5)], &teeth, long);
    set_peak(&mut pawl, 0.25);
    mix(&mut out, &pawl, 0.0, 1.0);
    if end {
        let mut hammer = Vec::new();
        contact(&mut hammer, 0.0, 0.0003, 1.0);
        let mut ding = drive(&[(2090.0, 0.28, 1.0), (2099.0, 0.26, 0.5), (5480.0, 0.1, 0.4)], &hammer, 1.4);
        set_peak(&mut ding, 0.22);
        mix(&mut out, &ding, 0.14, 1.0);
    }
    trim(&mut out);
    out
}

/// A braille embosser, the loudest thing in the building: a row of solenoid pins hammers a
/// line of dots into heavy paper against a steel bar, the feed ratchets, and it does it again.
pub fn embosser(seconds: f32, rng: &mut Rng) -> Vec<f32> {
    let seconds = seconds.clamp(1.0, 60.0);
    let (mut pins, mut feed) = (Vec::new(), Vec::new());
    let mut t = 0.0;
    while t < seconds - 0.3 {
        // A line of cells. Spaces between the words leave gaps.
        let end = (t + rng.range(0.55, 1.05)).min(seconds - 0.25);
        while t < end {
            if !rng.chance(0.16) {
                contact(&mut pins, t, 0.0005, rng.range(0.55, 1.0));
                // The pin springing back on its stop.
                contact(&mut pins, t + 0.007, 0.0006, rng.range(0.15, 0.3));
            }
            t += 0.024;
        }
        t += 0.03;
        for k in 0..5 {
            contact(&mut feed, t + k as f32 * 0.021, 0.0005, rng.range(0.6, 1.0));
        }
        t += 0.15;
    }
    let bar: Vec<_> = [148.0, 317.0, 540.0, 905.0, 1490.0, 2380.0, 3720.0].iter().map(|&f| (f, decay(f, 0.02, 0.03), rng.range(0.6, 1.0))).collect();
    let mut out = drive(&bar, &pins, seconds);
    set_peak(&mut out, 0.8);
    let pawl: Vec<_> = [860.0, 1730.0, 2900.0].iter().map(|&f| (f, 0.008, 1.0)).collect();
    let mut ratchet = drive(&pawl, &feed, seconds);
    set_peak(&mut ratchet, 0.3);
    mix(&mut out, &ratchet, 0.0, 1.0);
    set_peak(&mut out, 0.8);
    trim(&mut out);
    out
}
