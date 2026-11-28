from dataclasses import dataclass


@dataclass(frozen=True)
class DeviceConfig:
    """Konfiguracja przychodząca z frontu."""
    daq_resource_address: str
    thermo_resource_address: str
    voltage_slot: str
    voltage_channel: str

    def __post_init__(self) -> None:
        if not self.daq_resource_address or not self.thermo_resource_address:
            raise ValueError("Both resource addresses are required")
        int(self.voltage_slot)
        int(self.voltage_channel)

    @property
    def voltage_address(self) -> str:
        return f"{int(self.voltage_slot)}{int(self.voltage_channel):02d}"