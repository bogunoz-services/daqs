from __future__ import annotations

from abc import ABC, abstractmethod

from device_connection.domain.models.device_config import DeviceConfig
from device_connection.domain.models.measurement import Measurement


class DeviceConnectionService(ABC):

    @abstractmethod
    def connect(self) -> None: ...

    @abstractmethod
    def disconnect(self) -> None: ...

    @abstractmethod
    def measure(self) -> Measurement: ...

    @abstractmethod
    def list_resources(self) -> list[str]: ...

    @abstractmethod
    def configure(self, config: DeviceConfig) -> None: ...

    @abstractmethod
    def set_calibration_coefficient(self, value: float) -> None: ...

    @abstractmethod
    def is_device_available(self, config: DeviceConfig) -> bool: ...

    def __enter__(self) -> DeviceConnectionService:
        self.connect()
        return self

    def __exit__(self, *exc) -> None:
        self.disconnect()