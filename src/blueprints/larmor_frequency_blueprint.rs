use crate::experiment::SweepParameter;
use crate::simulation::{LarmorFrequency, NoiseDistribution};

use serde_json::{Map, Value};

#[derive(Debug)]
pub struct LarmorFrequencyBlueprint {
    base_value: f64,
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
}

impl LarmorFrequencyBlueprint {
    pub fn from_json(
        mut json_values: Map<String, Value>,
    ) -> (LarmorFrequencyBlueprint, Vec<SweepParameter>) {
        // Empty vector for the sweep parameters
        let mut swept_parameters: Vec<SweepParameter> = vec![];

        // Store the larmor and guess lamrmor
        let (base_value, sweep_parameter_option): (f64, Option<SweepParameter>) =
            SweepParameter::from_json(
                "base_value",
                serde_json::from_value(json_values.remove("base_value").unwrap()).unwrap(),
            );
        if let Some(sweep_parameter) = sweep_parameter_option {
            swept_parameters.push(sweep_parameter);
        }

        let pink_noise_power: f64;
        let pink_noise_exponent: f64;
        let pink_noise_distribution: NoiseDistribution;

        if json_values.contains_key("pink_noise") {
            let mut pink_noise_parameters: Map<String, Value> =
                serde_json::from_value(json_values.remove("pink_noise").unwrap()).unwrap();
            let power_sweep_parameter: (f64, Option<SweepParameter>) = SweepParameter::from_json(
                "pink_noise_power",
                serde_json::from_value(pink_noise_parameters.remove("power").unwrap()).unwrap(),
            );
            if let Some(sweep_parameter) = power_sweep_parameter.1 {
                swept_parameters.push(sweep_parameter);
            }
            pink_noise_power = power_sweep_parameter.0;

            let exponent_sweep_parameter: (f64, Option<SweepParameter>) = SweepParameter::from_json(
                "pink_noise_exponent",
                serde_json::from_value(
                    pink_noise_parameters.remove("exponent").unwrap(),
                )
                .unwrap(),
            );
            if let Some(sweep_parameter) = exponent_sweep_parameter.1 {
                swept_parameters.push(sweep_parameter);
            }
            pink_noise_exponent = exponent_sweep_parameter.0;

            pink_noise_distribution = match pink_noise_parameters
                .remove("distribution")
                .unwrap()
                .as_str()
                .unwrap()
            {
                "uniform" => NoiseDistribution::Uniform,
                "gaussian" => NoiseDistribution::Gaussian,
                _ => NoiseDistribution::Gaussian,
            }
        } else {
            pink_noise_power = 0.;
            pink_noise_exponent = 1.;
            pink_noise_distribution = NoiseDistribution::Uniform;
        }

        let white_noise_power: f64;
        let white_noise_distribution: NoiseDistribution;

        if json_values.contains_key("white_noise") {
            let mut white_noise_parameters: Map<String, Value> =
                serde_json::from_value(json_values.remove("white_noise").unwrap()).unwrap();
            let power_sweep_parameter: (f64, Option<SweepParameter>) = SweepParameter::from_json(
                "white_noise_power",
                serde_json::from_value(white_noise_parameters.remove("power").unwrap()).unwrap(),
            );
            if let Some(sweep_parameter) = power_sweep_parameter.1 {
                swept_parameters.push(sweep_parameter);
            }
            white_noise_power = power_sweep_parameter.0;

            white_noise_distribution = match white_noise_parameters
                .remove("distribution")
                .unwrap()
                .as_str()
                .unwrap()
            {
                "uniform" => NoiseDistribution::Uniform,
                "gaussian" => NoiseDistribution::Gaussian,
                _ => NoiseDistribution::Uniform,
            }
        } else {
            white_noise_power = 0.;
            white_noise_distribution = NoiseDistribution::Gaussian;
        }

        return (
            LarmorFrequencyBlueprint {
                base_value: base_value,
                // pink_noise_power: pink_noise_power,
                // _white_noise_power: white_noise_power,
                pink_noise_power: pink_noise_power,
                pink_noise_exponent: pink_noise_exponent,
                pink_noise_distribution: pink_noise_distribution,
                white_noise_power: white_noise_power,
                white_noise_distribution: white_noise_distribution,
            },
            swept_parameters,
        );
    }
    pub fn get_larmor_frequency(&self) -> LarmorFrequency {
        return LarmorFrequency::new(
            self.base_value,
            self.pink_noise_power,
            self.pink_noise_exponent,
            self.pink_noise_distribution.clone(),
            self.white_noise_power,
            self.white_noise_distribution.clone(),
        );
    }
    /// Update the parameters for this blueprint
    pub fn update_parameters(
        &mut self,
        sweep_parameter: &SweepParameter,
        path_index: usize,
        value_index: usize,
    ) -> () {
        // Match the path to be updated and update it
        match sweep_parameter.get_path(path_index).as_str() {
            "base_value" => self.base_value = sweep_parameter.get_value(value_index),
            "pink_noise_power" => self.pink_noise_power = sweep_parameter.get_value(value_index),
            "pink_noise_exponent" => self.pink_noise_exponent = sweep_parameter.get_value(value_index),
            "white_noise_power" => self.white_noise_power = sweep_parameter.get_value(value_index),
            _ => return,
        }
        return;
    }
}
