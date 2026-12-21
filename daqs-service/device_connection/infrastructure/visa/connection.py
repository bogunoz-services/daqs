import threading

import pyvisa
from pyvisa.constants import StatusCode, BufferOperation

from device_connection.domain.erros.instrument import InstrumentError, InstrumentTimeoutError, \
    InstrumentDisconnectedError, InstrumentNotFoundError, InstrumentWriteError


def _translate(error: Exception) -> InstrumentError:
    code = getattr(error, "error_code", None)
    if code == StatusCode.error_timeout:
        return InstrumentTimeoutError(str(error))
    if code == StatusCode.error_connection_lost:
        return InstrumentDisconnectedError(str(error))
    if code == StatusCode.error_resource_not_found:
        return InstrumentNotFoundError(str(error))
    if isinstance(error, OSError):
        return InstrumentDisconnectedError(str(error))
    return InstrumentError(str(error))


class VisaConnection:
    def __init__(
        self,
        resource_manager: pyvisa.ResourceManager,
        resource_address: str,
        *,
        timeout_ms: int = 5000,
        baud_rate: int | None = None,
    ):
        self._resource_manager = resource_manager
        self._resource_address = resource_address
        self._timeout_ms = timeout_ms
        self._baud_rate = baud_rate
        self._instrument = None
        self._lock = threading.Lock()

    def open(self) -> None:
        with self._lock:
            if self._instrument is not None:
                return
            instrument = None
            try:
                instrument = self._resource_manager.open_resource(
                    self._resource_address, open_timeout=2500)
                instrument.read_termination = "\n"
                instrument.write_termination = "\n"
                instrument.timeout = self._timeout_ms

                # baud_rate istnieje tylko dla połączeń szeregowych (ASRL)
                if self._baud_rate and self._resource_address.upper().startswith("ASRL"):
                    instrument.baud_rate = self._baud_rate
            except Exception as e:
                if instrument is not None:
                    instrument.close()
                raise InstrumentNotFoundError(
                    f"Cannot open {self._resource_address}: {e}") from e
            self._instrument = instrument

    def close(self) -> None:
        with self._lock:
            instrument, self._instrument = self._instrument, None
            if instrument is None:
                return
            try:
                instrument.close()
            except (pyvisa.errors.Error, OSError):
                pass  # urządzenie mogło już zniknąć

    def read(self) -> str:
        return self._io(lambda i: i.read())

    def query(self, command: str) -> str:
        return self._io(lambda i: i.query(command))

    def write(self, command: str) -> None:
        try:
            self._io(lambda i: i.write(command))
        except InstrumentDisconnectedError:
            raise
        except InstrumentError as e:
            raise InstrumentWriteError(str(e)) from e

    def discard_input(self) -> None:
        self._io(lambda i: i.flush(BufferOperation.discard_read_buffer))

    # Liczba bajtów czekających w buforze; tylko dla połączeń szeregowych (ASRL)
    def bytes_waiting(self) -> int:
        return self._io(lambda i: i.bytes_in_buffer)

    def _io(self, operation):
        with self._lock:
            if self._instrument is None:
                raise InstrumentDisconnectedError("Connection is not open")
            try:
                return operation(self._instrument)
            except (pyvisa.errors.Error, OSError, UnicodeDecodeError) as e:
                raise _translate(e) from e
