from dataclasses import dataclass


@dataclass
class ExperimentConfiguration:
    # Device Connection
    calibration_coefficient: float | None = None

    # Experiment loop
    record_interval_seconds: float = 10.0,
    poll_interval_seconds: float = 1.0,
    max_consecutive_errors: int = 5,