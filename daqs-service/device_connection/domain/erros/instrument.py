class InstrumentError(Exception):
    """Bazowy wyjątek komunikacji z przyrządem."""


class InstrumentTimeoutError(InstrumentError):
    pass


class InstrumentDisconnectedError(InstrumentError):
    pass


class InstrumentNotFoundError(InstrumentError):
    pass


class InstrumentWriteError(InstrumentError):
    pass
