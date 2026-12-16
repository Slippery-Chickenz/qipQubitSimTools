use crate::default_name;
use crate::gates::{CheckGateName, Gate};
use crate::pulses::{Constant, Pulse};

/// Struct for a gate that performs a $\pi$ rotation around the +Y axis
pub struct PiY {
    /// Constant pulse corresponding to the rotation
    constant_pulse: Constant,
}

impl PiY {
    /// The gate consists of a single on resonance constant pulse with amplitude of 1 for 1 us
    // const PI_Y_PULSE: Constant = Constant::new(1., 0., -(std::f64::consts::PI) / 2., 1.);
    /// Get a box to a PiY gate
    pub fn new() -> Box<PiY> {
        return Box::new(PiY {
            constant_pulse: Constant::new(0., 0., 0., 0.),
        });
    }
    /// Get a raw PiY object
    pub fn new_raw() -> PiY {
        return PiY {
            constant_pulse: Constant::new(0., 0., 0., 0.),
        };
    }
}

// Default name is "PiY"
default_name!(PiY);

impl Gate for PiY {
    /// Amplitude from the single Pulse
    fn get_amplitude(&self, t: f64) -> f64 {
        return self.constant_pulse.get_amplitude(t);
    }
    /// Frequency from the single Pulse
    fn get_frequency(&self, t: f64) -> f64 {
        return self.constant_pulse.get_frequency(t);
    }
    /// Phase from the single Pulse
    fn get_phase(&self, t: f64) -> f64 {
        return self.constant_pulse.get_phase(t);
    }
    /// Duration of the single Pulse
    fn get_duration(&self) -> f64 {
        return self.constant_pulse.get_duration();
    }
    /// Set the duration of the constant pulse depending on the Rabi time
    fn set_rabi(&mut self, rabi: f64) -> () {
        self.constant_pulse = Constant::new(1., 0., -(std::f64::consts::PI) / 2., 1. / (2. * rabi));
    }
}
