from device_connection.infrastructure.daq6510.commands import ScpiCommands
from device_connection.domain.erros.comand import ChannelReadingsError
from device_connection.domain.ports.voltage_source import VoltageSource
from device_connection.infrastructure.daq6510.parser import parse_idn, parse_channel_readings
from device_connection.infrastructure.visa.connection import VisaConnection


class DAQ6510(VoltageSource):
    def __init__(self, connection: VisaConnection, channel: str):
        self._connection = connection
        self._channel = channel

    def connect(self) -> None:
        self._connection.open()
        try:
            self.identify()
            self._connection.write(ScpiCommands.set_function_voltage_dc(self._channel))
            self._connection.write(ScpiCommands.create_scan([self._channel]))
        except Exception:
            self.disconnect()
            raise

    def disconnect(self) -> None:
        self._connection.close()

    def identify(self) -> dict[str, str]:
        return parse_idn(self._connection.query(ScpiCommands.IDENTIFY))

    def read_voltage(self) -> float:
        self._connection.write(ScpiCommands.CLEAR_BUFFER)
        self._connection.write(ScpiCommands.INITIATE)
        self._connection.write(ScpiCommands.WAIT)
        raw = self._connection.query(ScpiCommands.read_scan_data(1))
        readings = parse_channel_readings(raw)
        if self._channel not in readings:
            raise ChannelReadingsError(f"No channel {self._channel} in: {raw!r}")
        return readings[self._channel]