use std::env;

extern crate blas_src;
extern crate serde_json;

use qip_qst::experiment::Experiment;

fn main() {
    unsafe {
        env::set_var("RUST_BACKTRACE", "1");
    }

    let args: Vec<String> = env::args().collect();

    let output_file: String;
    if args.len() < 3 {
        output_file = args[1].to_owned() + &"_result";
    } else {
        output_file = args[2].clone();
    }
    let experiment_file: String = args[1].clone() + &".json";

    println!("Running experiment {experiment_file}");

    let mut test_experiment: Experiment = Experiment::from_json_file(&experiment_file).unwrap();
    test_experiment.run_experiment(&output_file).unwrap();

    println!("Saving to {output_file}");
}
