from abc import ABC, abstractmethod
from datetime import date


class InputUpdatePort(ABC):

    @abstractmethod
    def update_execution_date(self, fecha: date) -> None:
        pass
