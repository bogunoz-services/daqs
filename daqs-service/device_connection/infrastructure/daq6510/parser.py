from device_connection.domain.erros.comand import IdnFormatResponseError, ChannelReadingsError


def parse_idn(raw: str) -> dict[str, str]:
    parts = [p.strip() for p in raw.strip().split(",")]
    if len(parts) != 4:
        raise IdnFormatResponseError(raw)
    keys = ("manufacturer", "model", "serial_number", "firmware_version")
    return dict(zip(keys, parts))


def parse_channel_readings(raw: str) -> dict[str, float]:
    parts = [p.strip() for p in raw.strip().split(",") if p.strip()]
    if not parts or len(parts) % 2 != 0:
        raise ChannelReadingsError(raw)
    try:
        return {parts[i]: float(parts[i + 1]) for i in range(0, len(parts), 2)}
    except ValueError as e:
        raise ChannelReadingsError(raw) from e