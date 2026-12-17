use std::marker::PhantomData;

use crate::simulation::{
    Circuit, Hamiltonian, QubitArray, QubitStateResult, SimulationMethod, SimulationTimes,
};

use ndarray::{Array1, Array2};
use ndarray_linalg::expm;
use num_complex::Complex64;

#[derive(Debug)]
pub struct PadeStateMethod {}

impl SimulationMethod for PadeStateMethod {
    type QubitStateType = Array1<Complex64>;
    type ResultType = QubitStateResult;
    fn evolve_state<T: Hamiltonian>(
        circuit: &mut Circuit,
        qubit_array: &QubitArray,
        simulation_times: &SimulationTimes,
        mut qubit_state: Self::QubitStateType,
        _hamiltonian: PhantomData<T>,
        shot_num: usize,
        start_index: usize,
        end_index: usize,
    ) -> Self::QubitStateType {
        let dt: Complex64 = Complex64::new(0., -1. * simulation_times.get_dt());
        for t_index in start_index..end_index {
            let time: f64 = simulation_times.get_iteration_time(t_index);
            let hamiltonain: Array2<Complex64> =
                T::get_matrix(circuit, qubit_array, time, shot_num, t_index);
            let evolution_operator: Array2<Complex64> =
                expm(&(hamiltonain * dt)).0;
            qubit_state = evolution_operator.dot(&qubit_state);
        }
        return qubit_state;
    }
    fn get_num_times_per_step() -> usize {
        return 1;
    }
    fn get_state(array: &Array1<Complex64>) -> Array1<Complex64> {
        return array.clone();
    }
}
