from dataclasses import dataclass, field
from typing import Optional, List

from domain.model.aggregate.golden_report.contact_upsert_result import ContactUpsertResult
from domain.model.aggregate.golden_report.contact_upsert_error import ContactUpsertError


@dataclass
class BatchSyncOutcome:
    status: str
    started_at: Optional[str]
    completed_at: Optional[str]
    num_errors: Optional[int]
    results: List[ContactUpsertResult] = field(default_factory=list)
    errors: List[ContactUpsertError] = field(default_factory=list)
