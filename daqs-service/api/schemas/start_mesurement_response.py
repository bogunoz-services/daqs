from datetime import datetime

from pydantic import BaseModel


class MeasurementResponse(BaseModel):
    time: datetime
    status: bool
    exception: str | None = None
