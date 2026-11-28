from dataclasses import dataclass
from datetime import datetime

from device_connection.domain.models.thermo_frame import ThermoFrame


@dataclass(frozen=True)
class Measurement:
    time: datetime
    voltage: float         # z DAQ6510
    temperature_s: float   # przeliczona
    temperature_e: float   # przeliczona
    temperature_n: float  # przeliczona
    temperature_w: float   # przeliczona
    frame: ThermoFrame     # komplet surowych danych z termopar