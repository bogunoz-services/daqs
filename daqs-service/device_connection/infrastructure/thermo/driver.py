from device_connection.domain.erros.comand import ThermoFrameError
from device_connection.domain.models.thermo_frame import ThermoFrame
from device_connection.domain.ports.thermo_source import ThermoSource
from device_connection.infrastructure.thermo.parser import parse_frame
from device_connection.infrastructure.visa.connection import VisaConnection


class ThermoDevice(ThermoSource):
    """
    command=None  -> urządzenie samo wysyła linie (strumień)
    command="..." -> urządzenie odpowiada na komendę
    """

    def __init__(self, connection: VisaConnection, command: str | None = None,
                 attempts: int = 3):
        self._connection = connection
        self._command = command
        self._attempts = attempts

    def connect(self) -> None:
        self._connection.open()

    def disconnect(self) -> None:
        self._connection.close()

    def identify(self) -> str:
        return self._connection.query("*IDN?").strip()

    def read_frame(self) -> ThermoFrame:
        last_error = None
        for _ in range(self._attempts):
            try:
                return parse_frame(self._read_line())
            except ThermoFrameError as e:
                last_error = e
        raise last_error

    def _read_line(self) -> str:
        self._connection.discard_input()
        if self._command is not None:
            return self._connection.query(self._command)
        self._connection.read()  # pierwsza linia po czyszczeniu może być urwana
        return self._connection.read()