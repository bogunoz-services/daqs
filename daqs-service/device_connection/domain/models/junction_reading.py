from dataclasses import dataclass


@dataclass(frozen=True)
class JunctionReading:
    voltage: float
    reference_temperature: float

    def temperature(self, coefficient: float = 53.62573) -> float:
        return self.reference_temperature - self.voltage * coefficient