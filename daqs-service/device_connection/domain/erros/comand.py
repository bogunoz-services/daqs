from device_connection.domain.erros.instrument import InstrumentError


class CommandError(InstrumentError):
    """Przyrząd odpowiedział, ale niepoprawnie."""


class IdnFormatResponseError(CommandError):
    pass


class ChannelReadingsError(CommandError):
    pass


class ThermoFrameError(CommandError):
    pass
