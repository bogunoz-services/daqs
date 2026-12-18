import os

import pyvisa

from api.auth import token_store

from functools import lru_cache
from device_connection.domain.services.device_connection_service import DeviceConnectionService
from device_connection.infrastructure.services.daqs_connection_service import DAQSConnectionService
from experiment.domain.ports.measurement_sink import MeasurementSink
from experiment.domain.services.measurement_service import MeasurementService
from experiment.infrastructure.persistence.http_measurement_sink import HttpMeasurementSink
from experiment.infrastructure.services.experiment_service import ExperimentService


def get_measurement_sink() -> MeasurementSink:
    return HttpMeasurementSink(
        base_url=os.environ["MEASUREMENT_SERVICE_URL"],
        token_provider=token_store.get,
    )


def get_device_connection() -> DeviceConnectionService:
    return DAQSConnectionService(
        resource_manager=pyvisa.ResourceManager("@py")
    )


@lru_cache(maxsize=1)
def get_measurement_service() -> MeasurementService:
    return ExperimentService(
        device_connection=get_device_connection(),
        measurement_sink=get_measurement_sink(),
    )

