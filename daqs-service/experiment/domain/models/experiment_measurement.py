from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class ExperimentMeasurement:
    time: datetime
    voltage: float  # z DAQ6510

    temperature_e: float  # przeliczona
    ref_voltage_e: float  # napięcie referencyjne
    stability_e: bool     # stabilność termopary

    temperature_w: float  # przeliczona
    ref_voltage_w: float  # napięcie referencyjne
    stability_w: bool     # stabilność termopary