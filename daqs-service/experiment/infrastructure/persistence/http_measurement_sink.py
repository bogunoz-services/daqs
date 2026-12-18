from typing import Callable

import httpx

from experiment.domain.models.sink_measurement_record import SinkMeasurementRecord
from experiment.domain.ports.measurement_sink import MeasurementSink


class HttpMeasurementSink(MeasurementSink):

    def __init__(self, base_url: str, token_provider: Callable[[], str | None]):
        self._token_provider = token_provider
        self._client = httpx.Client(
            base_url=base_url,
            timeout=5.0,
        )

    def write(self, record: SinkMeasurementRecord) -> None:
        payload = {
            "device_hash": record.device_hash,
            "time": record.time.isoformat(),
            "t1": record.t1,
            "t2": record.t2,
            "voltage": record.voltage,
        }

        try:
            response = self._client.post(
                "/api/v1/measurements/record-measurement",
                json=payload,
                headers=self._auth_headers(),
            )
            response.raise_for_status()

        except httpx.HTTPError as exc:
            raise RuntimeError(
                f"Measurement persistence failed: {exc}"
            ) from exc

    def _auth_headers(self) -> dict[str, str]:
        token = self._token_provider()
        return {"Authorization": f"Bearer {token}"} if token else {}

    def close(self) -> None:
        self._client.close()