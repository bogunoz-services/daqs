
class ApiError(Exception):
    """Bazowy wyjątek komunikacji z api."""

class StartMeasurementError(ApiError):
    pass

class StopMeasurementError(ApiError):
    pass

class GetHistoryError(ApiError):
    pass

class GetMeasurementError(ApiError):
    pass

class DeviceStatusError(ApiError):
    pass

class GetResourcesError(ApiError):
    pass