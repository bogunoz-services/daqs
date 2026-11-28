from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class SinkMeasurementRecord:
    device_hash: str
    time: datetime
    t1: float
    t2: float
    voltage: float

