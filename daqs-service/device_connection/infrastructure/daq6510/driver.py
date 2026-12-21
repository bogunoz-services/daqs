import logging
import time

from device_connection.domain.erros.comand import ChannelReadingsError
from device_connection.domain.ports.voltage_source import VoltageSource
from device_connection.infrastructure.daq6510.commands import ScpiCommands
from device_connection.infrastructure.daq6510.parser import parse_idn, parse_channel_readings
from device_connection.infrastructure.visa.connection import VisaConnection

logger = logging.getLogger(__name__)

# Próba połączenia z odłączonym przyrządem może trwać kilka sekund i wstrzymuje też odczyt termopar,
# więc nie ponawiamy jej w każdym cyklu
RECONNECT_INTERVAL_SECONDS = 10.0


# Zastępuje DAQ6510, gdy nie jest podłączony i oba adresy wskazują urządzenie termopar
class MissingDAQ6510(VoltageSource):
    is_connected = False

    def connect(self) -> bool:
        return False

    def disconnect(self) -> None:
        pass

    def read_voltage(self) -> float:
        return 0.0


class DAQ6510(VoltageSource):
    def __init__(self, connection: VisaConnection, channel: str):
        self._connection = connection
        self._channel = channel
        self._connected = False
        self._next_attempt = 0.0
        self._failing = False  # żeby nie logować tego samego błędu w każdym cyklu

    @property
    def is_connected(self) -> bool:
        return self._connected

    def connect(self) -> bool:
        try:
            self._open()
            return True
        except Exception:
            self._handle_error("Nie można połączyć z DAQ6510")
            return False

    def disconnect(self) -> None:
        self._connected = False
        try:
            self._connection.close()
        except Exception:
            logger.warning("Błąd przy zamykaniu połączenia z DAQ6510", exc_info=True)

    def identify(self) -> dict[str, str]:
        return parse_idn(self._connection.query(ScpiCommands.IDENTIFY))

    def read_voltage(self) -> float:
        # Zwraca napięcie albo 0.0, gdy przyrząd lub kanał jest niedostępny.
        if not self._connected and time.monotonic() < self._next_attempt:
            return 0.0

        try:
            if not self._connected:
                self._open()  # próba ponownego połączenia
            self._connection.write(ScpiCommands.CLEAR_BUFFER)
            self._connection.write(ScpiCommands.INITIATE)
            self._connection.write(ScpiCommands.WAIT)
            raw = self._connection.query(ScpiCommands.read_scan_data(1))
            readings = parse_channel_readings(raw)
            if self._channel not in readings:
                raise ChannelReadingsError(f"No channel {self._channel} in: {raw!r}")
            value = readings[self._channel]
        except Exception:
            self._handle_error("Błąd odczytu z DAQ6510")
            return 0.0

        if self._failing:
            logger.info("DAQ6510: odczyt przywrócony")
            self._failing = False
        return value

    def _open(self) -> None:
        self._connection.open()
        self.identify()
        self._connection.write(ScpiCommands.set_function_voltage_dc(self._channel))
        self._connection.write(ScpiCommands.create_scan([self._channel]))
        self._connected = True

    def _handle_error(self, message: str) -> None:
        # wywoływać tylko z bloku except
        if not self._failing:
            logger.exception("%s (kanał %s)", message, self._channel)
            self._failing = True
        self.disconnect()  # kolejna próba otworzy sesję od nowa
        self._next_attempt = time.monotonic() + RECONNECT_INTERVAL_SECONDS