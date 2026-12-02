use crate::simulation::{Circuit, Hamiltonian, QubitArray};
use std::f64::consts::PI;

use ndarray::{Array2, arr2};
use num_complex::Complex64;

pub struct RotatingFrame {}

impl Hamiltonian for RotatingFrame {
    fn get_matrix(
        circuit: &mut Circuit,
        qubit_array: &QubitArray,
        time: f64,
        shot_index: usize,
        iteration_index: usize,
    ) -> Array2<Complex64> {
        let larmor_frequency: f64 = qubit_array.get_larmor_frequency(shot_index, iteration_index);
        let guess_frequency: f64 = qubit_array.get_guess_larmor();
        let rabi_frequency: f64 = qubit_array.get_rabi_frequency();
        let amplitude: f64 = circuit.get_amplitude(time);
        let integrated_frequency: f64 = circuit.get_integrated_frequency(time);
        let phase: f64 = circuit.get_phase(time);
        return arr2(&[
            [
                PI * Complex64::new(larmor_frequency - guess_frequency, 0.),
                rabi_frequency * amplitude
                // amplitude
                    * PI
                    // * 0.5
                    * Complex64::new(
                        (2. * PI * integrated_frequency + phase).cos(),
                        -(2. * PI * integrated_frequency + phase).sin(),
                    ),
            ],
            [
                rabi_frequency * amplitude
                // amplitude
                    * PI
                    // * 0.5
                    * Complex64::new(
                        (2. * PI * integrated_frequency + phase).cos(),
                        (2. * PI * integrated_frequency + phase).sin(),
                    ),
                PI * Complex64::new(guess_frequency - larmor_frequency, 0.),
            ],
        ]);
    }
}
