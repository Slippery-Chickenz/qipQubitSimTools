use crate::pulses::Pulse;

/// Struct to hold a pulse which has gaussian profile
pub struct GaussianPulse {
    /// Peak amplitude
    peak_amplitude: f64,
    /// Constant frequency
    frequency: f64,
    /// Constant phase
    phase: f64,
    /// Duration (-3$\sigma$ -> +3$\sigma$)
    duration: f64,
}

impl Pulse for GaussianPulse {
    /// Get the amplitude of the gaussian pulse
    fn get_amplitude(&self, t: f64) -> f64 {
        return self.peak_amplitude * ( -4.5 * ( t - (self.duration / 2.)).powi(2)  / ((self.duration / 2.).powi(2)) ).exp();
    }
    /// Get the frequency of the gaussian pulse
    fn get_frequency(&self, _t: f64) -> f64 {
        return self.frequency;
    }
    /// Get the phase of the gaussian pulse
    fn get_phase(&self, _t: f64) -> f64 {
        return self.phase;
    }
    /// Get the duration of the gaussian pulse
    fn get_duration(&self) -> f64 {
        return self.duration;
    }
}

impl GaussianPulse {
    /// Get a gaussian pulse object given a peak_amplitude, frequency, phase, and duration
    pub const fn new(peak_amplitude: f64, frequency: f64, phase: f64, duration: f64) -> GaussianPulse {
        return GaussianPulse {
            peak_amplitude: peak_amplitude,
            frequency: frequency,
            phase: phase,
            duration: duration,
        };
    }
}
