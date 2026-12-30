from dataclasses import dataclass
from typing import List

from domain.model.aggregate.deletion_candidate.deletion_candidate_record import DeletionCandidateRecord
from domain.model.aggregate.golden_report.source import Source


@dataclass
class DeletionCandidateContent:
    pipeline_name: str
    source: Source
    records: List[DeletionCandidateRecord]
