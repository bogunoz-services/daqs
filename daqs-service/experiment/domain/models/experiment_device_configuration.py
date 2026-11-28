from dataclasses import dataclass


@dataclass
class ExperimentDeviceConfiguration:
    device_hash: str
    daq_resource_address: str
    thermo_resource_address: str
    voltage_slot: str
    voltage_channel: str