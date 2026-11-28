class ScpiCommands:
    IDENTIFY = "*IDN?"
    RESET = "*RST"
    INITIATE = "INIT"
    WAIT = "*WAI"
    CLEAR_BUFFER = 'TRAC:CLE "defbuffer1"'

    @staticmethod
    def set_function_voltage_dc(channel: str) -> str:
        return f'SENS:FUNC "VOLT", (@{channel})'

    @staticmethod
    def create_scan(channels: list[str]) -> str:
        return f"ROUT:SCAN:CRE (@{','.join(channels)})"

    @staticmethod
    def read_scan_data(count: int, buffer_name: str = "defbuffer1") -> str:
        return f'TRAC:DATA? 1, {count}, "{buffer_name}", CHAN, READ'
