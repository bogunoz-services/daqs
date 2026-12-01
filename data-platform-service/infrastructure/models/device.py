from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Boolean, true

from infrastructure.models.base import Base


class DeviceORM(Base):
    __tablename__ = 'devices'

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    logo: Mapped[str]
    resource_address: Mapped[str]
    voltage_slot: Mapped[str]
    voltage_channel: Mapped[str]
    port: Mapped[str]
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default=true(), nullable=False)

    measurements: Mapped[list["MeasurementORM"]] = relationship(back_populates="device")