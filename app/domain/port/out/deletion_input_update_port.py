from abc import ABC, abstractmethod
from datetime import date


class DeletionInputUpdatePort(ABC):

    @abstractmethod
    def update_execution_date(self, fecha: date) -> None:
        pass
