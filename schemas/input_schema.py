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
    num_threads: int | None = Field(None, description="Number of threads to use for multi-threading.")


class SweepMap(BaseModel):
    id: int | None = Field(
        None,
        description="An identifier to keep this sweep in sync with other sweeps",
    )


class DistributionMap(BaseModel):
    type: Literal["uniform"] = Field(..., description="The type of distribution to sample from.")
    min: float = Field(..., description="The minimum value that the distribution have.")
    max: float = Field(..., description="The maximum value that the distribution have.")
    num_samples: int = Field(..., description="The number of samples to draw from the distribution")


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


class Idle(Gate):
    type: Literal["Idle"]
    parameters: dict[Literal["duration"], Parameter]


class Constant(Gate):
    type: Literal["Constant"]
    parameters: dict[
        Literal["amplitude", "frequency", "phase", "duration"],
        Parameter,
    ]


class ATM(Gate):
    type: Literal["ATM"]
    parameters: dict[
        Literal[
            "max_amplitude",
            "max_frequency",
            "rise_gradient",
            "fall_gradient",
            "rise_time",
            "fall_time",
            "duration",
        ],
        Parameter,
    ]


class CPMG(Gate):
    type: Literal["CPMG"]
    parameters: dict[Literal["tau", "num_pi"], Parameter]


class Gaussian(Gate):
    type: Literal["GaussianGate"]
    parameters: dict[
        Literal["peak_amplitude", "frequency", "phase", "duration"],
        Parameter,
    ]


class PiO2X(Gate):
    type: Literal["PiO2X"]


class PiX(Gate):
    type: Literal["PiX"]


class PiO2Y(Gate):
    type: Literal["PiO2Y"]


class PiY(Gate):
    type: Literal["PiY"]


class PiNY(Gate):
    type: Literal["PiNY"]


type Gates = Annotated[
    Idle | Constant | ATM | CPMG | PiO2X | PiX | PiO2Y | PiY | PiNY | Gaussian,
    Field(discriminator="type")
]


class SimulationSettings(BaseModel):
    step_size: float = Field(
        ...,
        description="The duration (in nanoseconds) of a single step."
    )
    num_samples: int = Field(
        ...,
        description="The number of samples to draw per shot."
    )
    num_shots: int = Field(
        ...,
        description="The number of times to perform a simulation at each sweep value."
    )
    method: Literal["RK", "RKVectorized", "PadeVectorized", "PadeState"] = Field(
        ...,
        description=(
            "The computational method to generate the time evolution matrix. "
            "RK stands for Runge-Kutta. (PadeState is likely the fastest)"
        )
    )
    frame: Literal["Lab", "Rotating", "Pulse"] = Field(
        ...,
        description="The reference frame to use for the simulations.",
    )


InitStateItem = TypedDict("InitStateItem", {"real": float, "imag": float})


InitState = TypedDict("InitState", {"+z": InitStateItem, "-z": InitStateItem})


type State = (
    Literal["+x", "-x", "+y", "-y", "+z", "-z"]
    | dict[Literal["init_state"], InitState]
)


class Output(BaseModel):
    waveform: bool = Field(
        False,
        description="Toggle saving the waveform.",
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
        description="For every parameter combination, save the total circuit duration."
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
        description="At each sample, save the Hamiltonian matrix (2x2).",
    )
    larmors: bool | None = Field(
        None,
        description=(
            "At every timestep, save the Larmor frequency. "
            "Please be aware that this will save a huge amount of data to disk!"
        ),
    )
    measurement: bool | State | None = Field(
        None,
        description="At each shot, save a simulated measurement of the qubit."
    )
    probability: bool | State | None = Field(
        None,
        description="At each sample, save the probability that the qubit is in the specified state."
    )
    state: bool | None = Field(
        None,
        description="At each sample, save the state of the qubit in the z basis",
    )
    time: bool | None = Field(
        None,
        description="At each sample, save the timestamp relative to the start of the shot."
    )


class Noise(BaseModel):
    power: Parameter = Field(
        ...,
        description="The range of offsets that the noise could take relative to the base value.",
    )
    distribution: Literal["uniform", "gaussian"] = Field(
        ...,
        description="The distribution to sample noise values from."
    )


class PinkNoise(BaseModel):
    exponent: Parameter = Field(
        ...,
        description="The exponent of the frequency. e.g. `1/f^{exponent}"
    )


class WhiteNoise(BaseModel):
    pass


class Larmor(BaseModel):
    base_value: Parameter = Field(
        ...,
        description=(
            "The base Larmor value. "
            "If there is no noise then the Larmor value will always be this number."
        )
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
        description="The order in which to use a gate. Use the `name` of the gate.",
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
