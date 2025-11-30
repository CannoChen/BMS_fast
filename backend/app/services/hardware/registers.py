from dataclasses import dataclass
from typing import Dict


@dataclass(frozen=True)
class RegisterSpec:
    address: int
    scale: float
    function: int


DEFAULT_REGISTERS: Dict[str, RegisterSpec] = {
    "voltage": RegisterSpec(address=0, scale=0.001, function=3),
    "current": RegisterSpec(address=1, scale=0.001, function=3),
    "temperature": RegisterSpec(address=2, scale=0.1, function=3),
    "internal_resistance": RegisterSpec(address=3, scale=0.0001, function=3),
}

