#!/usr/bin/env -S uv run --script
# # /// script
# requires-python = ">=3.15"
# dependencies = [
#     "pydantic>=2.14.4",
# ]
# ///
from __future__ import annotations

import json
from typing import Literal, TypedDict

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
]


class Gate(BaseModel):
    # If the name is a gate type this is assumed
    name: GateType = Field(
        ...,
        description=(
            "Label for the gate. "
            "If this is not one of the enumerated gate types, you must provide `type`."
        ),
    )


class TypedGate(BaseModel):
    # If the type is provided the name doesn't matter
    name: str = Field(..., description="Label for the gate.")
    type: GateType = Field(..., description="One of the enumerated gate types.")


class Idle:
    parameters: dict[Literal["duration"], Parameter]

class IdleGate(Gate, Idle):
    name: Literal["Idle"]
    type: None = None

class IdleTypedGate(TypedGate, Idle):
    name: str
    type: Literal["Idle"]


class Constant:
    parameters: dict[
        Literal["amplitude", "frequency", "phase", "duration"],
        Parameter,
    ]

class ConstantGate(Gate, Constant):
    name: Literal["Constant"]
    type: None = None

class ConstantTypedGate(TypedGate, Constant):
    name: str
    type: Literal["Constant"]


class ATM:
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

class ATMGate(Gate, ATM):
    name: Literal["ATM"]
    type: None = None

class ATMTypedGate(TypedGate, ATM):
    name: str
    type: Literal["ATM"]


class CPMG:
    parameters: dict[Literal["tau", "num_pi"], Parameter]

class CPMGGate(Gate, CPMG):
    name: Literal["CPMG"]
    type: None = None

class CPMGTypedGate(TypedGate, CPMG):
    name: str
    type: Literal["CPMG"]


class PiO2XGate(Gate):
    name: Literal["PiO2X"]
    type: None = None

class PiO2XTypedGate(TypedGate):
    name: str
    type: Literal["PiO2X"]

class PiXGate(Gate):
    name: Literal["PiX"]
    type: None = None

class PiXTypedGate(TypedGate):
    name: str
    type: Literal["PiX"]

class PiO2YGate(Gate):
    name: Literal["PiO2Y"]
    type: None = None

class PiO2YTypedGate(TypedGate):
    name: str
    type: Literal["PiO2Y"]

class PiYGate(Gate):
    name: Literal["PiY"]
    type: None = None

class PiYTypedGate(TypedGate):
    name: str
    type: Literal["PiY"]

class PiNYGate(Gate):
    name: Literal["PiNY"]
    type: None = None

class PiNYTypedGate(TypedGate):
    name: str
    type: Literal["PiNY"]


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
    larmor: bool | None = Field(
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
    gates: list[
        IdleTypedGate
        | ConstantTypedGate
        | ATMTypedGate
        | CPMGTypedGate
        | PiO2XTypedGate
        | PiXTypedGate
        | PiO2YTypedGate
        | PiYTypedGate
        | PiNYTypedGate
        | IdleGate
        | ConstantGate
        | ATMGate
        | CPMGGate
        | PiO2XGate
        | PiXGate
        | PiO2YGate
        | PiYGate
        | PiNYGate
    ] = Field(..., description="A list of available gates that can be put in `order`.")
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
    with open("input_options.schema.json", "w") as handle:
        handle.write(json.dumps(input_options_schema, indent=4))
        handle.write("\n")
