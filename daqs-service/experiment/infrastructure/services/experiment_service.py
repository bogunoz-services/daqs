import threading
from typing import List

from device_connection.domain.services.device_connection_service import DeviceConnectionService
from experiment.domain.models.experiment_configuration import ExperimentConfiguration
from experiment.domain.models.experiment_device_configuration import ExperimentDeviceConfiguration
from experiment.domain.models.experiment_measurement import ExperimentMeasurement
from experiment.domain.ports.measurement_sink import MeasurementSink
from experiment.domain.ports.orchestrator import Orchestrator
from experiment.domain.services.measurement_service import MeasurementService
from experiment.infrastructure.measurements.experiment_orchestrator import ExperimentOrchestrator
from experiment.infrastructure.measurements.experiment_shared_data import ExperimentSharedData


class ExperimentService(MeasurementService):
    def __init__(
            self,
            measurement_sink: MeasurementSink,
            device_connection: DeviceConnectionService,
    ):
        self._measurement_sink = measurement_sink
        self._device_connection = device_connection

        self._orchestrator: Orchestrator | None = None

        self._lock = threading.Lock()

    def create_new_experiment(
            self,
            experiment_configuration: ExperimentConfiguration,
            device_configuration: ExperimentDeviceConfiguration
    ) -> None:
        if self._orchestrator is not None:
            self._orchestrator.stop()

        self._orchestrator = ExperimentOrchestrator(
            measurement_sink=self._measurement_sink,
            device_connection=self._device_connection,

            experiment_configuration=experiment_configuration,
            device=device_configuration,

            sheared_data=ExperimentSharedData(measurement=None, history=[])
        )

    def start_measurement(self) -> None:
        with self._lock:
            if self._orchestrator is not None and self._orchestrator.is_experiment_running():
                self._orchestrator.stop()
            self._orchestrator.start()

    def stop_measurement(self) -> None:
        with self._lock:
            if self._orchestrator is not None and self._orchestrator.is_experiment_running() is True:
                self._orchestrator.stop()
                self._orchestrator = None

    def get_measurement(self) -> ExperimentMeasurement | None:
        if self._orchestrator is not None:
            return self._orchestrator.get_measurement()

    def get_measurement_history(self) -> List[ExperimentMeasurement]:
        if self._orchestrator is not None:
            return self._orchestrator.get_measurement_history()
        return []

    def get_device_status(self) -> bool:
        if self._orchestrator is not None:
            return self._orchestrator.is_device_connected()
        return False

    def list_resources(self, device_configuration: ExperimentDeviceConfiguration) -> list[str]:
        if self._orchestrator is None:
            self._orchestrator = ExperimentOrchestrator(
            measurement_sink=self._measurement_sink,
            device_connection=self._device_connection,

            experiment_configuration=ExperimentConfiguration(),
            device=device_configuration,

            sheared_data=ExperimentSharedData(measurement=None, history=[])
        )
        return self._orchestrator.list_resources()