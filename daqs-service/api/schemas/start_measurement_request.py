
from pydantic import BaseModel
class StartMeasurementRequest(BaseModel):

    # Device Configuration
    device_hash: str
    daq_resource_address: str
    thermo_resource_address: str
    voltage_slot: str
    voltage_channel: str

    # Device Connection
    calibration_coefficient: float | None = None

    # Experiment loop
    record_interval_seconds: float
    poll_interval_seconds: float
    max_consecutive_errors: int

