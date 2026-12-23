#!/usr/bin/env -S uv run --script
# # /// script
# requires-python = ">=3.15"
# dependencies = [
#     "pydantic>=2.14.4",
# ]
# ///
from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated, Literal, TypedDict

from pydantic import BaseModel, Field


class ExperimentSettings(BaseModel):
    num_threads: int | None = Field(
        None, description="Number of threads to use for for an experiment"
    )


class SweepMap(BaseModel):
    id: int | None = Field(
        None,
        description="An identifier to keep this sweep in sync with other sweeps with the same ID (currently unimplemented)",
    )


class DistributionMap(BaseModel):
    type: Literal["uniform"] = Field(
        ..., description="The type of distribution to sample from."
    )
    min: float = Field(..., description="The minimum value that the distribution have.")
    max: float = Field(..., description="The maximum value that the distribution have.")
    num_samples: int = Field(
        ..., description="The number of samples to draw from the distribution"
    )


class Distribution(SweepMap):
    distribution: DistributionMap


class LinSpace(SweepMap):
    linspace: list[float] = Field(
        ...,
        description=(
            "Sweep over evenly spaced numbers from the specified interval. "
            "Format is [start, stop, n_samples]."
        ),
        max_length=3,
        min_length=3,
    )


class LogSpace(SweepMap):
    logspace: list[float] = Field(
        ...,
        description=(
            "Sweep over logarithmically spaced numbers (base 10). "
            "Values are in the range 10^start to 10^stop. "
            "Format is [start, stop, n_samples]."
        ),
        max_length=3,
        min_length=3,
    )


class GeomSpace(SweepMap):
    geomspace: list[float] = Field(
        ...,
        description=(
            "Sweep over numbers that are evenly spaced on a log scale (base 10). "
            "Values are in the range start to stop. "
            "Format is [start, stop, n_samples]."
        ),
        max_length=3,
        min_length=3,
    )


class Values(SweepMap):
    values: list[float] = Field(
        ...,
        description="Sweep over an arbitrary list of numbers.",
    )


type SweepParameter = list[float] | Distribution | LinSpace | LogSpace | GeomSpace


type Parameter = float | SweepParameter

type GateType = Literal[
    "Idle",
    "Constant",
    "PiO2X",
    "PiX",
    "PiO2Y",
    "PiY",
    "PiNY",
    "ATMGate",
    "CPMG",
    "GaussianGate",
]


class Gate(BaseModel):
    name: str | None = Field(None, description="Label for the gate.")
    type: GateType = Field(..., description="One of the enumerated gate types.")


class IdleGateParameters(BaseModel):
    duration: Parameter = Field(examples=[1], description="Duration to idle for.")


class Idle(Gate):
    type: Literal["Idle"]
    parameters: IdleGateParameters


class ConstantGateParameters(BaseModel):
    amplitude: Parameter = Field(
        examples=[1], description="Amplitude to modulate the pulse to."
    )
    frequency: Parameter = Field(
        examples=[0], description="Frequency to modulate the pulse to."
    )
    phase: Parameter = Field(
        examples=[0], description="Phase to modulate the pulse to."
    )
    duration: Parameter = Field(examples=[1], description="Duration of the pulse.")


class Constant(Gate):
    type: Literal["Constant"]
    parameters: ConstantGateParameters


class ATMGateParameters(BaseModel):
    max_amplitude: Parameter = Field(
        ...,
        description="Maximum amplitude of the pulse which is constant over the middle section.",
    )
    max_frequency: Parameter = Field(
        ...,
        description="Maximum frequency offset which is ramped the 0 over the middle section.",
    )
    rise_gradient: Parameter = Field(
        ...,
        description=(
            "Gradient at the start of the rising edge. "
            "Value between (0,1) with 0 being almost flat and 1 being a linear line to the max amplitude."
        ),
    )
    fall_gradient: Parameter = Field(
        ...,
        description=(
            "Gradient at the end of the falling edge. "
            "Value between (0,1) with 0 being almost flat and 1 being a linear line to the max amplitude."
        ),
    )
    rise_time: Parameter = Field(
        ..., description="Duration of the rising edge of the pulse."
    )
    fall_time: Parameter = Field(
        ..., description="Duration of the falling edge of the pulse."
    )
    duration: Parameter = Field(..., description="Total duration of the pulse.")


class ATM(Gate):
    type: Literal["ATM"]
    parameters: ATMGateParameters


class CPMGGateParameters(BaseModel):
    wait_time: Parameter = Field(
        examples=[1],
        description=(
            "Total wait across the entire pulse sequence "
            "(Interpulse wait times are 2tau = wait_time / num_pi)."
        ),
    )
    num_pi: Parameter = Field(examples=[0], description="Number of PiY gates to play.")


class CPMG(Gate):
    type: Literal["CPMG"]
    parameters: CPMGGateParameters


class GaussianGateParameters(BaseModel):
    peak_amplitude: Parameter = Field(
        examples=[1],
        description="Peak amplitude of the Gaussian used to module the pulse amplitude.",
    )
    frequency: Parameter = Field(
        examples=[0], description="Frequency to modulate the pulse to."
    )
    phase: Parameter = Field(
        examples=[0], description="Phase to modulate the pulse to."
    )
    duration: Parameter = Field(
        examples=[1], description="Duration of the Gaussian pulse."
    )


class Gaussian(Gate):
    type: Literal["GaussianGate"] = Field(
        ...,
        description="Play a pulse with the amplitude modulated to the form of a Gaussian.",
    )
    parameters: GaussianGateParameters


