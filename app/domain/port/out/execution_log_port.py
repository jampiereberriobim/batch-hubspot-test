from abc import ABC, abstractmethod

from domain.model.aggregate.execution_log.execution_log import ExecutionLog

class ExecutionLogPort(ABC):
    @abstractmethod
    def save(self, execution_log: ExecutionLog) -> None:
        pass
