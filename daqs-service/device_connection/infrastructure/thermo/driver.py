import logging

from device_connection.domain.erros.comand import ThermoFrameError
from device_connection.domain.models.thermo_frame import ThermoFrame
from device_connection.domain.ports.thermo_source import ThermoSource
from device_connection.infrastructure.thermo.parser import parse_frame
from device_connection.infrastructure.visa.connection import VisaConnection

logger = logging.getLogger(__name__)


class _NullProbe:
    voltage = 0.0

    def temperature(self, coefficient: float) -> float:
        return 0.0


# Zastępcza ramka z samymi zerami, gdy nie ma danych z urządzenia.
class _NullFrame:
    s = e = n = w = _NullProbe()


class ThermoDevice(ThermoSource):

    def __init__(self, connection: VisaConnection, command: str | None = None,
                 attempts: int = 3):
        self._connection = connection
        self._command = command
        self._attempts = attempts
        self._connected = False
        self._failing = False

    @property
    def is_connected(self) -> bool:
        return self._connected

    def connect(self) -> bool:
        try:
            self._open()
            return True
        except Exception:
            self._log_once("Nie można połączyć z urządzeniem Thermo")
            self.disconnect()
            return False

    def disconnect(self) -> None:
        self._connected = False
        try:
            self._connection.close()
        except Exception:
            logger.warning("Błąd przy zamykaniu połączenia z Thermo", exc_info=True)

    def identify(self) -> str:
        return self._connection.query("*IDN?").strip()

    def read_frame(self) -> ThermoFrame:
        try:
            if not self._connected:
                self._open()  # próba ponownego połączenia
            frame = self._read_valid_frame()
        except ThermoFrameError:
            # port działa, ale dane są błędne: nie zamykamy sesji
            self._log_once("Błędna ramka z urządzenia Thermo")
            return _NullFrame()
        except Exception:
            self._log_once("Błąd komunikacji z urządzeniem Thermo")
            self.disconnect()
            return _NullFrame()

        if self._failing:
            logger.info("Thermo: odczyt przywrócony")
            self._failing = False
        return frame

    def _open(self) -> None:
        self._connection.open()
        self._connected = True

    def _read_valid_frame(self) -> ThermoFrame:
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

    def _log_once(self, message: str) -> None:
        # wywoływać tylko z bloku except
        if not self._failing:
            logger.exception(message)
            self._failing = True