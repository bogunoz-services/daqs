from dataclasses import dataclass

from device_connection.domain.models.junction_reading import JunctionReading


@dataclass(frozen=True)
class ThermoFrame:
    device_timestamp: float
    platform_temperature: float
    s: JunctionReading
    e: JunctionReading
    n: JunctionReading
    w: JunctionReading
