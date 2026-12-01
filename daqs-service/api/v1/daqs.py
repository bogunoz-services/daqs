from datetime import datetime
from typing import List

from fastapi import APIRouter, Depends, HTTPException

from api.deps import get_measurement_service
from api.errors.errors import StartMeasurementError, StopMeasurementError, GetHistoryError, GetMeasurementError, \
    DeviceStatusError, GetResourcesError
from api.schemas.get_resources_request import GetResourcesRequest
from api.schemas.start_measurement_request import StartMeasurementRequest
from api.schemas.start_mesurement_response import MeasurementResponse
from experiment.domain.models.experiment_configuration import ExperimentConfiguration
from experiment.domain.models.experiment_device_configuration import ExperimentDeviceConfiguration
from experiment.domain.models.experiment_measurement import ExperimentMeasurement
from experiment.domain.services.measurement_service import MeasurementService

router = APIRouter(prefix="/api/v1/daqs", tags=["device"])

@router.post("/start-measurement", response_model=MeasurementResponse)
def start_measurement(
    payload: StartMeasurementRequest,
    measurement_service: MeasurementService = Depends(get_measurement_service),
):
    experiment_configuration = ExperimentConfiguration(
        calibration_coefficient=payload.calibration_coefficient,
        record_interval_seconds=payload.record_interval_seconds,
        poll_interval_seconds=payload.poll_interval_seconds,
        max_consecutive_errors=payload.max_consecutive_errors,
    )

    device_configuration = ExperimentDeviceConfiguration(
        device_hash=payload.device_hash,
        daq_resource_address=payload.daq_resource_address,
        thermo_resource_address=payload.thermo_resource_address,
        voltage_slot=payload.voltage_slot,
        voltage_channel=payload.voltage_channel,
    )

    try:
        # Tworzy nowy orkiestrator oraz zatrzymuje poprzedni eksperyment, jeśli jest w trakcie
        measurement_service.create_new_experiment(
            experiment_configuration=experiment_configuration,
            device_configuration=device_configuration,
        )

        # Rozpoczyna nowy eksperyment
        measurement_service.start_measurement()

        return MeasurementResponse(
            time=datetime.now(),
            status=True,
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(StartMeasurementError(e)))


@router.post("/stop-measurement", response_model=MeasurementResponse)
def stop_measurement(
    measurement_service: MeasurementService = Depends(get_measurement_service),
):
    try:
        measurement_service.stop_measurement()
        return MeasurementResponse(
            time=datetime.now(),
            status=True,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(StopMeasurementError(e)))


@router.get("/measurement", response_model=ExperimentMeasurement)
def get_measurements(
    measurement_service: MeasurementService = Depends(get_measurement_service),
):
    try:
        measurement = measurement_service.get_measurement()
        return measurement
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(GetMeasurementError(e)))


@router.get("/measurement-history", response_model=List[ExperimentMeasurement])
def get_measurement_history(
    measurement_service: MeasurementService = Depends(get_measurement_service),
):
    try:
        measurement_history = measurement_service.get_measurement_history()
        return measurement_history
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(GetHistoryError(e)))


@router.get("/device-status", response_model=bool)
def get_device_status(
    measurement_service: MeasurementService = Depends(get_measurement_service),
):
    try:
        device_status = measurement_service.get_device_status()
        return device_status
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(DeviceStatusError(e)))


@router.post("/resources", response_model=List[str])
def get_resources(
    payload: GetResourcesRequest,
    measurement_service: MeasurementService = Depends(get_measurement_service),
):
    try:
        device_configuration = ExperimentDeviceConfiguration(
            device_hash=payload.device_hash,
            daq_resource_address=payload.daq_resource_address,
            thermo_resource_address=payload.thermo_resource_address,
            voltage_slot=payload.voltage_slot,
            voltage_channel=payload.voltage_channel,
        )
        resources = measurement_service.list_resources(device_configuration=device_configuration)
        return resources
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(GetResourcesError(e)))