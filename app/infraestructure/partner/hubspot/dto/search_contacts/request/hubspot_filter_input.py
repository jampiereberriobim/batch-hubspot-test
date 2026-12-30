from dataclasses import dataclass

@dataclass
class HubspotFilterInput:
    propertyName: str
    operator: str
    values: list[str]

    def to_dict(self) -> dict:
        return {
            "propertyName": self.propertyName,
            "operator":     self.operator,
            "values":       self.values,
        }

