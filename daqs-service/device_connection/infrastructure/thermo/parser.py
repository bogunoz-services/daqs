from device_connection.domain.erros.comand import ThermoFrameError
from device_connection.domain.models.junction_reading import JunctionReading
from device_connection.domain.models.thermo_frame import ThermoFrame

FIELD_COUNT = 10

def parse_frame(raw: str) -> ThermoFrame:
    parts = raw.split()
    if len(parts) != FIELD_COUNT:
        raise ThermoFrameError(f"Expected {FIELD_COUNT} fields: {raw!r}")
    try:
        values = [float(p) for p in parts]
    except ValueError as e:
        raise ThermoFrameError(f"Not a number in: {raw!r}") from e

    timestamp, platform = values[:2]
    # kolejność par: s, e, n, w (napięcie, temperatura referencyjna)
    s, e, n, w = (JunctionReading(values[i], values[i + 1]) for i in range(2, 10, 2))
    return ThermoFrame(timestamp, platform, s, e, n, w)
