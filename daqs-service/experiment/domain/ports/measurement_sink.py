from typing import Protocol

from experiment.domain.models.sink_measurement_record import SinkMeasurementRecord


class MeasurementSink(Protocol):
    def write(self, record: SinkMeasurementRecord) -> None: ...