class PiO2X(Gate):
    type: Literal["PiO2X"] = Field(
        ..., description="Perform a pi/2 rotation about the +X axis."
    )


class PiX(Gate):
    type: Literal["PiX"] = Field(
        ..., description="Perform a pi rotation about the +X axis."
    )


class PiO2Y(Gate):
    type: Literal["PiO2Y"] = Field(
        ..., description="Perform a pi/2 rotation about the +Y axis."
    )


class PiY(Gate):
    type: Literal["PiY"] = Field(
        ..., description="Perform a pi rotation about the +Y axis."
    )


class PiNY(Gate):
    type: Literal["PiNY"] = Field(
        ..., description="Perform a pi rotation about the -Y axis."
    )


type Gates = Annotated[
    Idle | Constant | ATM | CPMG | PiO2X | PiX | PiO2Y | PiY | PiNY | Gaussian,
    Field(discriminator="type"),
]


class SimulationSettings(BaseModel):
    step_size: float = Field(
        ..., description="The duration (in microseconds) of a single step."
    )
    num_samples: int = Field(..., description="The number of samples to draw per shot.")
    num_shots: int = Field(
        ...,
        description="The number of times to perform a simulation at each sweep value.",
    )
    method: Literal["RK", "RKVectorized", "PadeVectorized", "PadeState"] = Field(
        ...,
        description=(
            "The computational method to generate the time evolution matrix. "
            "RK stands for Runge-Kutta. "
            "(PadeState is likely the fastest as it is the only one which uses a state vector rather than a density matrix.)"
        ),
    )
    frame: Literal["Lab", "Rotating", "Pulse"] = Field(
        ...,
        description="The reference frame to use for the simulations.",
    )


InitStateItem = TypedDict("InitStateItem", {"real": float, "imag": float})


InitState = TypedDict("InitState", {"+z": InitStateItem, "-z": InitStateItem})


type State = (
    Literal["+x", "-x", "+y", "-y", "+z", "-z"] | dict[Literal["init_state"], InitState]
)


class Output(BaseModel):
    waveform: bool = Field(
        False,
        description=(
            "Toggle saving the waveform "
            "(Will only save 1 waveform, it will use the first combination of parameters)."
        ),
    )
    adiabaticity: bool | None = Field(
        None,
        description="Not fully implemented, use with caution",
    )
    bloch_coords: bool | None = Field(
        None,
        description="At each sample, save the x, y, and z position of the state in the Bloch sphere.",
    )
    duration: bool | None = Field(
        None,
        description="For every parameter combination, save the total circuit duration.",
    )
    eigenstate: bool | None = Field(
        None,
        description=(
            "At each sample, save the eigenstates and eigenergies "
            "(a.k.a corresponding eigenvalues) of the Hamiltonian."
        ),
    )
    hamiltonian: bool | None = Field(
        None,
        description="At each sample, save the Hamiltonian matrix (2x2 if not vectorized. 4x4 otherwise.).",
    )
    larmors: bool | None = Field(
        None,
        description=(
            "At every timestep, save the Larmor frequency. "
            "Please be aware that this will save a huge amount of data to disk!"
        ),
    )
    measurement: bool | State | None = Field(
        None, description="At each shot, save a simulated measurement of the qubit."
    )
    probability: bool | State | None = Field(
        None,
        description="At each sample, save the probability that the qubit is in the specified state.",
    )
    state: bool | None = Field(
        None,
        description=(
            "At each sample, save the state of the qubit in the z basis."
            "If not using PadeState method then a density matrix will be saved instead."
        ),
    )
    time: bool | None = Field(
        None,
        description="At each sample, save the timestamp relative to the start of the shot.",
    )


class Noise(BaseModel):
    power: Parameter = Field(
        ...,
        description="The range of offsets from the base value that the noise could take.",
    )
    distribution: Literal["uniform", "gaussian"] = Field(
        ..., description="The distribution to sample noise values from."
    )


class PinkNoise(BaseModel):
    exponent: Parameter = Field(
        ..., description="The exponent of the frequency. e.g. `1/f^{exponent}'"
    )


class WhiteNoise(BaseModel):
    pass


class Larmor(BaseModel):
    base_value: Parameter = Field(
        ...,
        description=(
            "The base Larmor value. "
            "If there is no noise then the Larmor value will always be this number."
        ),
    )
    pink_noise: PinkNoise = Field(..., description="1/f^{exponent} noise.")
    white_noise: WhiteNoise = Field(..., description="Simple white noise.")


class Qubit(BaseModel):
    larmor: Larmor
    guess_larmor: Parameter
    decoherence: Parameter
    init_state: State
    rabi: Parameter


class Circuit(BaseModel):
    gates: list[Gates] = Field(
        ..., description="A list of available gates that can be put in `order`."
    )
    filename: str | None = Field(
        None,
        description="A file that contains additional gate definitions.",
    )
    guess_rabi: Parameter
    order: list[str] = Field(
        ...,
        description="The order in which to use a gate. Use the `name` of the gate (If no name is specified then use 'type').",
    )


class InputOptions(BaseModel):
    experiment_settings: ExperimentSettings | None = Field(None)
    simulation_settings: SimulationSettings
    output: Output
    circuit: Circuit
    qubits: list[Qubit]


if __name__ == "__main__":
    input_options_schema = InputOptions.model_json_schema()
    with open(Path(__file__).parent / "input_options.schema.json", "w") as handle:
        handle.write(json.dumps(input_options_schema, indent=4))
        handle.write("\n")
