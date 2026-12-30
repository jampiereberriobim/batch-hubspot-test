from dataclasses import dataclass
from typing import Optional

from domain.exception.deletion_candidate_validation_exception import DeletionCandidateValidationException
from domain.model.aggregate.deletion_log.deletion_processing import DeletionProcessing
from domain.model.aggregate.golden_report.source import Source


@dataclass
class DeletionLog:
    execution_id:             str
    pipeline_name:            str
    processed_date:           str
    started_at:               str
    first_hubspot_request_at: Optional[str]
    completed_at:             str
    duration_seconds:         int
    status:                   str
    source:                   Source
    processing:               DeletionProcessing
    error:                    Optional[str]

    def __post_init__(self):
        if self.source is None:
            raise DeletionCandidateValidationException(["DeletionLog requires a valid source"])
        if self.processing is None:
            raise DeletionCandidateValidationException(["DeletionLog requires a valid processing"])
