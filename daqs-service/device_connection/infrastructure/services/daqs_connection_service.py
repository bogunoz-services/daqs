from __future__ import annotations

import threading
from datetime import datetime, timezone

import pyvisa
from serial.tools import list_ports
from websockets import connect

from device_connection.domain.erros.instrument import InstrumentError
from device_connection.domain.models.device_config import DeviceConfig
from device_connection.domain.models.measurement import Measurement
from device_connection.domain.services.device_connection_service import DeviceConnectionService
from device_connection.infrastructure.daq6510.driver import DAQ6510, MissingDAQ6510
from device_connection.infrastructure.thermo.driver import ThermoDevice
from device_connection.infrastructure.visa.connection import VisaConnection
import logging

logger = logging.getLogger(__name__)


class DAQSConnectionService(DeviceConnectionService):

    def __init__(
            self,
            resource_manager: pyvisa.ResourceManager,
            thermo_baud_rate: int = 115200,
            thermo_command: str | None = None,
            calibration_coefficient: float = 53.62573,
    ):
        self._resource_manager = resource_manager
        self._thermo_baud_rate = thermo_baud_rate
        self._thermo_command = thermo_command
        self._coefficient = calibration_coefficient
        self._config: DeviceConfig | None = None
        self._daq: DAQ6510 | MissingDAQ6510 | None = None
        self._thermo: ThermoDevice | None = None
        self._connected = False
        self._lock = threading.RLock()

    def connect(self) -> None:
        with self._lock:
            if self._config is None:
                raise InstrumentError("Service is not configured")
            if self._connected:
                return
            # każdy przyrząd osobno: brak jednego nie blokuje drugiego
            for name, device in (("DAQ6510", self._daq), ("Thermo", self._thermo)):
                try:
                    device.connect()
                except Exception:
                    logger.exception("Connection can not be established with z %s", name)
            self._connected = True  # sesja pomiarowa działa, nawet bez przyrządów

    def disconnect(self) -> None:
        with self._lock:
            self._connected = False
            try:
                if self._thermo is not None:
                    self._thermo.disconnect()
            finally:
                if self._daq is not None:
                    self._daq.disconnect()

    def measure(self) -> Measurement:
        with self._lock:
            if not self._connected:
                raise InstrumentError("Devices are not connected")
            voltage = self._daq.read_voltage()
            frame = self._thermo.read_frame()
            coefficient = self._coefficient

        return Measurement(
            time=datetime.now(timezone.utc),
            voltage=voltage,
            temperature_s=frame.s.temperature(coefficient),
            temperature_e=frame.e.temperature(coefficient),
            temperature_n=frame.n.temperature(coefficient),
            temperature_w=frame.w.temperature(coefficient),
            frame=frame,
        )

    def set_calibration_coefficient(self, value: float) -> None:
        with self._lock:
            if not value is None:
                self._coefficient = float(value)

    def list_resources(self) -> list[str]:
        # przyrządy USBTMC (np. DAQ6510 po USB), wymaga pyusb i libusb
        usb = list(self._resource_manager.list_resources("USB?*::INSTR"))

        # tylko porty szeregowe z USB; Bluetooth, Sonos i debug-console nie mają vid
        serial_ports = [
            f"ASRL{port.device}::INSTR"
            for port in list_ports.comports()
            if port.vid is not None
        ]
        print(pyvisa.ResourceManager('@py').list_resources('USB?*'))

        return usb + serial_ports

    def configure(self, config: DeviceConfig) -> None:
        with self._lock:
            self.disconnect()
            self._config = config
            # ten sam adres: druga sesja na tym porcie zabierałaby linie termoparom
            if config.daq_resource_address == config.thermo_resource_address:
                self._daq = MissingDAQ6510()
            else:
                self._daq = self._create_daq(config.daq_resource_address, config.voltage_address)
            self._thermo = self._create_thermo(config.thermo_resource_address)

    def _create_daq(self, address: str, channel: str, timeout_ms: int = 5000) -> DAQ6510:
        return DAQ6510(
            VisaConnection(self._resource_manager, address, timeout_ms=timeout_ms), channel)

    def _create_thermo(self, address: str, timeout_ms: int = 5000) -> ThermoDevice:
        connection = VisaConnection(
            self._resource_manager, address,
            timeout_ms=timeout_ms, baud_rate=self._thermo_baud_rate)
        return ThermoDevice(connection, self._thermo_command)

    def is_device_available(self, config: DeviceConfig) -> bool:
        with self._lock:
            # już połączone z tymi adresami: nie otwieramy drugiej sesji
            if (self._connected
                    and self._config.daq_resource_address == config.daq_resource_address
                    and self._config.thermo_resource_address == config.thermo_resource_address):
                return self._daq.is_connected or self._thermo.is_connected

            return all(
                self._can_open(address)
                for address in (config.daq_resource_address, config.thermo_resource_address)
            )

    def _can_open(self, address: str) -> bool:
        connection = VisaConnection(self._resource_manager, address)
        try:
            connection.open()
            return True
        except InstrumentError:
            return False
        finally:
            connection.close()

