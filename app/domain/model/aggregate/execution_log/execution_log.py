from dataclasses import dataclass
from typing import Optional

from domain.exception.golden_report_validation_exception import GoldenReportValidationException
from domain.model.aggregate.golden_report.source import Source
from domain.model.aggregate.execution_log.processing import Processing


@dataclass
class ExecutionLog:
    execution_id: str
    pipeline_name: str
    processed_date: str
    started_at: str
    first_hubspot_request_at: Optional[str]
    completed_at: str
    duration_seconds: int
    status: str
    source: Source
    processing: Processing
    error: Optional[str]

    def __post_init__(self):
        if self.source is None:
            raise GoldenReportValidationException(["ExecutionLog requires a valid source"])
