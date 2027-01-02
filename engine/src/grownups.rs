//! The adults who aren't the science teacher. Every adult at school speaks with Klattara, and
//! every student with ReLoq C.

use klattara::{find_voice, speak_text, Voice};

use crate::synth::{set_peak, trim, Rng};
use crate::SR;

/// (id, Klattara's voice, pitch in Hz, head size, inflection, rate, roughness)
type Grownup = (&'static str, &'static str, f64, f64, f64, f64, f64);

const GROWNUPS: [Grownup; 36] = [
    // Big, tired, and has seen it all.
    ("principal", "Gary", 82.0, 112.0, 0.85, 0.95, 14.0),
    // Warm, quick, and up to something.
    ("tvi", "Brittany", 186.0, 100.0, 1.3, 1.08, 2.0),
    // Flat, exact, and reading you the punctuation.
    ("math", "Brittany", 212.0, 93.0, 0.6, 0.86, 6.0),
    // Forty years of lunch.
    ("lunch", "Brittany", 148.0, 112.0, 0.95, 0.95, 32.0),
    // Knows something is up.
    ("mom", "Brittany", 198.0, 104.0, 1.15, 1.0, 5.0),
    // Out on the street: one with a cart, one selling things, one full of wisdom, and one who
    // wants what's in your pockets.
    ("cart", "David", 142.0, 99.0, 1.5, 1.25, 30.0),
    ("seller", "Taylor", 176.0, 96.0, 1.35, 1.3, 26.0),
    ("wise", "Steve", 96.0, 108.0, 0.8, 0.85, 22.0),
    ("robber", "Gary", 104.0, 103.0, 1.0, 1.12, 20.0),
    // Out of breath, and not paid enough for this.
    ("cop", "Steve", 124.0, 106.0, 1.15, 1.15, 12.0),
    // The music teacher. Warm, easy, and always a little bit behind the beat.
    ("mcmillan", "Steve", 106.0, 109.0, 1.4, 0.94, 9.0),
    // Has been shouting over a gym full of basketballs for thirty years.
    ("coach", "Gary", 118.0, 107.0, 1.2, 1.12, 34.0),
    // A very polite man at the state department of education.
    ("state", "Taylor", 132.0, 104.0, 0.85, 0.96, 6.0),
    // In the back room of Guitar Center. Talks like a review of an amplifier.
    ("dealer", "Steve", 114.0, 104.0, 0.9, 0.84, 18.0),
    // Not a person: everything old that talks in the TVI's closet.
    ("machine", "David", 118.0, 96.0, 0.08, 0.88, 0.0),
    // The strip. Behind the smoke shop's glass: has seen every fake ID there is.
    ("clerk", "Gary", 96.0, 106.0, 0.7, 0.9, 28.0),
    // Owns the arcade, lives in the arcade, smells like the arcade.
    ("owner", "David", 128.0, 101.0, 1.25, 1.1, 16.0),
    // Runs the car wash, and would like everybody to stop touching things.
    ("manager", "Taylor", 150.0, 99.0, 1.1, 1.05, 10.0),
    // Big Mark. Opened the De Facto so kids had somewhere to go. Huge, slow, and very kind.
    ("bigmark", "Gary", 74.0, 120.0, 1.25, 0.9, 26.0),
    // His man at the door, who has never once smiled on the clock.
    ("bouncer", "Steve", 92.0, 114.0, 0.55, 0.95, 18.0),
    // On the floor at Guitar Center, on commission, and so happy to see you.
    ("salesman", "Taylor", 140.0, 101.0, 1.4, 1.12, 6.0),
    // Colton: Jackson's big brother, nineteen, and sure he's going to own the strip. Quick, loud,
    // and a little too pleased with himself.
    ("colton", "David", 112.0, 102.0, 1.35, 1.16, 11.0),
    // The train. The conductor has said "tickets please" ten thousand times and means it less every time.
    ("conductor", "Steve", 110.0, 105.0, 0.75, 1.0, 16.0),
    // Preaches up and down the front car every day, louder at every stop.
    ("preacher", "Gary", 100.0, 110.0, 1.7, 1.05, 24.0),
    // Somebody's auntie, on her way home from work, with a bag of snacks for everybody.
    ("auntie", "Brittany", 172.0, 106.0, 1.35, 1.02, 14.0),
    // First Avenue. The OG on his milk crate: seen it all from right there, and slow about it.
    ("og", "Steve", 88.0, 112.0, 0.9, 0.82, 30.0),
    // The Ave boys' big homie, at the vacant lot. Quick, low, and not playing.
    ("ave", "David", 104.0, 106.0, 0.95, 1.18, 20.0),
    // Riversight. Savory's host: bright, polite, and already looking at your hoodie.
    ("host", "Brittany", 205.0, 98.0, 1.25, 1.08, 3.0),
    // Savory's DJ, in the corner: easy, low, talks like he's still mixing.
    ("dj", "David", 98.0, 108.0, 1.1, 0.92, 12.0),
    // Behind Green to Go's counter: slow, friendly, very sure about terpenes.
    ("budtender", "Taylor", 128.0, 103.0, 1.3, 0.86, 16.0),
    // Galway's bartender: twenty years of last call.
    ("bartender", "Steve", 120.0, 108.0, 0.9, 1.05, 18.0),
    // The old man on the same stool at Galway's every night.
    ("regular", "Gary", 92.0, 110.0, 1.05, 0.84, 34.0),
    // Galway's cook, out the side door on his smoke break.
    ("cook", "David", 116.0, 104.0, 1.2, 1.1, 24.0),
    // Your father, the president of Hammer: even, clipped, and somewhere else in his head.
    ("dad", "Steve", 102.0, 106.0, 0.55, 1.06, 4.0),
    // Paige's dad: sold insurance for twenty years, means every word, a little too loud.
    ("paige_dad", "Gary", 112.0, 108.0, 1.45, 1.02, 10.0),
    // Paige's mom: bright, quick, and already cutting up your food.
    ("paige_mom", "Brittany", 214.0, 97.0, 1.5, 1.12, 3.0),
];

pub fn ids() -> impl Iterator<Item = &'static str> {
    GROWNUPS.iter().map(|g| g.0)
}

/// Say `text` as one of them, or None if there's nobody by that name. Their pitch is a little
/// different every time.
pub fn say(who: &str, text: &str, rng: &mut Rng) -> Option<Vec<f32>> {
    let &(_, name, pitch, head_size, inflection, rate, roughness) = GROWNUPS.iter().find(|g| g.0 == who)?;
    let mut v = Voice::from(find_voice(name)?);
    v.pitch = pitch * rng.range(0.97, 1.03) as f64;
    v.head_size = head_size;
    v.inflection = inflection;
    v.rate = rate;
    v.roughness = roughness;
    let mut out = speak_text(text, &v, SR as u32);
    set_peak(&mut out, 0.9);
    trim(&mut out);
    Some(out)
}
