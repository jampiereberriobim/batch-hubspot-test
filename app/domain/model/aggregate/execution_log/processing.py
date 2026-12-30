from dataclasses import dataclass, field
from typing import List

from domain.model.aggregate.execution_log.failed_record import FailedRecord


@dataclass
class Processing:
    total_records: int
    records_created: int
    records_updated: int
    records_failed: int
    batches_sent: int
    failed_records: List[FailedRecord] = field(default_factory=list)
