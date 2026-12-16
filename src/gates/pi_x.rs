use crate::default_name;
use crate::gates::{CheckGateName, Gate};
use crate::pulses::{Constant, Pulse};

/// Struct for a gate that performs a $\pi/2$ rotation around the +x axis
pub struct PiX {
    /// Constant pulse corresponding to the rotation
    constant_pulse: Constant,
}

impl PiX {
    /// The gate consists of a single on resonance constant pulse with amplitude of 1 for 0.5 us
    // const PI_X_PULSE: Constant = Constant::new(1., 0., 0., 1.);
    /// Get a box to a PiO2X gate
    pub fn new() -> Box<PiX> {
        return Box::new(PiX {
            constant_pulse: Constant::new(0., 0., 0., 0.),
        });
    }
    /// Get a raw PiO2X object
    pub fn new_raw() -> PiX {
        return PiX {
            constant_pulse: Constant::new(0., 0., 0., 0.),
        };
    }
}

// Default name is "PiX"
default_name!(PiX);

impl Gate for PiX {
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
        self.constant_pulse = Constant::new(1., 0., 0., 1. / (2. * rabi));
    }
}
