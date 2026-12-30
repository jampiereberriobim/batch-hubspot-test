from abc import ABC, abstractmethod
from datetime import date
from typing import Iterator

from domain.model.aggregate.golden_report.golden_report_content import GoldenReportContent


class GoldenReportPort(ABC):
    @abstractmethod
    def read_in_chunks(self, fecha: date) -> Iterator[GoldenReportContent]:
        pass
