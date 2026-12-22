use crate::default_name;
use crate::gates::{CheckGateName, Gate};
use crate::pulses::{self, Pulse};

/// Struct for a gate which plays a gaussian pulse
pub struct GaussianGate {
    /// Gaussian Pulse to apply for some duration
    gaussian_pulse: pulses::GaussianPulse,
}

impl GaussianGate {
    /// Get a Box to a gaussian gate
    pub fn new(peak_amplitude: f64, frequency: f64, phase: f64, duration: f64) -> Box<GaussianGate> {
        return Box::new(GaussianGate {
            gaussian_pulse: pulses::GaussianPulse::new(peak_amplitude, frequency, phase, duration),
        });
    }
    /// Get a raw Gaussian gate object
    pub fn new_raw(peak_amplitude: f64, frequency: f64, phase: f64, duration: f64) -> GaussianGate {
        return GaussianGate {
            gaussian_pulse: pulses::GaussianPulse::new(peak_amplitude, frequency, phase, duration),
        };
    }
}

// Default name for the idle gate
default_name!(GaussianGate);

impl Gate for GaussianGate {
    /// Amplitude for gaussian
    fn get_amplitude(&self, t: f64) -> f64 {
        return self.gaussian_pulse.get_amplitude(t);
    }
    /// Frequency for gaussian
    fn get_frequency(&self, t: f64) -> f64 {
        return self.gaussian_pulse.get_frequency(t);
    }
    /// Phase for gaussian
    fn get_phase(&self, t: f64) -> f64 {
        return self.gaussian_pulse.get_phase(t);
    }
    /// Get the duration for the gaussian gate
    fn get_duration(&self) -> f64 {
        return self.gaussian_pulse.get_duration();
    }
    /// Does not depend on rabi frequency
    fn set_rabi(&mut self, _rabi: f64) -> () {
        return;
    }
}
