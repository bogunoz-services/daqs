import threading
from typing import List
from dataclasses import dataclass, field

from device_connection.domain.models import measurement
from experiment.domain.models.experiment_measurement import ExperimentMeasurement

@dataclass
class ExperimentSharedData:
    measurement: ExperimentMeasurement | None
    history: List[ExperimentMeasurement]

    _lock: threading.Lock = field(default_factory=threading.Lock, repr=False)

    def update(self, measurement: ExperimentMeasurement) -> None:
        with self._lock:
            self.measurement = measurement
            self.history.append(measurement)

    def get_measurement(self) -> ExperimentMeasurement:
        with self._lock:
            print(measurement)
            return self.measurement

    def get_history(self) -> List[ExperimentMeasurement]:
        with self._lock:
            # Kopia, bo wątek pomiarowy dopisuje do listy w trakcie wysyłania odpowiedzi
            return list(self.history)
