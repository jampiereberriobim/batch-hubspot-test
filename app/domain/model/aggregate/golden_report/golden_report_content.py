from dataclasses import dataclass
from typing import List

from domain.model.aggregate.golden_report.contact_record import ContactRecord
from domain.model.aggregate.golden_report.source import Source


@dataclass
class GoldenReportContent:
    pipeline_name: str
    records: List[ContactRecord]
    source: Source
