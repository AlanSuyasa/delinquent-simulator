//! What a device offers to whoever is driving it: its settings, its actions, its status and
//! its events, described in plain data. The soundbench and the game build their menus from
//! these, so a new device needs no screen written for it.

/// What kind of value a setting holds.
#[derive(Clone, Debug)]
pub enum ControlKind {
    /// A number. `step` is the small step (an arrow key), `big_step` the large one.
    Number { min: f64, max: f64, step: f64, big_step: f64, unit: &'static str, decimals: u8 },
    /// On or off. Read as 0 or 1.
    Toggle,
    /// One of a list, read as its index.
    Choice(Vec<String>),
}

/// One setting of a device.
#[derive(Clone, Debug)]
pub struct ControlInfo {
    /// Stable id, used to read and set it, such as "esp_ms".
    pub id: &'static str,
    /// Name to speak, such as "Echo spacing".
    pub name: &'static str,
    /// Which group it is listed under, such as "Pulse sequence".
    pub group: &'static str,
    pub kind: ControlKind,
}

/// Something a device can do when asked, such as "Start scan".
#[derive(Clone, Debug)]
pub struct ActionInfo {
    pub id: &'static str,
    pub name: &'static str,
    pub group: &'static str,
    /// If set, ask this question and only act on a yes, such as "Quench the magnet?".
    pub confirm: Option<&'static str>,
}

/// The console side of a device. Every method is called from the game or soundbench thread,
/// never the audio thread, and only touches the device's shared settings.
pub trait Panel: Send + Sync {
    /// Spoken name, such as "MRI scanner".
    fn name(&self) -> &str;
    /// A few sentences on what the machine is and why it sounds as it does.
    fn about(&self) -> &str;
    fn controls(&self) -> Vec<ControlInfo>;
    fn get(&self, id: &str) -> Option<f64>;
    /// Set a value. Values outside the range are clamped. Returns false for an unknown id.
    fn set(&self, id: &str, value: f64) -> bool;
    fn actions(&self) -> Vec<ActionInfo>;
    /// Do an action. Returns a sentence to speak about what happened.
    fn act(&self, id: &str) -> Option<String>;
    /// What the device is doing right now, as a sentence or two.
    fn status(&self) -> String;
    /// Things that have happened since the last call, oldest first, such as "Table at
    /// isocenter." Call it a few times a second.
    fn poll_events(&self) -> Vec<String>;
    /// The alarms sounding or waiting now, most urgent first, such as "High priority: SpO2
    /// low, 84". Devices without alarms leave this empty.
    fn alarms(&self) -> Vec<String> {
        Vec::new()
    }
}

/// Clamp and round a value to a control's range and steps. Choices and toggles become
/// whole numbers in range.
pub fn clamp_value(kind: &ControlKind, v: f64) -> f64 {
    match kind {
        ControlKind::Number { min, max, decimals, .. } => {
            let scale = 10f64.powi(*decimals as i32);
            ((v.clamp(*min, *max)) * scale).round() / scale
        }
        ControlKind::Toggle => {
            if v >= 0.5 {
                1.0
            } else {
                0.0
            }
        }
        ControlKind::Choice(items) => v.round().clamp(0.0, items.len().saturating_sub(1) as f64),
    }
}
