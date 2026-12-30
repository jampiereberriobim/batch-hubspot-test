import logging
from datetime import date, datetime, timezone
from typing import List, Optional

from domain.model.aggregate.golden_report.batch_sync_outcome import BatchSyncOutcome
from domain.model.aggregate.execution_log.execution_log import ExecutionLog
from domain.model.aggregate.execution_log.failed_record import FailedRecord
from domain.model.aggregate.execution_log.processing import Processing
from domain.model.aggregate.golden_report.source import Source

logger = logging.getLogger(__name__)


class ExecutionLogBuilder:

    def build(self, execution_id: str, started_at: datetime, fecha: date,
              pipeline_name: str, source: Source,
              results: List[BatchSyncOutcome]) -> ExecutionLog:
        first_hubspot_request_at: Optional[str] = next(
            (r.started_at for r in results if r.started_at), None
        )
        completed_at = results[-1].completed_at if results else datetime.now(tz=timezone.utc).isoformat()

        failed_records = [
            FailedRecord(id=e.id, category=e.category, message=e.message)
            for r in results for e in (r.errors or [])
        ]
        records_created = sum(1 for r in results for c in (r.results or []) if c.is_new)
        records_updated = sum(1 for r in results for c in (r.results or []) if not c.is_new)
        records_failed  = len(failed_records)
        total_records   = records_created + records_updated + records_failed
        duration        = int((datetime.now(tz=timezone.utc) - started_at).total_seconds())
        status          = "OK" if records_failed == 0 else "PARTIAL"
        error           = None if records_failed == 0 else self._build_error_summary(failed_records)

        return ExecutionLog(
            execution_id=execution_id,
            pipeline_name=pipeline_name,
            processed_date=str(fecha),
            started_at=started_at.isoformat(),
            first_hubspot_request_at=first_hubspot_request_at,
            completed_at=completed_at,
            duration_seconds=duration,
            status=status,
            source=source,
            processing=Processing(
                total_records=total_records,
                records_created=records_created,
                records_updated=records_updated,
                records_failed=records_failed,
                batches_sent=len(results),
                failed_records=failed_records,
            ),
            error=error,
        )

    def build_error(self, execution_id: str, started_at: datetime,
                    fecha: date, ex: Exception) -> ExecutionLog:
        duration = int((datetime.now(tz=timezone.utc) - started_at).total_seconds())
        return ExecutionLog(
            execution_id=execution_id,
            pipeline_name="UNKNOWN",
            processed_date=str(fecha),
            started_at=started_at.isoformat(),
            first_hubspot_request_at=None,
            completed_at=datetime.now(tz=timezone.utc).isoformat(),
            duration_seconds=duration,
            status="ERROR",
            source=Source(s3_path=None, file_name=None, file_size_mb=0.0, sha256=None),
            processing=Processing(
                total_records=0, records_created=0, records_updated=0,
                records_failed=0, batches_sent=0, failed_records=[],
            ),
            error=f"{type(ex).__name__}: {ex}",
        )

    def _build_error_summary(self, failed_records: List[FailedRecord]) -> str:
        from collections import Counter
        counts = Counter(r.category for r in failed_records)
        return " | ".join(f"{cat} ({cnt})" for cat, cnt in counts.items())
