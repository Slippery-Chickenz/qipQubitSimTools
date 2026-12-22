use std::mem;

use crate::simulation::{SimulationSettings, SimulationTimes};

use ndarray::{Array1, Array2};
use num_complex::Complex64;
use rand::{RngExt, rng};
use rand_distr::{StandardNormal, StandardUniform};
use rustfft::FftPlanner;

/// Noise distributions
#[derive(Debug, Clone)]
pub enum NoiseDistribution {
    Uniform,
    Gaussian,
}

/// Hold the larmor frequency for a single two level system and any noise or movement that it may
/// contain.
#[derive(Debug)]
pub struct LarmorFrequency {
    /// Base value that is constant for the entire simulation
    base_larmor: f64,
    /// Power of 1/f noise
    pink_noise_power: f64,
    /// Exponent of 1/f^alpha noise
    pink_noise_exponent: f64,
    /// Noise distribution to use to generate the pink noise
    pink_noise_distribution: NoiseDistribution,
    /// Power of white noise added to the base value
    white_noise_power: f64,
    /// Power of white noise added to the base value
    white_noise_distribution: NoiseDistribution,
    /// Larmor values at each iteration in the simulation
    larmor_values: Array2<f64>,
}

impl LarmorFrequency {
    pub fn new(
        base_larmor: f64,
        pink_noise_power: f64,
        pink_noise_exponent: f64,
        pink_noise_distribution: NoiseDistribution,
        white_noise_power: f64,
        white_noise_distribution: NoiseDistribution,
    ) -> LarmorFrequency {
        return LarmorFrequency {
            base_larmor: base_larmor,
            pink_noise_power: pink_noise_power,
            pink_noise_exponent: pink_noise_exponent,
            pink_noise_distribution: pink_noise_distribution,
            white_noise_power: white_noise_power,
            white_noise_distribution: white_noise_distribution,
            larmor_values: Array2::<f64>::zeros([0, 0]),
        };
    }
    pub fn get_larmor_frequency(&self, shot_num: usize, iteration_index: usize) -> f64 {
        return self.larmor_values[[shot_num, iteration_index]];
    }
    pub fn get_larmor_values(&self) -> &Array2<f64> {
        return &self.larmor_values;
    }
    pub fn take_larmor_values(&mut self) -> Array2<f64> {
        return mem::take(&mut self.larmor_values);
    }
    pub fn calculate_noise_values(
        &mut self,
        simulation_settings: &SimulationSettings,
        simulation_times: &SimulationTimes,
    ) -> () {
        let mut larmor_values: Array1<f64> = Array1::<f64>::from_elem(
            simulation_times.get_num_times() * simulation_settings.get_num_shots(),
            self.base_larmor,
        );
        if self.white_noise_power != 0. {
            larmor_values = self.calculate_white_noise_values(larmor_values);
        }
        if self.pink_noise_power != 0. {
            larmor_values =
                self.calculate_pink_noise_values(larmor_values, simulation_settings.get_dt());
        }
        self.larmor_values = larmor_values
            .into_shape_with_order([
                simulation_settings.get_num_shots(),
                simulation_times.get_num_times(),
            ])
            .unwrap();
        return;
    }
    fn calculate_white_noise_values(&self, mut larmor_values: Array1<f64>) -> Array1<f64> {
        let mut random_generator = rng();
        match self.white_noise_distribution {
            NoiseDistribution::Uniform => {
                for i in 0..larmor_values.len() {
                    let mut noise_offset: f64 = random_generator.sample(StandardUniform);
                    noise_offset *= self.white_noise_power;
                    larmor_values[i] += noise_offset;
                }
            }
            NoiseDistribution::Gaussian => {
                for i in 0..larmor_values.len() {
                    let mut noise_offset: f64 = random_generator.sample(StandardNormal);
                    noise_offset *= self.white_noise_power;
                    larmor_values[i] += noise_offset;
                }
            }
        }
        return larmor_values;
    }
    fn calculate_pink_noise_values(&self, mut larmor_values: Array1<f64>, dt: f64) -> Array1<f64> {
        let mut random_generator = rng();
        let mut planner: FftPlanner<f64> = FftPlanner::new();
        let mut pink_noise_values: Vec<Complex64> =
            vec![Complex64::new(0., 0.); larmor_values.len()];
        let mut fft_frequency_scalings: Vec<f64> = vec![0.; pink_noise_values.len()];
        match self.pink_noise_distribution {
            NoiseDistribution::Uniform => {
                for i in 0..pink_noise_values.len() {
                    pink_noise_values[i].re = random_generator.sample(StandardUniform);
                    if i != 0 {
                        fft_frequency_scalings[i] = ((fft_frequency_scalings.len() as f64 * dt)
                            / (i as f64))
                            .powf(self.pink_noise_exponent / 2.);
                    }
                }
            }
            NoiseDistribution::Gaussian => {
                for i in 0..pink_noise_values.len() {
                    pink_noise_values[i].re = random_generator.sample(StandardNormal);
                    if i != 0 {
                        fft_frequency_scalings[i] = ((fft_frequency_scalings.len() as f64 * dt)
                            / (i as f64))
                            .powf(self.pink_noise_exponent / 2.);
                    }
                }
            }
        }
        let fft = planner.plan_fft_forward(pink_noise_values.len());
        fft.process(&mut pink_noise_values);
        for i in 0..pink_noise_values.len() {
            pink_noise_values[i] *= fft_frequency_scalings[i];
        }
        let ifft = planner.plan_fft_inverse(pink_noise_values.len());
        ifft.process(&mut pink_noise_values);
        let maximum_pink_noise_value: f64 = pink_noise_values
            .iter()
            .max_by(|a, b| a.re.abs().total_cmp(&b.re.abs()))
            .unwrap()
            .re
            .abs();
        for i in 0..larmor_values.len() {
            larmor_values[i] +=
                (pink_noise_values[i].re * self.pink_noise_power) / maximum_pink_noise_value;
        }
        return larmor_values;
    }
}
