from pydantic import BaseModel
class DeviceRequest(BaseModel):
    hash: str | None
    name: str
    logo: str
    resource_address: str
    voltage_slot: str
    voltage_channel: str
    port: str