from abc import ABC, abstractmethod

from domain.model.aggregate.deletion_log.deletion_log import DeletionLog


class DeletionLogPort(ABC):
    @abstractmethod
    def save(self, deletion_log: DeletionLog) -> None:
        pass
