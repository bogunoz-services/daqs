import threading
import time
from datetime import datetime, timezone

from device_connection.domain.models.device_config import DeviceConfig
from device_connection.domain.models.measurement import Measurement
from device_connection.domain.services.device_connection_service import DeviceConnectionService
from experiment.domain.methods.kalman import ScalarKalmanFilter
from experiment.domain.models.experiment_configuration import ExperimentConfiguration
from experiment.domain.models.experiment_device_configuration import ExperimentDeviceConfiguration
from experiment.domain.models.experiment_measurement import ExperimentMeasurement
from experiment.domain.models.sink_measurement_record import SinkMeasurementRecord
from experiment.domain.ports.measurement_sink import MeasurementSink
from experiment.domain.ports.orchestrator import Orchestrator
from experiment.infrastructure.measurements.experiment_shared_data import ExperimentSharedData
from experiment.infrastructure.measurements.stability_detector import StabilityDetector


class ExperimentOrchestrator(Orchestrator):
    def __init__(
        self,
        device: ExperimentDeviceConfiguration,
        measurement_sink: MeasurementSink,
        device_connection: DeviceConnectionService,
        sheared_data: ExperimentSharedData,

        experiment_configuration: ExperimentConfiguration,
    ):
        self._device = device
        self._measurement_sink = measurement_sink
        self._device_connection = device_connection
        self._sheared_data = sheared_data

        self._experiment_configuration = experiment_configuration

        self._e_stability_detector = StabilityDetector()
        self._w_stability_detector = StabilityDetector()

        self._voltage_filter = ScalarKalmanFilter(
            1e-5, # Wymaga kalibracji
            1e-2 # Wymaga kalibracji
        )

        self._stop_event = threading.Event()
        self._thread: threading.Thread | None = None

        self._consecutive_errors = 0
        self._last_record_timestamp: float | None = None

    # Rozpoczyna pobierania danych z urządzenia
    def start(self) -> None:
        self._stop_event.clear()
        self._consecutive_errors = 0

        config = DeviceConfig(
            daq_resource_address=self._device.daq_resource_address,
            thermo_resource_address=self._device.thermo_resource_address,
            voltage_slot=self._device.voltage_slot,
            voltage_channel=self._device.voltage_channel,
        )

        self._device_connection.configure(config)
        self._device_connection.connect()

        # Pozwala na nadpisane wskaźnika kalibracji - na przyszłość
        self._device_connection.set_calibration_coefficient(
            self._experiment_configuration.calibration_coefficient)

        # uruchamia cykliczne pobieranie danych z urządzeń
        self._thread = threading.Thread(target=self._run_loop, daemon=True)
        self._thread.start()

    # Kończy pobieranie danych. KONIECZNE PRZY ZMIANIE URZĄDZENIA !!!!
    def stop(self) -> None:
        self._stop_event.set()
        self._device_connection.disconnect()
        if self._thread is not None:
            self._thread.join()

    def get_measurement(self) -> ExperimentMeasurement:
        return self._sheared_data.get_measurement()

    def get_measurement_history(self) -> list[ExperimentMeasurement]:
        return self._sheared_data.get_history()

    # Metoda ta zwraca nam informacje czy oba urządzenia są podpięte i gotowe do pobierania danych
    def is_device_connected(self) -> bool:
        device_config = DeviceConfig(
            daq_resource_address=self._device.daq_resource_address,
            thermo_resource_address=self._device.thermo_resource_address,
            voltage_slot=self._device.voltage_slot,
            voltage_channel=self._device.voltage_channel,
        )
        return self._device_connection.is_device_available(device_config)

    def is_experiment_running(self) -> bool:
        return self._thread is not None and self._thread.is_alive()

    def list_resources(self) -> list[str]:
        return self._device_connection.list_resources()

    def _run_loop(self) -> bool:
        poll_interval = self._experiment_configuration.poll_interval_seconds
        next_poll = time.monotonic()

        while not self._stop_event.is_set():
            try:
                # Pobiera najnowszy pomiar
                measurement = self._device_connection.measure()

                if measurement.temperature_e != 0 and measurement.temperature_w != 0:
                    self._record(measurement)

                # Dodaje nowy record do StabilityDetector
                self._add_termopar_stability(measurement)

                experiment_measurement = ExperimentMeasurement(
                    time=datetime.now(timezone.utc),
                    voltage=measurement.voltage,

                    temperature_e=measurement.temperature_e,
                    ref_voltage_e=measurement.frame.e.voltage,
                    stability_e=self._e_stability_detector.is_stable(),

                    temperature_w=measurement.temperature_w,
                    ref_voltage_w=measurement.frame.e.voltage,
                    stability_w=self._w_stability_detector.is_stable(),
                )

                # Dodaje nowy pomiar do zasobu współdzielonego
                self._sheared_data.update(experiment_measurement)
                self._consecutive_errors = 0

            except:
                self._consecutive_errors += 1
                if self._consecutive_errors >= self._experiment_configuration.max_consecutive_errors:
                    self._stop_event.set()
                    return False

            # Stały rytm: czas samego odczytu nie wydłuża odstępu między próbkami.
            # wait zamiast sleep, żeby Stop nie czekał do końca odstępu
            next_poll = max(next_poll + poll_interval, time.monotonic())
            self._stop_event.wait(next_poll - time.monotonic())

        return True

    def _add_termopar_stability(self, measurement: Measurement) -> None:
        self._e_stability_detector.add_sample(measurement.temperature_e)
        self._w_stability_detector.add_sample(measurement.temperature_w)


    # Zapis do bazy danych co 10 rekordu
    def _record(self, sample: Measurement) -> None:
        now = time.monotonic()

        # Pół odstępu próbkowania zapasu: próbka po 9.99 s ma się zapisać, a nie czekać do 11. sekundy
        tolerance = self._experiment_configuration.poll_interval_seconds / 2
        if self._last_record_timestamp is not None and now - self._last_record_timestamp < self._experiment_configuration.record_interval_seconds - tolerance:
            return

        sink_record = SinkMeasurementRecord(
            device_hash=self._device.device_hash,
            time=datetime.now(timezone.utc),
            t1=sample.temperature_e,
            t2=sample.temperature_w,
            voltage=sample.voltage,
        )

        self._measurement_sink.write(sink_record)
        self._last_record_timestamp = now

