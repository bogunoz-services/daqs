from abc import ABC, abstractmethod
from typing import List

from experiment.domain.models.experiment_configuration import ExperimentConfiguration
from experiment.domain.models.experiment_device_configuration import ExperimentDeviceConfiguration
from experiment.domain.models.experiment_measurement import ExperimentMeasurement


class MeasurementService(ABC):
    @abstractmethod
    def create_new_experiment(
            self,
            experiment_configuration: ExperimentConfiguration,
            device_configuration: ExperimentDeviceConfiguration
    ) -> None: ...
    @abstractmethod
    def start_measurement(self) -> None: ...
    @abstractmethod
    def stop_measurement(self) -> None: ...
    @abstractmethod
    def get_measurement(self) -> ExperimentMeasurement | None: ...
    @abstractmethod
    def get_measurement_history(self) -> List[ExperimentMeasurement]: ...
    @abstractmethod
    def get_device_status(self) -> bool: ...

    @abstractmethod
    def list_resources(self, device_configuration: ExperimentDeviceConfiguration) -> list[str]: ...


